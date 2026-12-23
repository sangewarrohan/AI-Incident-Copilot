"""Task API demo service."""
import os
import time
import uuid
import psutil
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from services.shared.telemetry import TelemetryClient

app = FastAPI(title="Task API Service")
telemetry = TelemetryClient("task-api")

_tasks: dict[str, dict] = {}


@app.middleware("http")
async def collect_metrics(request, call_next):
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
    return {"status": "ok", "service": "task-api"}


@app.get("/tasks")
async def list_tasks():
    return list(_tasks.values())


@app.post("/tasks")
async def create_task(payload: dict):
    tid = str(uuid.uuid4())
    task = {"id": tid, "title": payload.get("title", "Untitled"), "status": "pending"}
    _tasks[tid] = task
    await telemetry.emit_log("info", f"Task created: {task['title']}", {"task_id": tid})
    return task


@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    if task_id not in _tasks:
        await telemetry.emit_log("warn", f"Task not found: {task_id}", {"task_id": task_id})
        raise HTTPException(status_code=404, detail="Task not found")
    return _tasks[task_id]


@app.on_event("shutdown")
async def shutdown():
    await telemetry.close()
