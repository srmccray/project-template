# How-To: Agent New Project Onboarding

Use this workflow when bootstrapping a brand-new repository created from `srmccray/project-template`.

## 1. Sync Toolchain & Inspect Readiness

```bash
uv sync --locked --dev
npm --prefix web ci --ignore-scripts
npm --prefix infra ci --ignore-scripts
uv run python scripts/dev.py doctor --json
```

## 2. Run the Non-Interactive Initializer

Pick `--auth` (`owner-private`, `public-with-owner`, or `multi-user`) and `--db` (`postgres` or `none`):

```bash
uv run python scripts/init_project.py \
  --name my-service \
  --domain my-service.example.com \
  --auth owner-private \
  --db postgres \
  --json
```

`init_project.py` rewrites package names, stack IDs, OIDC manifests (`config/clients.<slug>.json`), and workflows, prunes unused DB files when `--db none` is chosen, resets `docs/project/{product,user_stories,backlog}` while keeping `ADR-0001`–`0018`, removes itself, and prints an `external_checklist`.

## 3. Verify & Commit Clean Baseline

```bash
uv run spec-ops health
uv run platform-ci invariants --all
uv run platform-ci specops-guard --check-graph
uv run pytest
git add -A && git commit -m "chore: initialize service from project-template"
```
