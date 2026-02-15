# 2026-02-14

- Updated project documentation structure in `docs/Design.md` by adding a current folder tree under the "Project structure" section.
- Added `qdrant/READ.md` with local Docker quickstart instructions for running Qdrant.
- Translated `qdrant/README.md` to English and added a project-wide convention in `AGENTS.md` requiring code and documentation in English.
- Added `qdrant/run_qdrant.ps1` to pull the Qdrant Docker image and run/start the local container, and documented script usage in `qdrant/README.md`.
- Added root `pyproject.toml` to centralize Python dependency and tooling configuration for `agents/` and `data/scripts/`.
- Installed `uv`, ran initial dependency sync, and generated root `uv.lock` with `.venv` for reproducible Python environment setup.
- Added root `README.md` with concise `uv` setup and usage instructions for dependency management.
- Added `data/scripts/product_to_embeddings.py` with a reusable template for building product embedding text and vector-store payload from product, producer, certification, and allergen data.
- Added `data/scripts/import_data.py` to parse source JSON files and generate embedding-ready JSONL records.
- Added `data/scripts/generate_embeddings_parquet.py` to call Azure OpenAI embeddings for JSONL records and store results in Parquet, with `.env` loading and batch processing support.
- Updated Python dependencies with `openai` and `polars` for embedding generation and Parquet export.
- Added `data/scripts/parquet_to_qdrant.py` to load embedding Parquet files and upload points to local Qdrant collections with batching and optional collection recreation.
