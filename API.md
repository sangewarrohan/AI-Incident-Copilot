# API: AI Incident Copilot

**Status:** Draft v1 — awaiting approval
**Depends on:** PRD.md, DESIGN.md, ARCHITECTURE.md, DATABASE.md (approved)
**Base URL:** `/api/v1`
**Date:** 2026

---

## 1. Conventions

- All endpoints under `/api/v1`. Public site has no API needs except demo form.
- Auth: `Authorization: Bearer <access_token>` (JWT). Refresh via httpOnly cookie at `/auth/refresh`.
- Content-Type `application/json`; errors as `{ "error": string, "code": string, "request_id": string }`.
- Timestamps ISO-8601 UTC.
- Pagination: cursor-based (`?cursor=&limit=`, default 50, max 200). Response `{ "items": [], "next_cursor": string|null }`.
- IDs are UUIDs (or bigint for metrics/logs rows).
- Rate limits returned via `X-RateLimit-*` headers; 429 on exceed.

## 2. Auth endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /auth/register | none (admin-only in prod; open in dev via flag) | Create user |
| POST | /auth/login | none | Returns access token + sets refresh cookie |
| POST | /auth/refresh | cookie | Rotates refresh, returns new access token |
| POST | /auth/logout | bearer | Revokes refresh token |
| GET | /auth/me | bearer | Current user + roles |

Login body: `{ "email", "password" }`. Response: `{ "access_token", "token_type": "bearer", "expires_in", "user": {...} }`.

## 3. Services

| Method | Path | Role | Description |
|---|---|---|---|
| GET | /services | viewer+ | List services |
| POST | /services | admin | Create service |
| GET | /services/{id} | viewer+ | Service detail + health |
| PATCH | /services/{id} | admin | Update (incl. dependencies) |
| DELETE | /services/{id} | admin | Delete (cascades metrics/logs) — confirm prompt |

## 4. Metrics & logs

| Method | Path | Role | Description |
|---|---|---|---|
| GET | /metrics | viewer+ | Query time series: `?service_id=&name=&from=&to=&step=` |
| GET | /metrics/latest | viewer+ | Latest value per (service, metric) |
| GET | /logs | viewer+ | Query logs: `?service_id=&level=&from=&to=&q=&cursor=` |
| GET | /logs/{id} | viewer+ | Single log entry |

Ingestion (internal, used by demo services + injector):
| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /ingest/metrics | API key (service token) | Batch metrics |
| POST | /ingest/logs | API key | Batch logs |

Ingest body metrics: `{ "service": "rate-limiter", "points": [{"name","value","ts","labels":{}}] }`. Max 1000 points/request. Returns `{ "accepted": int, "duplicates": int }`.

## 5. Alerts & incidents

| Method | Path | Role | Description |
|---|---|---|---|
| GET | /alerts | viewer+ | List alerts (filters: service, severity, status, from/to) |
| GET | /alerts/{id} | viewer+ | Alert detail |
| PATCH | /alerts/{id} | engineer+ | Acknowledge/resolve |
| GET | /incidents | viewer+ | List incidents |
| GET | /incidents/{id} | viewer+ | Incident detail (alerts, timeline, RCA, chat) |
| PATCH | /incidents/{id} | engineer+ | Acknowledge/resolve, add note |
| GET | /incidents/{id}/timeline | viewer+ | Ordered events |
| GET | /incidents/{id}/root-causes | viewer+ | Ranked candidates |
| POST | /incidents/{id}/chat | engineer+ | Send chat message; SSE stream response |

Chat request: `{ "message": string }`. Response: SSE stream of `{ "type": "token"|"citation"|"done", "data": ... }`.

## 6. Models

| Method | Path | Role | Description |
|---|---|---|---|
| GET | /models/runs | viewer+ | List model runs (filters: detector) |
| GET | /models/runs/{id} | viewer+ | Run detail + metrics |
| POST | /models/train | admin | Trigger training (async job) |
| GET | /models/active | viewer+ | Active model per detector |
| PATCH | /models/active | admin | Set active model |

## 7. Admin

