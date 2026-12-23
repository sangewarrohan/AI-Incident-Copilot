"""Shared telemetry client for demo services."""
import os
import httpx
from datetime import datetime, timezone

INGEST_URL = os.getenv("INGEST_URL", "http://localhost:8000/api/v1")
SERVICE_TOKEN = os.getenv("SERVICE_TOKEN", "dev-token")
SERVICE_NAME = os.getenv("SERVICE_NAME", "unknown")


class TelemetryClient:
    def __init__(self, service_name: str):
        self.service_name = service_name
        self._client = httpx.AsyncClient(timeout=5.0)

    async def emit_metric(self, name: str, value: float, labels: dict | None = None):
        from datetime import datetime, timezone
        point = {
            "name": name,
            "value": value,
            "ts": datetime.now(timezone.utc).isoformat(),
            "labels": labels or {},
        }
        try:
            await self._client.post(
                f"{INGEST_URL}/ingest/metrics",
                json={"service": self.service_name, "points": [point]},
                headers={"X-Service-Token": SERVICE_TOKEN},
            )
        except Exception:
            pass  # best-effort; don't crash the service

    async def emit_log(self, level: str, message: str, extra: dict | None = None):
        from datetime import datetime, timezone
        entry = {
            "level": level,
            "message": message,
            "ts": datetime.now(timezone.utc).isoformat(),
            "extra": extra or {},
        }
        try:
            await self._client.post(
                f"{INGEST_URL}/ingest/logs",
                json={"service": self.service_name, "entries": [entry]},
                headers={"X-Service-Token": SERVICE_TOKEN},
            )
        except Exception:
            pass

    async def close(self):
        await self._client.aclose()
