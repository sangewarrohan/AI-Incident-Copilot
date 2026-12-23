# PLAN: AI Incident Copilot

**Status:** Draft v1 — awaiting approval
**Depends on:** PRD, DESIGN, ARCHITECTURE, DATABASE, API, ML, AGENTS (all approved)
**Date:** 2026

---

## Phase 0 — Project setup (no features)

**Goal:** Repo skeleton, tooling, base design system. Nothing user-facing works yet.

**Tasks:**
1. Create monorepo folders per ARCHITECTURE §3.
2. Init Next.js 14 (App Router, TS, Tailwind) in `apps/web`; install Recharts, Lucide.
3. Init FastAPI in `apps/api` with async SQLAlchemy, Alembic, Pydantic Settings.
4. Add Docker Compose (dev): Postgres+pgvector, Redis, API, web, MLflow, Ollama.
5. Configure lint/format: ruff, mypy, eslint, prettier, commitlint.
6. Implement design tokens (colours, type, spacing) in Tailwind config + CSS vars; dark mode.
7. Base UI components: Button, Input, Card, Badge, Toast, Modal, Skeleton, Empty/Error states.
8. GitHub Actions CI: lint + tests + build images.
9. `.env.example`, README (setup/run/test).

**Files affected:** all root config, `apps/**`, `infra/**`, `.github/**`
**Prereqs:** none
**DB/API changes:** none
**Tests:** lint passes; `docker compose up` brings up all services; `/health` returns 200.
**Completion criteria:** `npm run dev` and `uvicorn` run locally; CI green.

## Phase 1 — Demo services & fault injector

**Goal:** Two demo services emitting metrics/logs; injector with ground truth.

**Tasks:**
1. Build `services/rate_limiter` (FastAPI): rate-limit logic, emits request_rate/latency/error_rate/CPU/memory + structured logs.
2. Build `services/task_api` (FastAPI): CRUD tasks, same telemetry.
3. Shared telemetry client (batch POST to ingestion API).
4. Build `injector/`: fault types spike/slow_db/high_errors/memory_leak/crash; records ground truth.
5. Service tokens for ingestion (env).
6. Integration test: run services 5 min, verify metrics/logs in DB.

**Files:** `services/**`, `injector/**`
**Prereqs:** Phase 0
**DB/API changes:** none new (uses ingest endpoints)
**Tests:** unit tests per service; e2e smoke.
**Completion:** injector can break each service and ground truth recorded.

## Phase 2 — Database, migrations, data pipeline

**Goal:** Schema, ingestion worker, redaction, late/dup/missing handling.

**Tasks:**
1. Alembic initial migration for all tables (DATABASE.md).
2. Add `demo_requests` table (API.md §9).
3. SQLAlchemy models + Pydantic schemas.
4. Ingestion endpoints `/ingest/metrics`, `/ingest/logs`.
5. Redis Stream producer (API) + consumer worker (validation, dedupe, redaction).
6. Redaction pipeline (regex PII/secrets).
7. Late data window (5 min), duplicate dedupe, missing-data metric.
8. Retention job (nightly).
9. Seed script: roles, demo users, services, runbooks + embeddings.

**Files:** `apps/api/app/models`, `schemas`, `services`, `workers`, `alembic/`, `scripts/`
**Prereqs:** Phase 0
**DB/API changes:** full schema; ingest endpoints
**Tests:** redaction tests, dedupe tests, late-data tests, migration up/down.
**Completion:** services' telemetry lands in DB; redaction verified by test.

## Phase 3 — Authentication & authorization

**Goal:** Login, JWT+refresh, RBAC enforced server-side.

**Tasks:**
1. User model + password hashing (bcrypt).
2. `/auth/*` endpoints (register/login/refresh/logout/me).
3. JWT access + httpOnly refresh cookie, rotation.
4. `require_role` dependency; apply to all routes.
5. Login rate limiting (Redis).
6. Frontend: login page, auth context, protected routes, role-based UI hiding.
7. Tests: RBAC matrix (each role × each route), token expiry, refresh rotation.

**Files:** `apps/api/app/core/security.py`, `api/auth.py`, `apps/web/app/login`, `lib/auth`
**Prereqs:** Phase 2
**DB/API changes:** users/roles/user_roles (already in schema)
**Tests:** RBAC matrix 100% coverage.
**Completion:** login works; protected pages redirect; RBAC enforced.

## Phase 4 — Back-end APIs

**Goal:** All read/write endpoints for app (services, metrics, logs, alerts, incidents, models, admin, injector).

**Tasks:**
1. Services CRUD.
2. Metrics/logs query endpoints (cursor pagination).
3. Alerts + incidents CRUD + acknowledge/resolve.
4. Incident timeline, root-cause candidates endpoints.
5. Models endpoints + train trigger (async).
6. Admin endpoints (users, thresholds, retention, audit log, demo reset).
7. Injector endpoints.
8. Public demo-request endpoint.
9. OpenAPI docs verified; error format consistent.

**Files:** `apps/api/app/api/v1/*`
**Prereqs:** Phase 3
**DB/API changes:** none new (maybe `demo_requests`)
**Tests:** endpoint tests per router; pagination; errors.
**Completion:** OpenAPI at `/docs`; all endpoints return correct status codes.

