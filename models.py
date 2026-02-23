from pydantic import BaseModel
from typing import Dict


class LimitRequest(BaseModel):
    account_id: str
    current_limit: float
    gross_income: float
    requested_increase: float
    months_active: int
    reason: str
    customer_attributes: Dict[str, bool] = {}


class EvaluateRequest(BaseModel):
    customer_id: str
    requested_increase: float
    reason: str
