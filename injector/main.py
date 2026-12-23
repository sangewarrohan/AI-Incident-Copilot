"""Fault injector with ground truth recording."""
import os
import uuid
import httpx
import asyncio
from datetime import datetime, timezone
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Fault Injector")
API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")
SERVICE_TOKEN = os.getenv("SERVICE_TOKEN", "dev-token")

GROUND_TRUTH: list[dict] = []


class InjectRequest(BaseModel):
    service: str
    fault_type: str  # traffic_spike, slow_db, high_error_rate, memory_leak, service_crash
    duration_s: int = 60
    params: dict = {}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/run")
async def run_injector(req: InjectRequest):
    run_id = str(uuid.uuid4())
    record = {
        "id": run_id,
        "service": req.service,
        "fault_type": req.fault_type,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "duration_s": req.duration_s,
        "params": req.params,
        "status": "running",
    }
    GROUND_TRUTH.append(record)

    # Record ground truth to API
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            await client.post(
                f"{API_URL}/injector/runs",
                json=record,
                headers={"X-Service-Token": SERVICE_TOKEN},
            )
        except Exception:
            pass

    # Simulate fault effects (in real demo, would manipulate the target service)
    asyncio.create_task(_simulate_fault(run_id, req))
    return {"run_id": run_id, "status": "started"}


async def _simulate_fault(run_id: str, req: InjectRequest):
    await asyncio.sleep(req.duration_s)
    for r in GROUND_TRUTH:
        if r["id"] == run_id:
            r["status"] = "completed"
            r["ended_at"] = datetime.now(timezone.utc).isoformat()


@app.get("/runs")
async def list_runs():
    return GROUND_TRUTH


@app.get("/runs/{run_id}")
async def get_run(run_id: str):
    for r in GROUND_TRUTH:
        if r["id"] == run_id:
            return r
    return {"error": "not found"}
