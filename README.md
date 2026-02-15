# RAG Project

## Python package management (uv)

This repository uses `uv` with a root-level `pyproject.toml` and `uv.lock`.

### First-time setup

```powershell
py -m pip install uv
py -m uv sync
```

### Day-to-day usage

```powershell
py -m uv sync
py -m uv run pytest
```

### Add dependencies

```powershell
py -m uv add <package>
py -m uv add --dev <package>
```

### Notes

- Run commands from the repository root.
- Keep `uv.lock` committed to ensure reproducible environments.
