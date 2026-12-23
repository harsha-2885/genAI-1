from typing import Any
from pydantic import BaseModel, ConfigDict


class Deal(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: str | None = None
    description: str | None = None
    link: str | None = None
    price: float | None = None
    predicted_market_price: float | None = None
    potential_savings: float | None = None
    discount_percentage: float | None = None
    reasoning: str | None = None


class WorkflowStatus(BaseModel):
    status: str
    message: str
    started_at: str | None = None
    completed_at: str | None = None
    return_code: int | None = None
    output: str | None = None
    error: str | None = None