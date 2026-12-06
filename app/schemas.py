from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

Category = Literal["backend", "frontend", "database", "network", "security", "infrastructure"]
Severity = Literal["low", "medium", "high", "critical"]

class PredictRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    ticket_id: str | None = Field(default=None, max_length=80)
    text: str = Field(min_length=10, max_length=12000)

class TriageRecord(BaseModel):
    category: Category
    severity: Severity
    affected_component: str = Field(min_length=2, max_length=100)
    summary: str = Field(min_length=10, max_length=500)

class PredictResponse(BaseModel):
    ticket_id: str | None
    prediction: TriageRecord
    model_version: str
    latency_ms: float

class BatchPredictRequest(BaseModel):
    items: list[PredictRequest] = Field(min_length=1, max_length=32)
