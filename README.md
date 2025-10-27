# Programming Agent (vLLM + RAG) — Minimal

This repository contains a small interactive agent that uses a local vLLM (HTTP API) and an optional RAG layer
to generate complete Python solutions for programming problems stored as JSON in `data/problem-statements/`.

Features:
- Interactive session loop with feedback and session history saved per problem.
- Optional RAG (FAISS + sentence-transformers) to inject similar problems as few-shot examples.
- Clean CLI, logging, and safer path handling using pathlib.

Quick start
1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

2. Run your local vLLM server (the project expects an HTTP endpoint like `http://127.0.0.1:8000/generate`).

3. Launch the agent for a problem (example):

```powershell
python .\scripts\solve_problem.py Everything_is_Random
```

Main files
- `scripts/solve_problem.py` — Main CLI and session loop.
- `data/problem-statements/*.json` — Problem definitions (title, description, examples, constraints).

Notes
- If you want to enable RAG, create a FAISS index and `metadata.json` in `data/embeddings/`.
- This repo includes a simple test that validates session history saving/loading.

Contributing
- Small, focused PRs are welcome. Consider adding a GitHub Actions workflow for tests.