## Phase 5 — Front-end pages with live data

**Goal:** All app pages wired to live data; public website checklist.

**Tasks:**
1. Layouts: app shell (sidebar, top bar), public site nav/footer.
2. Dashboard: service health strip, KPI cards, time-series (SSE live), recent alerts.
3. Incident list + incident page (timeline, evidence, RCA, chat placeholder).
4. Model performance page.
5. Admin page (tabs).
6. Landing page (hero, features, how-it-works, CTA, footer).
7. Demo request form + thank-you page.
8. 404, privacy, terms (drafts marked review).
9. SEO: meta tags, favicon set, OG image, robots.txt, sitemap.xml.
10. Loading/empty/error states everywhere; dark mode; responsive; a11y pass.

**Files:** `apps/web/app/**`, `components/**`
**Prereqs:** Phase 4
**DB/API changes:** none
**Tests:** Playwright journeys (login, dashboard load, incident view); Lighthouse a11y ≥ 90.
**Completion:** all pages render with real data; checklist verified.

## Phase 6 — Anomaly detection & evaluation

**Goal:** Three detectors running; evaluation report.

**Tasks:**
1. Feature engineering module.
2. Rolling z-score detector.
3. Isolation Forest training + inference.
4. LSTM autoencoder (PyTorch) training + inference (env-gated).
5. Detector runner (scheduled, per service/metric) → creates alerts.
6. Eval harness: precision/recall/F1/FAR/delay vs ground truth.
7. MLflow tracking integration.
8. Model performance page wired to real metrics.

**Files:** `apps/api/app/ml/**`
**Prereqs:** Phase 2 (data), Phase 1 (injector)
**DB/API changes:** `model_runs` populated
**Tests:** unit tests per detector; eval script produces report.
**Completion:** eval report committed in `docs/eval/`; ≥0.8 recall on obvious faults (measured).

## Phase 7 — Incident grouping & root cause ranking

**Goal:** Alerts grouped into incidents; ranked root causes with evidence.

**Tasks:**
1. Incident grouper: time-window + service correlation → incident.
2. Log clustering (Drain + DBSCAN) batch job.
3. Root-cause ranker: timing + dependencies + log-cluster overlap.
4. Evidence ID linkage.
5. Incident page shows timeline + RCA + evidence links.

**Files:** `apps/api/app/services/incident*.py`, `ml/clustering.py`
**Prereqs:** Phase 6
**DB/API changes:** `incidents`, `incident_alerts`, `root_cause_candidates` populated
**Tests:** grouping tests; RCA top-1 accuracy measured.
**Completion:** injected fault → incident with correct top-1 RCA.

## Phase 8 — LLM integration & chat copilot

**Goal:** Swappable LLM, RAG over logs/runbooks, cited chat.

**Tasks:**
1. LLM client interface + Ollama/OpenAI providers (env-switch).
2. Embedding pipeline (sentence-transformers) + pgvector retrieval.
3. RAG prompt with citation + weak-evidence + injection defence.
4. `/incidents/{id}/chat` SSE endpoint.
5. Frontend chat panel with citations (superscripts → evidence drawer).
6. Runbook ingestion (Markdown → embeddings).
7. Golden Q&A eval; report.

**Files:** `apps/api/app/llm/**`, `apps/web/components/chat/**`
**Prereqs:** Phase 7
**DB/API changes:** `chat_messages` populated
**Tests:** citation tests; injection tests; chat eval report.
**Completion:** chat answers cite evidence or state weak evidence.

## Phase 9 — Harden & launch (Stage C)

**Goal:** Production-ready.

**Tasks:**
1. Testing: user journeys, edge cases, invalid input, permissions, service failures, E2E.
2. Security audit (auth, secrets, injection, XSS, CSRF, prompt injection, uploads, abuse, data exposure, deps).
3. Code review pass (bugs, duplication, dead code, complexity, perf).
4. Load test with Locust; report measured speed/capacity.
5. Deployment: prod compose, secrets, migrations, HTTPS (Caddy), CORS, health checks, public demo link.
6. Monitoring: errors, uptime, DB health, resources, alerts, backups + tested restore.
7. Final audit: READY / READY WITH WARNINGS / NOT READY + findings by severity.
8. Portfolio: README, architecture diagram, measured results, demo script.

**Files:** all + `docs/RESTORE.md`, `README.md`
**Prereqs:** Phase 8
**Tests:** full suite green; load test report committed.
**Completion:** final audit verdict + public demo link.

---

## Interview questions (after each phase)

Per master prompt rule: after each build phase, 3 interview questions about that phase. I will ask them at phase completion.

## First task (start now, pending approval)

**Phase 0, Task 1 — Project setup skeleton.**

Approach: create monorepo folders, init Next.js + FastAPI, Docker Compose, tooling, base design tokens + UI components, CI. No features.

**Decision needed before I start:** confirm Ollama model `llama3.1:8b` (needs ~5GB RAM) vs lighter `phi3:mini`, and Caddy vs nginx for TLS. (Carried from ARCHITECTURE §11.)

Reply "approved" (or list changes) to begin Phase 0.
