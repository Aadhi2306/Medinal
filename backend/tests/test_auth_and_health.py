import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import Settings, app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
    monkeypatch.setenv("DEMO_ADMIN_EMAIL", "admin@mediintel.local")
    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", "Admin@123")
    monkeypatch.setenv("DEMO_STAFF_EMAIL", "staff@mediintel.local")
    monkeypatch.setenv("DEMO_STAFF_PASSWORD", "Staff@123")
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0"}


@pytest.mark.parametrize(
    ("email", "password", "role"),
    [
        ("admin@mediintel.local", "Admin@123", "admin"),
        ("staff@mediintel.local", "Staff@123", "staff"),
    ],
)
def test_valid_login(client, email, password, role):
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"] == {"email": email, "role": role}


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("admin@mediintel.local", "wrong-password"),
        ("unknown@mediintel.local", "Admin@123"),
        ("", ""),
    ],
)
def test_invalid_login(client, email, password):
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}


@pytest.mark.parametrize("missing_variable", ["JWT_SECRET", "DATABASE_URL"])
def test_missing_required_environment_variable(monkeypatch, missing_variable):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
    monkeypatch.setenv("DEMO_ADMIN_EMAIL", "admin@mediintel.local")
    monkeypatch.setenv("DEMO_ADMIN_PASSWORD", "Admin@123")
    monkeypatch.setenv("DEMO_STAFF_EMAIL", "staff@mediintel.local")
    monkeypatch.setenv("DEMO_STAFF_PASSWORD", "Staff@123")
    monkeypatch.delenv(missing_variable, raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)
