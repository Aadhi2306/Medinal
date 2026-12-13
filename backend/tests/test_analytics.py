from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.analytics import AnalyticsOverviewRow


@pytest.fixture
def analytics_client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
    monkeypatch.setenv("DEMO_ADMIN_EMAIL", "admin@mediintel.local")
    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", "Admin@123")
    monkeypatch.setenv("DEMO_STAFF_EMAIL", "staff@mediintel.local")
    monkeypatch.setenv("DEMO_STAFF_PASSWORD", "Staff@123")
    with TestClient(app) as client:
        yield client


def seed_overview(engine):
    with Session(engine) as session:
        session.add(
            AnalyticsOverviewRow(
                total_encounters=12,
                readmission_rate_30d=0.416667,
                age_breakdown={
                    "[70-80)": {
                        "total_encounters": 3,
                        "readmission_rate_30d": 0.666667,
                    },
                    "[60-70)": {
                        "total_encounters": 2,
                        "readmission_rate_30d": 0.5,
                    },
                },
                los_breakdown={
                    "1-3": {
                        "total_encounters": 2,
                        "readmission_rate_30d": 0.5,
                    }
                },
                prior_utilization_breakdown={
                    "0": {
                        "total_encounters": 4,
                        "readmission_rate_30d": 0.25,
                    }
                },
                last_refreshed_at=datetime.now(timezone.utc),
            )
        )
        session.commit()


def test_overview_without_gold_data_returns_503(analytics_client):
    response = analytics_client.get("/api/analytics/overview")

    assert response.status_code == 503
    assert response.json()["detail"] == "Gold analytics data is not generated yet"


def test_overview_returns_real_processed_metrics(analytics_client):
    seed_overview(analytics_client.app.state.database_engine)

    response = analytics_client.get("/api/analytics/overview")

    assert response.status_code == 200
    body = response.json()
    assert body["total_encounters"] == 12
    assert body["readmission_rate_30d"] == 0.416667
    assert body["age_breakdown"]["[70-80)"]["total_encounters"] == 3
    assert body["last_refreshed_at"]


def test_age_band_filter(analytics_client):
    seed_overview(analytics_client.app.state.database_engine)

    response = analytics_client.get(
        "/api/analytics/overview",
        params={"age_band": "[70-80)"},
    )

    assert response.status_code == 200
    assert response.json()["total_encounters"] == 3
    assert set(response.json()["age_breakdown"].keys()) == {"[70-80)"}


def test_age_band_filter_with_no_matching_real_data(analytics_client):
    seed_overview(analytics_client.app.state.database_engine)

    response = analytics_client.get(
        "/api/analytics/overview",
        params={"age_band": "[100-110)"},
    )

    assert response.status_code == 200
    assert response.json()["total_encounters"] == 0
    assert response.json()["age_breakdown"] == {}
