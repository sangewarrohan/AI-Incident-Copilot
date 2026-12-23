"""Rate limiter demo service."""
import os
import time
import asyncio
import random
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import psutil

from services.shared.telemetry import TelemetryClient

app = FastAPI(title="Rate Limiter Service")
telemetry = TelemetryClient("rate-limiter")

# In-memory rate limit state
_buckets: dict[str, list[float]] = {}
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "100"))  # requests per minute


@app.middleware("http")
async def collect_metrics(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    latency = (time.time() - start) * 1000
    await telemetry.emit_metric("request_rate", 1.0)
    await telemetry.emit_metric("latency_p95", latency)
    if response.status_code >= 400:
        await telemetry.emit_metric("error_rate", 1.0)
    await telemetry.emit_metric("cpu", psutil.cpu_percent())
    await telemetry.emit_metric("memory", psutil.virtual_memory().percent)
    return response


@app.get("/health")
async def health():
    return {"status": "ok", "service": "rate-limiter"}


@app.get("/check")
async def check(client_id: str = "default"):
    now = time.time()
    window = 60.0
    bucket = _buckets.setdefault(client_id, [])
    # prune old
    bucket[:] = [t for t in bucket if now - t < window]
    if len(bucket) >= RATE_LIMIT:
        await telemetry.emit_log("warn", f"Rate limit exceeded for {client_id}", {"client_id": client_id})
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    bucket.append(now)
    return {"allowed": True, "remaining": RATE_LIMIT - len(bucket)}


@app.on_event("shutdown")
async def shutdown():
    await telemetry.close()
