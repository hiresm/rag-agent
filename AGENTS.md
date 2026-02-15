# Agent Development Guidelines

## 1. Purpose

Provide a clear, single reference for implementing, extending, and maintaining AI agents and related services (Python backends, data scripts, infra IaC, frontend interactions) in this repository.

## 2. Core Principles

1. Favor simplicity and readability over premature abstraction.
2. Keep functionality self‑documenting; use docstrings, not progress/status comments.
3. Minimize surface area: small, cohesive modules > large monoliths.
4. Explicit > implicit for data contracts, configuration, and side effects.
5. Make cheap experiments disposable (prefixed `adhoc_`), not permanent.

## 3. Project‑Wide Conventions

- Only add code comments for non‑obvious logic or critical nuances. Never for progress logs, migration notes, or “previous implementation” commentary.
- Each component/service keeps concise run & test instructions in its local `README.md`.
- All source code and project documentation must be written in English.
- Record changes in the implementation log `data/ImplementationLog.md`. Omit implementation details and focus on larger entities.

### 3.3 Experiments & Troubleshooting

When investigating complex issues:

1. Prefer quick inline or REPL tests first.
2. Load environment variables from `.env` when relevant.
3. If a throwaway script is necessary, name it `adhoc_test_<purpose>.py` (see Section 7) and delete after insights are integrated.

### 3.4 Technology Stack

- Primary backend language: **Python**.
- API framework: **FastAPI**.
- Data validation: **Pydantic** models (under `models/`).
