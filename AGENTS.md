# AGENTS: AI Incident Copilot — Coding Rules

**Status:** Draft v1 — awaiting approval
**Depends on:** PRD.md, DESIGN.md, ARCHITECTURE.md, DATABASE.md, API.md, ML.md (approved)
**Date:** 2026

---

## 1. Quality & code style

- **Python:** format with `ruff format`, lint with `ruff check`. Line length 100. Type-check with `mypy --strict` on `app/`.
- **TypeScript/React:** `eslint` (Next.js config) + `prettier`. Strict TS (`"strict": true`). No `any` without a comment explaining why.
- **No dead code, no commented-out code in commits.** Remove unused imports.
- **Functions ≤ 40 lines** where reasonable; extract helpers. Single responsibility.
- **No premature abstraction.** Three similar lines > a helper used once.

## 2. Naming

- Python: `snake_case` for functions/vars, `PascalCase` for classes, `UPPER_SNAKE` for constants. Modules short, lowercase.
- TypeScript: `camelCase` vars/functions, `PascalCase` components/types. Files: `kebab-case.tsx` for components? No — use `PascalCase.tsx` for components, `camelCase.ts` for utils.
- DB: `snake_case` tables/columns. Booleans prefixed `is_`/`has_`.
- API routes: plural nouns (`/services`, `/incidents`). Path params `{id}`.
- Env vars: `UPPER_SNAKE_CASE`.

## 3. Structure

- One module per concern. Don't put business logic in route handlers — delegate to `services/`.
- Keep route handlers thin: validate → call service → return schema.
- Shared types live in `schemas/` (Pydantic) / `types/` (TS). Don't duplicate.
- Co-locate tests next to code: `tests/test_foo.py` mirrors `app/services/foo.py`.

## 4. Reuse & dependencies

- Prefer stdlib + already-approved deps. **Ask before adding any new dependency** (paid or heavy). Justify in PR.
- Reuse existing utilities; search before writing a new helper.
- Pin versions in `requirements.txt` / `package.json` (exact or compatible ranges). Commit lockfiles.
- No vendoring; use package managers.

## 5. Types

- Python: type hints on every public function. Use Pydantic models for all request/response. Avoid `dict` for structured data.
- TS: strict mode; define interfaces for API responses in `lib/api/types.ts`; no `any`.
- DB: SQLAlchemy 2.0 mapped classes with type annotations.

## 6. Errors

- Raise domain exceptions (`NotFoundError`, `ForbiddenError`, `ConflictError`) in services; map to HTTP in a global handler.
- Never swallow exceptions silently. Log with context + request_id.
- Validate inputs at the API boundary (Pydantic). Don't trust client data.
- Timeouts on all external calls (see ARCHITECTURE §7). Retries only where idempotent.

## 7. Secrets

- Never commit secrets. `.env` gitignored; `.env.example` committed with placeholders.
- No secrets in logs, error messages, or client bundles.
- API keys for ingestion are per-service tokens stored hashed in DB (like passwords).
- Rotate secrets by env change + redeploy; document in runbook.

## 8. Testing

- Every new feature ships with tests. Bug fixes include a regression test.
- Backend: pytest; aim for ≥80% coverage on `services/` and `ml/`. 100% on auth/RBAC.
- Frontend: Vitest for utils/hooks; Playwright for critical journeys (login, view incident, chat).
- ML: reproducible eval with fixed seeds; commit golden datasets.
- Test names describe behaviour: `test_login_rejects_wrong_password`.
- No tests that depend on network or real LLM; mock external services.

## 9. Documentation

- Docstrings on public functions (Google style). Skip obvious one-liners.
- Update relevant `.md` (API/DATABASE/ML) in the same PR as code changes.
- README kept current: setup, run, test commands.
- Comments explain *why*, not *what*.

## 10. Git

- Branches: `main` (protected), feature branches `feat/<slug>`, fixes `fix/<slug>`.
- Commits: conventional (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`). Subject ≤ 72 chars.
- One logical change per commit. Don't mix refactor + feature.
- PRs: description with what/why/test plan. Squash-merge to main.
- Never force-push to main. Never commit to main directly (except docs during Stage A with approval).
- Co-author line for AI-assisted commits: `Co-Authored-By: Claude Code <noreply@anthropic.com>`.

## 11. Security (always)

- Parameterised queries only (SQLAlchemy). No string-built SQL.
- Escape output in templates (React does by default; never `dangerouslySetInnerHTML` with untrusted data).
- Log text treated as untrusted data in LLM prompts (delimited, ignored instructions).
- RBAC checked server-side on every route.
- Dependency scans in CI (`pip-audit`, `npm audit`).

## 12. Assumptions & decisions needing approval

1. **ruff + mypy strict** for Python, **eslint + prettier** for TS — confirm.
2. **80% coverage target** on services/ml — confirm or adjust.
3. **Squash-merge** to main — confirm.
4. **Conventional commits** enforced via commitlint in CI — confirm or skip.

---

**Next step (pending approval):** PLAN.md — small phases with goal, tasks, files affected, prerequisites, DB/API changes, tests, completion criteria. End with the first task. Reply "approved" or list changes.
