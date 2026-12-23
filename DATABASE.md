# DATABASE: AI Incident Copilot

**Status:** Draft v1 — awaiting approval
**Depends on:** PRD.md, DESIGN.md, ARCHITECTURE.md (approved)
**Engine:** PostgreSQL 16 + pgvector
**Date:** 2026

---

## 1. Conventions

- PK: `uuid` (gen_random_uuid()) for all entities; `bigint` serial for high-volume append tables (metrics, logs) for insert speed.
- Timestamps: `timestamptz`, UTC. `created_at`, `updated_at`.
- Soft delete only where audit matters (users); hard delete for high-volume data via retention job.
- Money/counts: integers or `numeric`; never float for money (N/A here).
- Enums stored as `text` + CHECK constraint (easier migrations than PG enums).
- JSONB only for genuinely variable payloads (raw metric labels, redacted log extra).

## 2. ER diagram (text)

```
users ──< user_roles >── roles
users ──< audit_log
services ──< metrics
services ──< logs
services ──< alerts ──< incident_alerts >── incidents
incidents ──< root_cause_candidates
incidents ──< chat_messages
runbooks (standalone, vector-indexed)
model_runs (standalone)
```

## 3. Tables

### users
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| email | text UNIQUE NOT NULL | lowercased |
| password_hash | text NOT NULL | bcrypt |
| display_name | text | |
| is_active | bool default true | |
| created_at, updated_at | timestamptz | |

### roles (seeded: admin, engineer, viewer)

### user_roles (user_id, role_id) PK composite

### services
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| name | text UNIQUE NOT NULL | e.g. rate-limiter |
| description | text | |
| dependency_of | uuid[] | service ids this depends on (for RCA) |
| created_at | timestamptz | |

### metrics (high-volume)
| col | type | notes |
|---|---|---|
| id | bigint PK | |
| service_id | uuid FK NOT NULL | |
| name | text NOT NULL | request_rate, latency_p95, error_rate, cpu, memory |
| value | double precision NOT NULL | |
| labels | jsonb | extra dimensions |
| ts | timestamptz NOT NULL | metric timestamp |
| ingested_at | timestamptz default now() | |
| UNIQUE(service_id, name, ts) | dedupe | |

### logs (high-volume)
| col | type | notes |
|---|---|---|
| id | bigint PK | |
| service_id | uuid FK NOT NULL | |
| level | text CHECK in (debug,info,warn,error) | |
| message | text NOT NULL | already redacted |
| template | text | normalised drain template |
| cluster_id | int | assigned by clustering job |
| extra | jsonb | redacted structured fields |
| ts | timestamptz NOT NULL | |
| ingested_at | timestamptz default now() | |
| embedding | vector(384) | for retrieval (sentence-transformers all-MiniLM-L6-v2) |
| UNIQUE(service_id, ts, message) | dedupe | |

### alerts
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| service_id | uuid FK NOT NULL | |
| metric | text NOT NULL | |
| severity | text CHECK in (low,medium,high,critical) | |
| score | double precision | detector score |
| detector | text | zscore/isoforest/lstm |
| started_at | timestamptz NOT NULL | |
| resolved_at | timestamptz | |
| status | text CHECK in (open,acknowledged,resolved) | |
| created_at | timestamptz | |

### incidents
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| title | text NOT NULL | |
| severity | text | max of grouped alerts |
| status | text CHECK in (open,acknowledged,resolved) | |
| started_at | timestamptz NOT NULL | |
| resolved_at | timestamptz | |
| summary | text | LLM-generated, cached |
| created_at, updated_at | timestamptz | |

### incident_alerts (incident_id, alert_id) PK composite

### root_cause_candidates
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| incident_id | uuid FK NOT NULL | |
| service_id | uuid FK | |
| rank | int NOT NULL | |
| score | double precision | |
| reason | text | human-readable |
| evidence_ids | uuid[] | alert/log ids |
| created_at | timestamptz | |

### chat_messages
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| incident_id | uuid FK NOT NULL | |
| user_id | uuid FK NOT NULL | |
| role | text CHECK in (user,assistant) | |
| content | text NOT NULL | |
| citations | jsonb | array of evidence refs |
| created_at | timestamptz | |

