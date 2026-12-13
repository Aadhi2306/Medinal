from sqlalchemy import DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime


class Base(DeclarativeBase):
    pass


class AnalyticsOverviewRow(Base):
    __tablename__ = "analytics_overview"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    total_encounters: Mapped[int] = mapped_column(Integer, nullable=False)
    readmission_rate_30d: Mapped[float] = mapped_column(Float, nullable=False)
    age_breakdown: Mapped[dict] = mapped_column(JSON, nullable=False)
    los_breakdown: Mapped[dict] = mapped_column(JSON, nullable=False)
    prior_utilization_breakdown: Mapped[dict] = mapped_column(JSON, nullable=False)
    last_refreshed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
