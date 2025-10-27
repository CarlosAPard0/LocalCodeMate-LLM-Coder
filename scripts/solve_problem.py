# -*- coding: utf-8 -*-
"""Interactive agent CLI for generating solutions using a local vLLM + optional RAG.

Improvements made:
- Use pathlib for robust path handling
- Use logging instead of print
- Configurable via CLI and environment variables
- Type hints and clearer function contracts
"""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

# Optional heavy deps imported lazily to keep startup light
try:
    import faiss  # type: ignore
except Exception:
    faiss = None

try:
    import numpy as np  # noqa: F401
except Exception:
    np = None

try:
    from sentence_transformers import SentenceTransformer
except Exception:
    SentenceTransformer = None  # type: ignore


# --- Project paths (relative to repo root) ---
BASE_DIR: Path = Path(__file__).resolve().parents[1]
DEFAULT_PROBLEMS_DIR = BASE_DIR / "data" / "problem-statements"
DEFAULT_EMBED_DIR = BASE_DIR / "data" / "embeddings"
DEFAULT_FAISS_INDEX = DEFAULT_EMBED_DIR / "faiss_index.bin"
DEFAULT_METADATA = DEFAULT_EMBED_DIR / "metadata.json"
DEFAULT_HISTORY_DIR = BASE_DIR / "history"
DEFAULT_SOLVED_DIR = BASE_DIR / "solved_codes"


# --- Defaults for LLM/RAG ---
DEFAULT_VLLM_API_URL = os.environ.get("VLLM_API_URL", "http://127.0.0.1:8000/generate")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
RAG_TOP_K = int(os.environ.get("RAG_TOP_K", "3"))


# System instruction (kept concise)
SYSTEM_INSTRUCTIONS = (
    "You are an expert Programming Agent. Produce a single, complete, and runnable Python solution "
    "that reads input from stdin and writes output to stdout as requested by the problem statement."
)


