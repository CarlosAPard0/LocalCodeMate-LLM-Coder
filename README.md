# LocalCodeMate — Programming Agent (vLLM + RAG)

LocalCodeMate is a small, interactive agent intended to help generate complete Python solutions for competitive
programming-style problems. It uses a local vLLM HTTP endpoint to produce code and optionally augments prompts
with a Retrieval-Augmented Generation (RAG) step that injects solved examples from a FAISS + sentence-transformers
index.

Core features
- Interactive session loop with short-term session history and feedback.
- Optional RAG to retrieve similar solved problems and include them as few-shot examples for the LLM.
- Simple CLI, logging, and safe path handling.

How it works (short)
1. The agent reads a problem JSON from `data/problem-statements/<ProblemID>.json`.
2. Before asking the LLM to solve the problem, the agent can (optionally) compute an embedding for the new
	 problem statement and search a FAISS index (`data/embeddings/faiss_index.bin`) for similar problems.
3. For each nearby example found, the agent injects the example's statement and its known solution into the
	 prompt as few-shot context. This helps the LLM produce more consistent and higher-quality solutions.
4. The LLM's generated code is saved to `solved_codes/` and the session history is persisted under `history/`.

Expected JSON problem schema
Each problem file should be a JSON object with at least the following keys (examples below):

```json
{
	"title": "Example Problem Title",
	"description": "Full problem description text, including input/output requirements.",
	"constraints": { "N": "<= 10^5", "time": "1s" },
	"examples": [ { "input": "...", "output": "..." } ],
	"explanation": "Optional longer explanation or hints",
	"solution": "Optional: a reference solution used by the RAG metadata (not required in problem-statement files)"
}
```

Notes about RAG
- If you enable RAG and provide `data/embeddings/metadata.json` and `faiss_index.bin`, the agent will look for
	similar problems and attach up to `RAG_TOP_K` examples (configurable) as user/assistant message pairs before the
	main problem prompt. The metadata entries should contain `title`, `statement`, and `solution` fields.
- If FAISS or the embedding model isn't available, the agent gracefully disables RAG and continues using the
	problem prompt alone.

Quick start (Windows PowerShell)
1. Create and activate a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

2. Start your local vLLM server (the default endpoint is `http://127.0.0.1:8000/generate`).

3. Run the agent for a problem (example):

```powershell
python .\scripts\solve_problem.py Everything_is_Random
```

Configuration and troubleshooting
- To disable RAG: pass `--no-rag` to the CLI.
- If you plan to use FAISS on Windows, prefer installing it via conda (`conda install -c pytorch faiss-gpu`) or use
	`faiss-cpu` if GPU support is not needed or not available.
- The vLLM HTTP server may expose different response shapes; the agent attempts to handle common formats but check
	logs if generation fails.

Project layout
- `data/problem-statements/` — JSON problems to solve.
- `data/embeddings/` — optional FAISS index and metadata for RAG.
- `scripts/solve_problem.py` — main CLI and session loop.
- `solved_codes/` — generated solutions are saved here.
- `history/` — session history files.

Contributing
- Contributions, issues, and feature requests are welcome. Small, focused PRs are ideal.

