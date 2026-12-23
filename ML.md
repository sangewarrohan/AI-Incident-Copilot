# ML: AI Incident Copilot

**Status:** Draft v1 — awaiting approval
**Depends on:** PRD.md, DESIGN.md, ARCHITECTURE.md, DATABASE.md, API.md (approved)
**Date:** 2026

---

## 1. Data sources

- **Metrics:** request_rate, latency_p95, error_rate, cpu_percent, memory_mb per service, from `metrics` table (1-min resolution after aggregation).
- **Logs:** structured logs from `logs` table, redacted, with drain-template normalisation.
- **Ground truth:** `injector_ground_truth` table (fault type, service, start/end).
- **Labels:** derived — a metric window is "anomalous" if it overlaps a ground-truth fault window (with 60s tolerance). No manual labelling in v1.

## 2. Features

Per (service, metric), sliding window of last N points (default 30). Features:
- raw value, rolling mean/std (window 5, 15, 30), z-score, diff, pct change
- For LSTM: sequence of last 30 normalised values (min-max per service/metric)
- Log features: template frequency per minute, new-template flag, error-level ratio

## 3. Data splits (time-based, strict)

- Train: first 70% of timeline (normal + any faults, but test faults excluded by time).
- Validation: next 15% (for threshold tuning).
- Test: last 15% (unseen faults; injector runs scheduled here).
- **Rule:** never shuffle; never leak future into past. Test incidents must be unseen by any detector training.

## 4. Baseline: rolling z-score

- Per (service, metric), rolling mean/std over window W (default 30).
- Anomaly if |z| > threshold (default 3.0), configurable per metric.
- Pros: instant, interpretable. Cons: misses contextual/collective anomalies.

## 5. Models

1. **Isolation Forest** (scikit-learn): trained on normal windows (features above). Contamination = estimated anomaly rate (~2%). Outputs anomaly score; threshold from validation PR curve.
2. **LSTM autoencoder** (PyTorch): sequence reconstruction; anomaly if reconstruction error > threshold (95th percentile of validation errors). 2-layer LSTM, hidden 64, trained with Adam, early stopping.

Both trained per-service initially; global model considered post-MVP.

## 6. Metrics & targets

Reported per detector on test set:
- Precision, Recall, F1
- False alarms per hour (FAR)
- Detection delay (seconds from fault start to first alert)
- AUC-PR

**Targets (aspirational, to be measured not claimed):**
- Recall ≥ 0.8 on injected faults
- FAR ≤ 2/hour
- Detection delay ≤ 60s for obvious faults (spike, crash)

## 7. Log clustering

- Drain-style template extraction (replace numbers/IDs with `<*>`).
- TF-IDF vectorisation of templates → DBSCAN (eps tuned on validation).
- Cluster IDs stored on `logs.cluster_id`.
- New templates in test/incident windows flagged as "novel" (potential RCA signal).

## 8. Root cause evaluation

- Ground truth: injector records fault type + service.
- RCA candidate is "correct" if top-1 service matches injected service AND fault type in candidate reason.
- Report top-1 accuracy and top-3 hit rate.
- Also qualitative review of evidence citations.

## 9. Chat answer evaluation

- Golden Q&A set (≥20 questions) written from real incidents, with expected evidence IDs.
- Metrics: citation presence (must cite ≥1 evidence), citation correctness (cited IDs relevant), "weak evidence" honesty (when no strong evidence, must say so), refusal to run commands.
- Manual review rubric: helpfulness 1-5, accuracy 1-5.

## 10. Retraining & drift

- Retrain triggers: scheduled weekly, or drift alert.
- Drift detection: PSI (population stability index) on feature distributions; alert if PSI > 0.2.
- MLflow: log params, metrics, artifacts (model, scaler, threshold). Model registry stages: Staging → Production (manual promotion by admin).
- Rollback: admin can set previous version active via API.

## 11. Reproducibility

- Fixed random seeds (42) for sklearn/torch/numpy.
- Training script `ml/train.py --detector zscore|isoforest|lstm --from --to`.
- Eval script `ml/eval.py` produces JSON + Markdown report in `docs/eval/`.
- Small golden datasets committed under `ml/data/golden/`.

## 12. Assumptions & decisions needing approval

1. **Embedding model** all-MiniLM-L6-v2 (384-dim) for log/runbook retrieval — free, fast. Confirm (vs nomic-embed-text via Ollama).
2. **Global vs per-service models:** per-service in v1 (simpler, less data needed). Confirm.
3. **LSTM in MVP?** Heavy dep (PyTorch ~2GB). Confirm including it, or defer to post-MVP and ship z-score + Isolation Forest first. **I recommend including but making it optional via env flag.**
4. **No manual labels** — derived from injector ground truth. Confirm.
5. **Drift threshold PSI 0.2** — standard. Confirm.

---

**Next step (pending approval):** AGENTS.md — coding rules for quality, naming, structure, reuse, dependencies, types, errors, secrets, testing, documentation and Git. Reply "approved" or list changes.
