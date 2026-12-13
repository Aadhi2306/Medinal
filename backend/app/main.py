import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool

from app.models.analytics import AnalyticsOverviewRow, Base
from app.schemas.analytics import AnalyticsOverviewResponse
from app.services.analytics import get_overview


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    jwt_secret: str
    database_url: str
    demo_admin_email: str
    demo_admin_password: str
    demo_staff_email: str
    demo_staff_password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginUser(BaseModel):
    email: str
    role: Literal["admin", "staff"]


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: LoginUser


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    app.state.settings = settings
    if settings.database_url.startswith("sqlite"):
        app.state.database_engine = create_engine(
            settings.database_url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    else:
        app.state.database_engine = create_engine(settings.database_url)
    Base.metadata.create_all(app.state.database_engine)
    with app.state.database_engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    yield
    app.state.database_engine.dispose()


app = FastAPI(title="MediIntel API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "version": "0.1.0"}


@app.post("/api/auth/login", response_model=LoginResponse)
def login(request: LoginRequest):
    settings = app.state.settings

    if (
        request.email == settings.demo_admin_email
        and request.password == settings.demo_admin_password
    ):
        user = LoginUser(email=request.email, role="admin")
    elif (
        request.email == settings.demo_staff_email
        and request.password == settings.demo_staff_password
    ):
        user = LoginUser(email=request.email, role="staff")
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=60)
    access_token = jwt.encode(
        {
            "sub": user.email,
            "role": user.role,
            "exp": expires_at,
        },
        settings.jwt_secret,
        algorithm="HS256",
    )
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=user,
    )


@app.get("/api/analytics/overview", response_model=AnalyticsOverviewResponse)
def analytics_overview(age_band: str | None = None):
    return get_overview(app.state.database_engine, age_band)