| Method | Path | Role | Description |
|---|---|---|---|
| GET | /admin/users | admin | List users |
| POST | /admin/users | admin | Create user |
| PATCH | /admin/users/{id} | admin | Update role/active |
| GET | /admin/audit-log | admin | Paginated audit log |
| GET | /admin/thresholds | admin | Get detection thresholds |
| PATCH | /admin/thresholds | admin | Update thresholds |
| GET | /admin/retention | admin | Retention settings |
| PATCH | /admin/retention | admin | Update retention |
| POST | /admin/demo/reset | admin | Reset demo data |

## 8. Injector (demo)

| Method | Path | Role | Description |
|---|---|---|---|
| POST | /injector/run | engineer+ | Run fault: `{service, fault_type, duration_s, params}` |
| GET | /injector/runs | engineer+ | List runs (ground truth) |
| GET | /injector/runs/{id} | engineer+ | Run detail |

Fault types: `traffic_spike`, `slow_db`, `high_error_rate`, `memory_leak`, `service_crash`.

## 9. Public (landing page)

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /public/demo-request | none | Submit demo request form |

Body: `{ "name", "email", "company", "role", "message?" }`. Validated, stored in `demo_requests` table (added), rate-limited 5/hour/IP. Returns 204. No PII logged beyond table.

## 10. Errors

| Code | HTTP | Meaning |
|---|---|---|
| validation_error | 422 | Pydantic validation failed (details in `details`) |
| unauthorized | 401 | Missing/invalid token |
| forbidden | 403 | Role insufficient |
| not_found | 404 | Resource missing |
| conflict | 409 | Duplicate / state conflict |
| rate_limited | 429 | Too many requests |
| server_error | 500 | Internal (no stack trace to client) |
| service_unavailable | 503 | Dependency down |

## 11. Rate limits

- Login: 10/min per IP + 5/min per email.
- Ingestion: 60/min per service token.
- Chat: 20/min per user.
- Demo request: 5/hour per IP.
- Global: 300/min per user.

## 12. External services

- Ollama (or hosted LLM) at `LLM_BASE_URL` — timeout 30s, retries 2.
- MLflow at `MLFLOW_TRACKING_URI` — timeout 10s.
- None else (no paid APIs without approval).

## 13. Environment variables

```
# Core
APP_ENV=dev|prod
SECRET_KEY=...
DATABASE_URL=postgresql+asyncpg://...
REDIS_URL=redis://...
CORS_ORIGINS=http://localhost:3000

# Auth
ACCESS_TOKEN_TTL_MIN=15
REFRESH_TOKEN_TTL_DAYS=7

# LLM (swappable)
LLM_PROVIDER=ollama|openai
LLM_BASE_URL=http://ollama:11434/v1
LLM_MODEL=llama3.1:8b
LLM_API_KEY=            # only for hosted

# MLflow
MLFLOW_TRACKING_URI=http://mlflow:5000

# Embeddings
EMBEDDING_MODEL=all-MiniLM-L6-v2
EMBEDDING_DIM=384

# Retention
METRICS_RETENTION_DAYS=30
LOGS_RETENTION_DAYS=14

# Demo
DEMO_MODE=true
ALLOW_OPEN_REGISTRATION=false
```

## 14. Failure handling

- DB down → /ready returns 503, API returns 503 for dependent routes; ingestion buffers in Redis up to 10k entries.
- Redis down → ingestion returns 503; dashboard shows stale data with banner.
- LLM down → chat returns `{ "error": "copilot_unavailable" }` + evidence list still returned; suggestions disabled.
- Detector crash → logged, alert not created, metric `detector_errors` incremented; other detectors continue.

## 15. Assumptions & decisions needing approval

1. **Cursor pagination** over offset — better for live data. Confirm.
2. **SSE for chat** (not WebSocket) — consistent with dashboard. Confirm.
3. **Service-token auth for ingestion** (shared secret in env of demo services) — simple for demo. Confirm.
4. **`demo_requests` table** added for landing form (not in DATABASE.md) — will add migration. Confirm.
5. **Open registration flag** for dev only; prod requires admin-created users. Confirm.

---

**Next step (pending approval):** ML.md — data sources, labels, features, splits, baseline, models, metrics/targets, RCA eval, chat eval, retraining/drift. Reply "approved" or list changes.
