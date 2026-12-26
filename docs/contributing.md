# Contributing to project-template Documentation

All engineering and operational docs outside `docs/project/` follow the **Diataxis framework**:

1. **Tutorials (`docs/tutorials/`)**: Step-by-step learning lessons runnable offline.
2. **How-To Guides (`docs/how-to/`)**: Task-oriented recipes for agents and engineers.
3. **Reference (`docs/reference/`)**: Exact contracts for CLI flags, `Settings` env vars, HTTP routes, and CDK outputs.
4. **Explanation (`docs/explanation/`)**: Architectural rationale, security model, and polyrepo boundaries.

## Verification & Drift Gates

Documentation parity is enforced automatically by pytest and CI:
- Every Markdown file under `docs/` outside `docs/project/` must stay under 400 lines (`<500` hard limit) and contain zero broken relative links (`uv run platform-ci invariants --all`).
- Every `Settings` field, HTTP route on `create_app()`, and CLI flag must stay documented in `docs/reference/` (`tests/test_docs_drift.py`, `tests/test_init_project.py`).
- Verify the static site build locally with:
  ```bash
  uv run platform-ci build-docs --docs-dir docs --out .local/docs-site --site-title project-template --base-url /project-template/ --openapi-file web/openapi.json
  ```
