# Feature 02: Medallion Data Pipeline & Analytics API

## Goal
Implement the Bronze -> Silver -> Gold data transformation pipeline (`databricks/notebooks/`) with data-quality checks and expose summary analytics via FastAPI (`GET /api/analytics/overview`) and React (`Dashboard` & `Patient Analytics` pages).

## Data & Pipeline Requirements
- Source: UCI Diabetes 130-US Hospitals dataset (or documented sample/synthetic CSV following the same schema).
- **Bronze:** Raw ingestion preserving source records and ingestion metadata without destructive filtering.
- **Silver:** Clean and validate records—handle missing/placeholder values (such as `?`) using documented rules, preserve `encounter_id` and `patient_nbr` safely without treating every row as a unique person, and derive a documented 30-day readmission indicator (`<30` vs non-`<30`).
- **Gold:** Produce curated analytics tables/aggregates (total encounters, overall 30-day readmission rate, breakdowns such as age band, length of stay, or prior utilization, and pipeline run/refresh timestamp).
- Include repeatable data-quality assertions/checks (non-empty tables, valid readmission label values, null/range checks).

## Backend & Frontend Requirements
- Add backend endpoint/service support for `GET /api/analytics/overview` (and optional filter query params if supported) backed by processed analytics output (with clear fallback/error handling if Gold data isn't generated yet—never silently inventing fake numbers).
- Display summary metrics, at least one chart/breakdown, pipeline status/last-refresh info, and the non-clinical prototype disclaimer in the UI.
- Add `pytest` tests for analytics service/endpoint behavior and invalid/missing data handling.

## Acceptance Criteria
- Bronze, Silver, and Gold steps run cleanly and document data-quality checks.
- `GET /api/analytics/overview` returns real processed metrics and passes `pytest`.
- UI renders analytics from the API with proper loading, empty, and error states.