### runbooks
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| title | text NOT NULL | |
| body | text NOT NULL | Markdown |
| embedding | vector(384) | |
| created_at, updated_at | timestamptz | |

### model_runs
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| detector | text NOT NULL | |
| version | text NOT NULL | MLflow run id / version |
| params | jsonb | |
| metrics | jsonb | precision, recall, f1, far, delay |
| trained_on_start, trained_on_end | timestamptz | |
| created_at | timestamptz | |

### audit_log
| col | type | notes |
|---|---|---|
| id | bigint PK | |
| user_id | uuid FK | |
| action | text NOT NULL | |
| target_type, target_id | text | |
| details | jsonb | |
| ip | inet | |
| created_at | timestamptz default now() | |

### injector_ground_truth (for eval)
| col | type | notes |
|---|---|---|
| id | uuid PK | |
| service_id | uuid FK | |
| fault_type | text | spike/slow_db/high_errors/memory_leak/crash |
| started_at | timestamptz NOT NULL | |
| ended_at | timestamptz | |
| details | jsonb | |
| created_at | timestamptz | |

## 4. Indexes (based on real queries)

- `metrics(service_id, name, ts DESC)` — dashboard time series
- `metrics(ts DESC)` — retention cleanup
- `logs(service_id, ts DESC)` — log viewer
- `logs(cluster_id)` — cluster view
- `logs` HNSW on `embedding` (pgvector) — RAG retrieval
- `alerts(service_id, started_at DESC)`, `alerts(status)`
- `incidents(status, started_at DESC)`
- `audit_log(created_at DESC)`, `audit_log(user_id)`
- `runbooks` HNSW on `embedding`

## 5. Access rules

- App connects as a single DB role `app_user` with CRUD on app tables; no DDL. Migrations run as `migrator` role.
- Read-only reporting role `readonly` for MLflow/BI (optional).
- RLS not used in v1 (single tenant); tenant_id column reserved as nullable for future (not in MVP to keep simple — **flagged as assumption**).

## 6. Sensitive data & redaction

- Redaction happens in the ingestion worker BEFORE insert: regex for emails, phone numbers, JWTs, API keys (`sk-`, `ghp_`, etc.), passwords in key=value, credit cards.
- `logs.message` and `logs.extra` store redacted versions only; original never persisted.
- Passwords stored only as bcrypt hashes in `users.password_hash`.
- No PII in metrics.
- Backups encrypted at rest (compose volume + host encryption); document restore procedure.

## 7. Retention (assumption from PRD)

- metrics: 30 days (nightly delete where `ts < now() - 30 days`)
- logs: 14 days
- audit_log: 365 days
- alerts/incidents/chat: kept indefinitely (small) but archivable
- Retention job runs as scheduled worker; logs counts deleted.

## 8. Migrations

- Alembic, one migration per logical change, reviewed in PR.
- Migrations are backward-compatible where possible (add column nullable → backfill → NOT NULL in separate migrations).
- Seed data: roles, demo services, sample runbooks via Alembic data migration or `scripts/seed.py`.

## 9. Seed data (dev)

- Roles: admin/engineer/viewer
- Demo users: one per role (passwords from env, not committed)
- Services: rate-limiter, task-api
- Runbooks: 3 short Markdown runbooks (high error rate, slow DB, memory leak) with embeddings
- Sample metrics/logs generated by running demo services + injector

## 10. Backups

- Daily `pg_dump` to a dated file in a mounted volume; 14-day retention of dumps.
- Tested restore documented in `docs/RESTORE.md` (to be created in Stage C).
- pgvector indexes rebuilt on restore (HNSW rebuilds automatically).

## 11. Assumptions & decisions needing approval

1. **Embedding dim 384** (all-MiniLM-L6-v2) — free, fast, good enough. Confirm or 768 (nomic-embed-text via Ollama).
2. **No RLS / single tenant in v1** — simpler. Confirm.
3. **Retention 30d/14d** (carried from PRD) — confirm.
4. **BigInt serial PKs for metrics/logs** vs UUID — faster inserts. Confirm.
5. **Storing LLM-generated incident summary** cached in `incidents.summary` — confirm.

---

**Next step (pending approval):** API.md — endpoints, auth, request/response formats, errors, pagination, external services, rate limits, env vars, failure handling. Reply "approved" or list changes.
