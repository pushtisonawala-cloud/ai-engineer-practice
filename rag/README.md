# RAG

This folder contains a standalone setup for building retrieval-augmented generation pipelines.

## Structure

- `full_rag.py` - full RAG implementation
- `main.py` - main entry point
- `pyproject.toml` - Python and package configuration
- `uv.lock` - resolved dependency versions

## Dependencies

- `groq` - LLM inference
- `chromadb` - local vector database
- `sentence-transformers` - embedding models
- `numpy` - vector operations
- `pypdf` - PDF document loading
- `python-docx` - DOCX document loading
- `python-dotenv` - environment variable loading
