# Qdrant

Standalone project for experimenting with Qdrant-based retrieval.

## Files

- `main.py` - application entry point
- `knowledge.json` - sample knowledge base for retrieval experiments
- `quadrantfull.py` - space for the full Qdrant-backed RAG example
- `pyproject.toml` - project metadata and dependencies
- `uv.lock` - resolved dependency versions

## Setup

From this directory, install dependencies with:

```bash
uv sync
```

Set `GROQ_API_KEY` in a local `.env` file when using Groq. Local Qdrant data
should be stored in `qdrant_storage/`, which is ignored by Git.
