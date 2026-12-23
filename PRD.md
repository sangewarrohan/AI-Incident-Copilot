# PRD: AI Incident Copilot

**Status:** Draft v1 — awaiting approval
**Author:** Rohan Sangewar (final-year CS student, AI/ML focus)
**Date:** 2026

---

## 1. Problem

Small engineering teams running a handful of services waste hours during incidents: alerts fire individually, dashboards are noisy, and the root cause is found by guessing. There is no single place that groups related alerts, links them to evidence, and lets an on-call engineer ask "why is this happening?" and get a cited answer.

## 2. Users

| Persona | Needs |
|---|---|
| On-call engineer | Detect, triage, and resolve incidents fast; see evidence |
| SRE / platform | Tune detection, review model quality, inspect drift |
| Engineering manager | Status visibility, audit trail, post-incident review |
| Public visitor | Learn what the product does, request a demo |

## 3. Roles (server-enforced)

- **Admin:** manage users, services, thresholds, models, retention
- **Engineer:** view dashboards/incidents, acknowledge/resolve, chat, run injector in demo mode
- **Viewer:** read-only dashboards and incidents, no chat actions

## 4. User stories (MVP)

1. As an engineer, I see a live dashboard of request rate, latency, error rate, CPU, memory per service.
2. As an engineer, I am alerted when an anomaly is detected, with severity.
3. As an engineer, related alerts are grouped into one incident with a timeline.
4. As an engineer, I see ranked likely root causes with evidence links.
5. As an engineer, I chat with the copilot about an incident and get cited answers.
6. As an admin, I can inject faults (spike, slow DB, high errors, memory leak, crash) into demo services for testing.
7. As a viewer, I can read dashboards/incidents but cannot act.
8. As a public visitor, I can read a landing page and submit a "request a demo" form.

## 5. Features

### Core (MVP)
- Demo services: rate limiter + task API (2 services), built fresh
- Fault injector with recorded ground truth (what/when)
- Metrics + structured logs collection
- Late/duplicate/missing data handling
- PII/password/token redaction before storage
- Anomaly detection: rolling z-score → Isolation Forest → LSTM autoencoder
- Incident grouping + root-cause ranking (timing, dependencies, log clusters)
- Log message clustering
- Chat copilot with retrieval over logs + runbooks, citations, "evidence weak" honesty
- Auth (JWT + refresh), RBAC on server
- Live dashboard (Recharts), incident list/page, model performance page, admin page

### Public website (MVP)
- Landing page with CTA above the fold, sticky mobile CTA
- Request-a-demo form + thank-you page
- Custom 404
- Privacy policy + terms (drafts, marked for review)
- Favicon set, OG image, meta titles/descriptions
- robots.txt + sitemap.xml (public pages only); logged-in pages noindex
- Alt text, compressed images, mobile breakpoints, loading/error states
- Privacy-friendly analytics; cookie banner if non-essential cookies used

### Post-MVP
- Drift monitoring dashboards, retraining automation, MLflow model registry polish
- Multi-tenant orgs, SSO
- Email/Slack alerting

## 6. Non-functional requirements

- p95 API latency < 300ms for read endpoints under demo load
- Dashboard updates within 5s of data arrival
- Detection delay reported per model (target < 60s for obvious faults)
- False alarms/hour reported and tracked
- All secrets in env vars; no secrets in repo
- Audit log of admin actions
- Data retention: metrics 30 days, logs 14 days (configurable) — **assumption, needs approval**
- Backups: daily pg_dump, tested restore documented

## 7. Screens

Login, Live Dashboard, Incident List, Incident Page (timeline, evidence, cause, chat), Model Performance, Admin, Landing, Demo Form, Thank You, 404, Privacy, Terms.

## 8. Permissions matrix (server-enforced)

| Action | Admin | Engineer | Viewer |
|---|---|---|---|
| View dashboard/incidents | ✓ | ✓ | ✓ |
| Acknowledge/resolve incident | ✓ | ✓ | — |
| Chat with copilot | ✓ | ✓ | — |
| Run fault injector | ✓ | ✓ (demo mode) | — |
| Manage services/thresholds | ✓ | — | — |
| Manage users/models/retention | ✓ | — | — |

## 9. Data (high level; details in DATABASE.md)

services, metrics, logs, alerts, incidents, incident_alerts, root_cause_candidates, chat_messages, users, roles, audit_log, runbooks, model_runs.

## 10. Integrations

- PostgreSQL + pgvector (vectors for log/runbook retrieval)
- Redis Streams (metric/log ingestion)
- Ollama or hosted LLM (swappable, env-configured)
- MLflow (model versioning)
- GitHub Actions (CI), Docker Compose (dev/prod), Locust (load tests)

## 11. MVP scope

Stages A→B tasks 1–9 (project setup through LLM chat). Stage C hardening. Public website checklist included in front-end phase.

## 12. Out of scope (v1)

Multi-tenant orgs, SSO, email/Slack alerting, mobile native apps, paid LLMs without approval.

## 13. Success criteria

- All 4 anomaly detectors compared on precision/recall/F1/FAR/detection delay with a written report
- Fault injector ground truth matches detected incidents (recall ≥ 0.8 on injected faults)
- Every chat answer cites evidence or states weak evidence
- Final audit verdict READY or READY WITH WARNINGS
- Load test report with measured numbers
- Public landing page passes the website checklist (verified in final audit)

## 14. Assumptions & decisions needing approval

1. **Data retention** 30d metrics / 14d logs — confirm or change.
2. **Demo services built fresh** (no reuse of existing code) — confirmed by user.
3. **Public repo** — confirmed by user.
4. **Contact details** for landing page: placeholders marked "REVIEW BEFORE PUBLISH" for now (user chose skip). **Need real email + phone before launch.**
5. **LLM default:** Ollama (local, free) with swappable hosted option — confirm model (e.g., llama3.1:8b).
6. **Auth:** email+password + JWT refresh; no SSO in v1 — confirm.
7. **Analytics:** privacy-friendly (Plausible/Umami self-hosted) — confirm or pick.

## 15. Open questions

- Do you want a separate "admin can reset demo data" button? (recommended yes)
- Preferred brand name beyond "AI Incident Copilot"? (affects domain/OG)
- Dark mode default? (recommend system preference)

---

**Next step (pending approval):** DESIGN.md — visual direction, colours, type, spacing, components. Reply "approved" or list changes.
