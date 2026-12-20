# MediIntel — API Contracts

## 1. Overview

- Project: MediIntel
- Specification version: 1.0
- Status: Draft
- Backend framework: FastAPI
- Current application version: 0.1.0
- API prefix: /api
- Data format: JSON

This document describes the existing API endpoints and defines the proposed Feature 03 readmission prediction contracts.

## 2. Base URLs

Local development:

- Backend: http://localhost:8000
- Frontend: http://localhost:5173
- Swagger documentation: http://localhost:8000/docs

Production URLs shall be configured during deployment.

## 3. Authentication

The application uses JWT-based demo authentication.

- Algorithm: HS256
- Token expiration: 60 minutes
- Supported roles: admin, staff
- Token type: bearer

Protected endpoints shall receive the access token through the Authorization header:

Authorization: Bearer ACCESS_TOKEN

Feature 03 prediction and model metrics endpoints shall require a valid token.

Both admin and staff roles shall be permitted to access these endpoints.

Existing Feature 01 and Feature 02 endpoint behaviour shall remain unchanged.

## 4. Endpoint Summary

| Method | Endpoint | Authentication | Status |
|---|---|---|---|
| GET | /api/health | No | Existing |
| POST | /api/auth/login | No | Existing |
| GET | /api/analytics/overview | Not enforced currently | Existing |
| POST | /api/predict | Required | Proposed |
| GET | /api/model/metrics | Required | Proposed |

## 5. Health Endpoint

Method: GET

Path: /api/health

Purpose: Verify application availability.

Successful response — HTTP 200:

```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

Existing behaviour shall remain unchanged.

## 6. Login Endpoint

Method: POST

Path: /api/auth/login

Request:

```json
{
  "email": "staff@example.com",
  "password": "example-password"
}
```

Successful response — HTTP 200:

```json
{
  "access_token": "example-jwt-token",
  "token_type": "bearer",
  "user": {
    "email": "staff@example.com",
    "role": "staff"
  }
}
```

Invalid credentials — HTTP 401:

```json
{
  "detail": "Invalid email or password"
}
```

Actual demo credentials shall be configured through environment variables.

## 7. Analytics Overview Endpoint

Method: GET

Path: /api/analytics/overview

Optional query parameter:

- age_band: string

Purpose:

Retrieve processed Gold analytics through the existing analytics service.

Supported analytics include:

- Total encounters.
- Overall 30-day readmission rate.
- Age breakdown.
- Length-of-stay breakdown.
- Prior utilisation breakdown.
- Last refresh timestamp.

The existing AnalyticsOverviewResponse schema shall remain authoritative.

Feature 03 shall not modify the existing analytics response contract.

## 8. Readmission Prediction Endpoint

Method: POST

Path: /api/predict

Authentication: Required

Allowed roles: admin, staff

Purpose:

Generate an experimental estimate of recorded hospital readmission within 30 days using the approved trained model.

### 8.1 Request Schema

| Field | Type | Required | Validation |
|---|---|---|---|
| age | string | Yes | Supported age category |
| time_in_hospital | integer | Yes | 1–14 |
| number_outpatient | integer | Yes | Non-negative |
| number_emergency | integer | Yes | Non-negative |
| number_inpatient | integer | Yes | Non-negative |

Supported age categories:

- [0-10)
- [10-20)
- [20-30)
- [30-40)
- [40-50)
- [50-60)
- [60-70)
- [70-80)
- [80-90)
- [90-100)

All five input fields shall be required and non-null for API requests.

Unexpected input fields shall be rejected.

Patient identifiers, demographic attributes excluded from training, and target variables shall not be accepted.

### 8.2 Example Request

```json
{
  "age": "[60-70)",
  "time_in_hospital": 5,
  "number_outpatient": 1,
  "number_emergency": 0,
  "number_inpatient": 2
}
```

### 8.3 Successful Response

HTTP status: 200

```json
{
  "probability": 0.42,
  "risk_band": "Medium",
  "model_version": "1.0.0",
  "disclaimer": "MediIntel provides experimental readmission risk estimates for educational and demonstration purposes only. It is not a medical device and must not be used for clinical decision-making."
}
```

The example probability and model version are illustrative.

### 8.4 Response Schema

| Field | Type | Description |
|---|---|---|
| probability | float | Positive-class probability between 0 and 1 |
| risk_band | string | Low, Medium or High |
| model_version | string | Identifier of the loaded model |
| disclaimer | string | Required non-clinical disclaimer |

### 8.5 Risk Classification

- Low: probability < 0.30
- Medium: 0.30 <= probability <= 0.60
- High: probability > 0.60

Risk classification shall use the unrounded model probability.

The frontend may round the probability for display.

The thresholds are experimental and are not clinically validated.

### 8.6 Prediction Workflow

1. Validate the JWT access token.
2. Verify the authorised user role.
3. Validate request fields using Pydantic.
4. Check that the approved model is available.
5. Convert the request into the expected model input format.
6. Apply the fitted preprocessing pipeline.
7. Calculate the positive-class probability.
8. Validate that the probability is finite and within the range 0–1.
9. Determine the risk band.
10. Return the prediction response.

The backend shall not retrain the model during prediction requests.

## 9. Model Metrics Endpoint

Method: GET

Path: /api/model/metrics

Authentication: Required

Allowed roles: admin, staff

Purpose:

Return stored evaluation metrics and metadata for the approved model currently used by the prediction endpoint.

### 9.1 Response Schema

| Field | Type |
|---|---|
| model_version | string |
| model_name | string |
| mlflow_run_id | string |
| trained_at | ISO 8601 datetime |
| evaluation_split | string |
| accuracy | float |
| precision | float |
| recall | float |
| f1_score | float |
| roc_auc | float |
| average_precision | float |
| brier_score | float |
| classification_threshold | float |
| confusion_matrix | array of integer arrays |
| disclaimer | string |

### 9.2 Evaluation Requirements

- Metrics shall originate from the approved model's recorded evaluation results.
- Final reported metrics shall be based on the held-out test dataset.
- The confusion matrix shall use label order [0, 1].
- Classification threshold shall be recorded separately from risk-band thresholds.
- Model version shall match the model used by the prediction endpoint.
- Metrics shall not be fabricated or generated from the synthetic smoke-test dataset.
- Missing evaluation artifacts shall produce an explicit error.

## 10. Error Handling

Use FastAPI HTTPException and standard Pydantic validation responses.

| HTTP Status | Meaning |
|---|---|
| 200 | Successful request |
| 401 | Missing, invalid or expired authentication token |
| 403 | User role is not authorised |
| 422 | Invalid request data |
| 500 | Unexpected internal processing error |
| 503 | Model or evaluation artifact unavailable |

Example model-unavailable response — HTTP 503:

```json
{
  "detail": "Readmission model is unavailable"
}
```

Internal errors shall not expose stack traces, credentials or sensitive information.

## 11. Model Configuration

Proposed environment variables:

- READMISSION_MODEL_PATH
- READMISSION_METRICS_PATH

The model version shall be obtained from the approved artifact metadata.

Requirements:

- Load only trusted model artifacts.
- Package the fitted preprocessing pipeline with the trained model.
- Validate model and metrics version consistency.
- Avoid loading the model repeatedly for every request.
- Allow the existing health and analytics endpoints to operate when the readmission model is unavailable.
- Return HTTP 503 for affected ML endpoints when required artifacts are unavailable.

## 12. Backend File Structure

Proposed new files:

- backend/app/schemas/readmission.py
- backend/app/services/readmission.py
- backend/app/auth.py
- backend/tests/test_readmission.py

Modify:

- backend/app/main.py

Existing analytics models, schemas and services shall remain unchanged.

## 13. Frontend Integration

The Readmission Prediction page shall:

- Collect all required model features.
- Validate input values.
- Send the JWT bearer token.
- Submit requests to POST /api/predict.
- Display a loading state.
- Display the returned probability.
- Display the returned risk band.
- Display the model version.
- Display the required disclaimer.
- Handle authentication failures.
- Handle validation errors.
- Handle model unavailability.

The frontend shall not independently calculate risk bands or fabricate prediction results.

## 14. Testing Requirements

Automated tests shall cover:

- Successful authenticated prediction.
- Missing authentication token.
- Invalid authentication token.
- Expired authentication token.
- Unauthorised role.
- Missing required fields.
- Invalid age category.
- Invalid hospital stay duration.
- Negative utilisation counts.
- Unexpected request fields.
- Probability validation.
- Risk band boundaries.
- Model unavailable response.
- Model metrics unavailable response.
- Model version consistency.
- Existing endpoint regression tests.

Use deterministic mock model artifacts for API unit tests.

## 15. Security and Limitations

- Never commit API keys, passwords or JWT secrets.
- Never expose secrets through frontend code.
- Do not log unnecessary patient or encounter information.
- Validate tokens and input data on the backend.
- Use HTTPS for deployed environments.
- Use only public, synthetic or approved de-identified data.
- All prediction outputs are experimental.
- MediIntel must not be used for clinical decision-making.

## 16. Future Endpoints

The following capabilities are reserved for later features:

- Document upload and management.
- RAG-based AI assistant.
- Prompt governance.
- AI monitoring.
- Pipeline monitoring.

Their API contracts shall be defined before implementation.