def configure_logging(debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(format="[%(levelname)s] %(message)s", level=level)


def get_history_file(history_dir: Path, problem_id: str) -> Path:
    """Return a safe path for storing session history for `problem_id`."""
    sanitized = "".join(c for c in problem_id if c.isalnum() or c in ("_",)).replace(" ", "_")
    return history_dir / f"{sanitized}_history.json"


def load_session_history(history_dir: Path, problem_id: str) -> List[Dict[str, Any]]:
    """Load conversation history or return empty list if not found."""
    history_file = get_history_file(history_dir, problem_id)
    if history_file.exists():
        logging.info("Loaded session history from %s", history_file)
        try:
            return json.loads(history_file.read_text(encoding="utf-8"))
        except Exception as e:
            logging.warning("Failed to parse history file (%s): %s", history_file, e)
            return []
    logging.debug("No existing history for %s", problem_id)
    return []


def save_session_history(history_dir: Path, problem_id: str, history: List[Dict[str, Any]]) -> None:
    history_file = get_history_file(history_dir, problem_id)
    history_file.parent.mkdir(parents=True, exist_ok=True)
    history_file.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
    logging.info("Saved session history to %s", history_file)


def load_rag_assets(
    faiss_path: Path = DEFAULT_FAISS_INDEX, metadata_path: Path = DEFAULT_METADATA
) -> Tuple[Optional[SentenceTransformer], Optional[Any], Optional[List[Dict[str, Any]]]]:
    """Attempt to load embedding model, FAISS index, and metadata. Returns (embedder, index, metadata).

    If any heavy dependency is missing or files aren't present, returns None for the missing parts.
    """
    embedder = None
    index = None
    metadata = None

    if SentenceTransformer is None:
        logging.warning("sentence-transformers not installed; RAG disabled.")
        return None, None, None

    try:
        logging.info("Loading embedding model: %s", EMBEDDING_MODEL)
        embedder = SentenceTransformer(EMBEDDING_MODEL)
    except Exception as e:  # pragma: no cover - runtime environment specific
        logging.exception("Failed to load embedding model: %s", e)
        embedder = None

    if faiss is None or not faiss_path.exists() or not metadata_path.exists():
        logging.info("FAISS index or metadata not available; skipping RAG.")
        return embedder, None, None

    try:
        logging.info("Loading FAISS index from %s", faiss_path)
        index = faiss.read_index(str(faiss_path))
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        return embedder, index, metadata
    except Exception as e:
        logging.exception("Failed to load FAISS or metadata: %s", e)
        return embedder, None, None


def search_similar_problems(
    new_statement: str, embedder: SentenceTransformer, index: Any, metadata: List[Dict[str, Any]],
    top_k: int = RAG_TOP_K,
) -> List[Dict[str, str]]:
    """Return a few-shot context built from nearest neighbors in the metadata.

    This function assumes `index` is a FAISS index and `embedder` is a SentenceTransformer.
    """
    if embedder is None or index is None or not metadata:
        return []

    embedding = embedder.encode([new_statement], convert_to_numpy=True).astype("float32")
    distances, indices = index.search(embedding, top_k)
    context: List[Dict[str, str]] = []

    logging.info("Found %d candidate neighbors (raw)", len(indices[0]))
    for rank, idx in enumerate(indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue
        item = metadata[idx]
        dist = float(distances[0][rank])
        logging.debug("Neighbor %d: %s (distance=%.4f)", rank + 1, item.get("title"), dist)

        context.append({
            "role": "user",
            "content": f"Similar Problem {rank+1}:\nTitle: {item.get('title')}\nStatement:\n{item.get('statement')}\n\nEXPECTED SOLUTION:",
        })
        context.append({"role": "assistant", "content": item.get("solution", "")})

    logging.info("RAG context prepared with %d examples", len(context) // 2)
    return context


def generate_code_from_llm(
    vllm_url: str,
    system_prompt: str,
    conversation_history: List[Dict[str, Any]],
    rag_context: List[Dict[str, Any]],
    max_tokens: int = 1024,
) -> str:
    """Send a prompt to the vLLM HTTP API and return the generated text.

    The vLLM service expected JSON shape is simple: {"prompt": str, ...} and returns
    a JSON with a 'text' list. This function handles RequestExceptions and returns
    an empty string on failure.
    """
    # Build messages
    messages = [{"role": "system", "content": system_prompt}]
    if rag_context:
        messages.extend(rag_context)
    messages.extend(conversation_history)

    # Build a plain-text prompt for the model (keeps previous simple template)
    prompt_parts = ["<|begin of sentence|>", system_prompt, "\n"]
    for msg in messages[1:]:
        role = msg.get("role", "user").capitalize()
        content = msg.get("content", "")
        if role == "User":
            prompt_parts.append(f"User: {content}\n\n")
        else:
            prompt_parts.append(f"Assistant: {content}<|end of sentence|>")

    if messages and messages[-1].get("role") == "user":
        prompt_parts.append("Assistant:")

    prompt_text = "".join(prompt_parts)
    logging.debug("Sending prompt to vLLM (approx %d words)", len(prompt_text.split()))

    try:
        resp = requests.post(vllm_url, json={"prompt": prompt_text, "max_tokens": max_tokens, "temperature": 0.3})
        resp.raise_for_status()
        data = resp.json()
        # support both {'text': [..]} and {'outputs': [{'text': '...'}]}
        if "text" in data and isinstance(data["text"], list):
            return data["text"][0]
        if "outputs" in data and isinstance(data["outputs"], list):
            return data["outputs"][0].get("text", "")
        return str(data)
    except requests.exceptions.RequestException as e:
        logging.exception("Failed to call vLLM server at %s: %s", vllm_url, e)
        return ""


def start_problem_session(
    problem: Dict[str, Any],
    vllm_url: str,
    history_dir: Path,
    solved_dir: Path,
    embedder: Optional[SentenceTransformer] = None,
    faiss_index: Optional[Any] = None,
    metadata: Optional[List[Dict[str, Any]]] = None,
    rag_enabled: bool = True,
):
    """Interactive session loop for a single problem.

    This function is intentionally interactive (uses input()) so it is best used
    from a terminal. For automated runs, consider composing a non-interactive API.
    """
    title = problem.get("title", "unknown_problem")
    history = load_session_history(history_dir, title)

    rag_context: List[Dict[str, Any]] = []
    if rag_enabled and not history and embedder and faiss_index and metadata:
        rag_context = search_similar_problems(problem.get("description", ""), embedder, faiss_index, metadata)

    if not history:
        prompt_text = (
            f"PROBLEM TO SOLVE:\nTitle: {problem.get('title')}\n\nDescription:\n{problem.get('description')}\n"
        )
        history.append({"role": "user", "content": prompt_text})

    attempt = len([m for m in history if m.get("role") == "user"]) or 1
    while True:
        logging.info("ATTEMPT #%d", attempt)
        generated = generate_code_from_llm(vllm_url, SYSTEM_INSTRUCTIONS, history, rag_context)
        if not generated:
            logging.error("No response from LLM. Ending session.")
            break

        logging.info("Generated code:\n%s", generated[:1000])

        solved_dir.mkdir(parents=True, exist_ok=True)
        sanitized = "".join(c for c in title if c.isalnum() or c in (" ", "_")).replace(" ", "_")
        out_file = solved_dir / f"{sanitized}_attempt_{attempt}.py"
        out_file.write_text(generated, encoding="utf-8")
        logging.info("Saved generated code to: %s", out_file)

        feedback = input("[FEEDBACK] Was the code correct? (Yes/No or comment): ")
        if feedback.strip().lower() in ("yes", "y", "si", "sí"):
            logging.info("Problem solved. Clearing history for %s", title)
            hf = get_history_file(history_dir, title)
            if hf.exists():
                hf.unlink()
            break

        history.append({"role": "assistant", "content": generated})
        history.append({"role": "user", "content": f"Feedback for attempt #{attempt}: {feedback}"})
        save_session_history(history_dir, title, history)
        attempt += 1
        if attempt > 5:
            logging.warning("Reached attempt limit. Ending session.")
            break


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Solve a problem interactively with a local vLLM and optional RAG")
    p.add_argument("problem_id", help="Problem JSON ID (filename without .json) located in data/problem-statements")
    p.add_argument("--vllm-url", default=DEFAULT_VLLM_API_URL, help="vLLM server HTTP endpoint")
    p.add_argument("--data-dir", type=Path, default=DEFAULT_PROBLEMS_DIR, help="Path to data/problem-statements")
    p.add_argument("--embeddings-dir", type=Path, default=DEFAULT_EMBED_DIR, help="Path to embeddings directory")
    p.add_argument("--no-rag", action="store_true", help="Disable RAG retrieval")
    p.add_argument("--debug", action="store_true", help="Enable debug logging")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    configure_logging(args.debug)

    problems_dir: Path = args.data_dir
    problem_file = problems_dir / f"{args.problem_id}.json"
    if not problem_file.exists():
        logging.error("Problem file not found: %s", problem_file)
        return

    try:
        problem = json.loads(problem_file.read_text(encoding="utf-8"))
    except Exception as e:
        logging.exception("Failed to read problem file: %s", e)
        return

    logging.info("Starting agent for: %s", problem.get("title"))

    # Ensure dirs
    history_dir = DEFAULT_HISTORY_DIR
    solved_dir = DEFAULT_SOLVED_DIR
    history_dir.mkdir(parents=True, exist_ok=True)
    solved_dir.mkdir(parents=True, exist_ok=True)

    embedder, idx, metadata = load_rag_assets(DEFAULT_FAISS_INDEX, DEFAULT_METADATA)

    start_problem_session(
        problem,
        args.vllm_url,
        history_dir,
        solved_dir,
        embedder=embedder,
        faiss_index=idx,
        metadata=metadata,
        rag_enabled=not args.no_rag,
    )


if __name__ == "__main__":
    main()