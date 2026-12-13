from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analytics import AnalyticsOverviewRow


def _require_breakdown(value):
    if not isinstance(value, dict) or not value:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gold analytics data is unavailable or uninitialized",
        )
    return value


def get_overview(database_engine, age_band: str | None = None):
    with Session(database_engine) as session:
        row = session.scalars(
            select(AnalyticsOverviewRow).order_by(
                AnalyticsOverviewRow.last_refreshed_at.desc(),
                AnalyticsOverviewRow.id.desc(),
            )
        ).first()

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gold analytics data is not generated yet",
        )

    age_breakdown = _require_breakdown(row.age_breakdown)
    los_breakdown = _require_breakdown(row.los_breakdown)
    prior_breakdown = _require_breakdown(row.prior_utilization_breakdown)

    if age_band:
        age_match = age_breakdown.get(age_band)
        if age_match is None:
            return {
                "total_encounters": 0,
                "readmission_rate_30d": 0.0,
                "age_breakdown": {},
                "los_breakdown": los_breakdown,
                "prior_utilization_breakdown": prior_breakdown,
                "last_refreshed_at": row.last_refreshed_at,
            }

        total_encounters = int(age_match["total_encounters"])
        return {
            "total_encounters": total_encounters,
            "readmission_rate_30d": float(age_match["readmission_rate_30d"]),
            "age_breakdown": {age_band: age_match},
            "los_breakdown": los_breakdown,
            "prior_utilization_breakdown": prior_breakdown,
            "last_refreshed_at": row.last_refreshed_at,
        }

    return {
        "total_encounters": row.total_encounters,
        "readmission_rate_30d": row.readmission_rate_30d,
        "age_breakdown": age_breakdown,
        "los_breakdown": los_breakdown,
        "prior_utilization_breakdown": prior_breakdown,
        "last_refreshed_at": row.last_refreshed_at,
    }
