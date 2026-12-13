from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class BreakdownItem(BaseModel):
    total_encounters: int
    readmission_rate_30d: Optional[float] = None


class AnalyticsOverviewResponse(BaseModel):
    total_encounters: int
    readmission_rate_30d: float
    age_breakdown: dict[str, BreakdownItem]
    los_breakdown: dict[str, BreakdownItem]
    prior_utilization_breakdown: dict[str, BreakdownItem]
    last_refreshed_at: datetime
