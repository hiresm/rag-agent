# Data Scripts: Qdrant Collection Setup

This document describes how to create a Qdrant collection for local development.

## Prerequisites

- Qdrant is running locally (default: `http://localhost:6333`)
- Python environment is prepared with `uv`
- Required dependencies are installed

From repository root:

```powershell
py -m uv sync
```

## 1) Start Qdrant (if not running)

From `qdrant/`:

```powershell
./run_qdrant.ps1
```

Quick health check:

```powershell
Invoke-RestMethod -Uri "http://localhost:6333/"
```

## 2) Create collection

Use the script in `data/scripts/create_qdrant_collection.py`:

```powershell
py -m uv run python data/scripts/create_qdrant_collection.py --name products --vector-size 1536 --distance cosine
```

### Optional: recreate existing collection

```powershell
py -m uv run python data/scripts/create_qdrant_collection.py --name products --vector-size 1536 --distance cosine --recreate
```

## 3) Parameter reference

- `--name`: collection name (default: `products`)
- `--vector-size`: embedding dimension (must match your embedding model)
- `--distance`: `cosine`, `dot`, or `euclid`
- `--recreate`: delete and create the collection again

## 4) Verify collection exists

```powershell
Invoke-RestMethod -Uri "http://localhost:6333/collections"
```

## Notes

- Keep collection `vector-size` aligned with embedding output dimensions.
- For text search, `cosine` is the recommended default.
- If the embedding model changes dimension, recreate the collection.
