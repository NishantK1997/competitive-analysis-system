
from pydantic import BaseModel, Field
from typing import Any


class ReportCallback(BaseModel):
    analysis_id: int = Field(gt=0)
    user_id: int = Field(gt=0)
    report_status: str
    report: dict[str, Any]
