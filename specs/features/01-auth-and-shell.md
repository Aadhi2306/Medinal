# Feature 01: Demo Authentication, Health Check & App Shell

## Goal
Stand up the runnable FastAPI backend skeleton, PostgreSQL connection, demo login endpoint (`FR-01`), health endpoint, and React navigation shell with experimental-use banner.

## Backend Requirements
- `GET /api/health` -> returns `{"status": "ok", "version": "0.1.0"}` (HTTP 200).
- `POST /api/auth/login` -> accepts `{"email": str, "password": str}`.
  - Valid demo credentials return HTTP 200 with `{"access_token": str, "token_type": "bearer", "user": {"email": str, "role": "admin" | "staff"}}`.
  - Invalid credentials return HTTP 401 with `{"detail": "Invalid email or password"}`.
- Demo accounts are:
  - `admin@mediintel.local` / `Admin@123` with role `admin`.
  - `staff@mediintel.local` / `Staff@123` with role `staff`.
- Configure demo account email and password values through environment variables (`DEMO_ADMIN_EMAIL`, `DEMO_ADMIN_PASSWORD`, `DEMO_STAFF_EMAIL`, and `DEMO_STAFF_PASSWORD`) and document the account values in `.env.example`. Never hardcode demo accounts or credentials in frontend code.
- Load `JWT_SECRET` and `DATABASE_URL` from environment variables via Pydantic Settings. Both settings are required at backend startup; use test overrides for them in `pytest`, including a test SQLite database URL and test secret.
- Provide `.env.example` for backend secrets and configuration.
- Issue JWT access tokens using the `HS256` algorithm with a 60-minute access-token expiration.
- Include `pytest` tests covering `/api/health`, valid login, and invalid login.

## Frontend Requirements
- React + Tailwind CSS + React Router app shell with sidebar/top navigation to:
  - Dashboard, Patient Analytics, Readmission Prediction, Documents, AI Assistant, AI Monitoring, Pipeline Monitoring.
- Login page integrated with `POST /api/auth/login` and protected routes.
- Store the access token and user role in `sessionStorage` after successful login.
- Include a Logout button in the header that clears `sessionStorage` and routes the browser to `/login`.
- Automatically redirect to `/login` and clear stored authentication state on HTTP 401 responses or invalid/expired access tokens.
- Persistent top/footer banner: *"Prototype Only: Uses synthetic/de-identified data. Not for clinical diagnosis or medical decisions."*

## Acceptance Criteria
- Backend starts cleanly and `pytest` passes.
- Frontend builds and navigates across all 7 placeholder pages after demo login.
- No secrets committed or exposed in frontend code.