from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class MetricPoint(BaseModel):
    name: str
    value: float
    ts: datetime
    labels: dict = Field(default_factory=dict)


class IngestMetricsRequest(BaseModel):
    service: str
    points: list[MetricPoint]


class LogEntry(BaseModel):
    level: str = "info"
    message: str
    ts: datetime
    extra: dict = Field(default_factory=dict)


class IngestLogsRequest(BaseModel):
    service: str
    entries: list[LogEntry]


class IngestResponse(BaseModel):
    accepted: int
    duplicates: int = 0
