# Feature 03 — Readmission Risk Prediction

## 1. Feature Overview

- Feature ID: FR-03-ML
- Project: MediIntel
- Branch: feature/03-readmission-ml
- Version: 1.0
- Status: Draft
- Priority: Must Have
- Development Approach: Hybrid (Local + Databricks Free Edition)

## 2. Objective

Develop an end-to-end machine learning pipeline that estimates the probability of hospital readmission within 30 days using historical diabetes encounter data.

Integrate the trained model with the MediIntel backend and frontend to display experimental readmission risk estimates.

## 3. Dataset

Primary dataset:

- UCI Diabetes 130-US Hospitals (1999–2008)
- Approximately 101,766 hospital encounters
- Public historical healthcare dataset

Testing dataset:

- databricks/data/synthetic_diabetes.csv
- Used exclusively for development, validation and automated testing
- Not suitable for meaningful model evaluation

## 4. Prediction Point

The prediction shall represent an experimental estimate made at the end of a hospital encounter, using information available by that point.

Features containing future readmission outcomes shall not be used as model inputs.

## 5. Target Variable

Source column: readmitted

Target column: readmission_flag

| Source Value | Target |
|---|---|
| <30 | 1 |
| >30 | 0 |
| NO | 0 |

The positive class represents recorded readmission within 30 days.

## 6. Initial Input Features

Categorical features:

- age

Numerical features:

- time_in_hospital
- number_outpatient
- number_emergency
- number_inpatient

Additional features may be introduced after exploratory data analysis and leakage assessment.

Race and gender shall initially be retained for exploratory analysis and fairness evaluation rather than prediction.

## 7. Excluded Features

The following columns shall not be used as model inputs:

- encounter_id
- patient_nbr
- readmitted
- readmission_flag
- _ingested_at
- _source_file

Patient identifiers shall only be used for grouping, validation and dataset splitting.

## 8. Data Engineering Requirements

- Upload the UCI dataset into a Unity Catalog Volume.
- Ingest source data using PySpark.
- Store raw records in a Bronze Delta table.
- Clean and validate records in a Silver Delta table.
- Generate an ML-ready feature dataset.
- Preserve the existing local Pandas analytics pipeline.
- Maintain reproducible data processing steps.

## 9. Data Quality Requirements

- Validate required columns.
- Handle missing values and placeholder values.
- Validate readmission labels.
- Convert numerical features to appropriate data types.
- Validate encounter identifiers.
- Detect duplicate encounter records.
- Reject or quarantine records with missing patient identifiers.
- Preserve legitimate repeated encounters for the same patient.
- Report dataset size and class distribution.

## 10. Data Preprocessing

Numerical preprocessing:

- Convert values to numerical data types.
- Apply median imputation for missing numerical values.
- Apply scaling where required by the model.

Categorical preprocessing:

- Handle missing categorical values.
- Apply one-hot encoding.
- Support previously unseen categories during inference.

Preprocessing shall be fitted only on training data and packaged with the trained model.

## 11. Dataset Splitting

Split the dataset by patient_nbr.

Proposed allocation:

- Training: 70%
- Validation: 15%
- Testing: 15%

No patient shall appear in multiple datasets.

Use a fixed random seed for reproducibility.

Verify that all partitions contain both target classes.

Use validation data for model selection and reserve the test dataset for final evaluation.

## 12. Model Training

Train and compare:

1. Logistic Regression — baseline model.
2. XGBoost Classifier — advanced model.

Evaluate class imbalance and document the selected handling strategy.

Evaluate probability calibration before using predicted probabilities for risk classification.

Select the final model using validation performance, calibration, reproducibility and inference requirements.

## 13. Model Evaluation

Record the following metrics:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- PR-AUC or Average Precision
- Confusion matrix
- Brier score

Accuracy alone shall not be used to determine model suitability.

Where sample sizes permit, evaluate performance across demographic groups and document limitations.

## 14. MLflow Requirements

Track each training experiment using MLflow.

Record:

- Model algorithm
- Hyperparameters
- Training and validation metrics
- Dataset version or checksum
- Dataset size
- Feature names
- Random seed
- Preprocessing pipeline
- Model artifacts
- MLflow run ID

Assign a reproducible version identifier to the selected model.

Store or export the approved model artifact using a method supported by the development and deployment environments.

## 15. Prediction Output

The prediction response shall include:

- Readmission probability
- Risk band
- Model version
- Experimental-use disclaimer

Risk classification:

| Probability | Risk Band |
|---|---|
| p < 0.30 | Low |
| 0.30 ≤ p ≤ 0.60 | Medium |
| p > 0.60 | High |

These thresholds are project-defined experimental categories and are not clinically validated.

## 16. Backend Requirements

- Implement a FastAPI prediction endpoint.
- Validate incoming feature values using Pydantic.
- Load the approved model and preprocessing artifact.
- Return probability, risk band and model version.
- Handle missing or unavailable model artifacts.
- Reject invalid input.
- Avoid logging unnecessary patient information.

The detailed endpoint contract shall be defined in specs/api-contracts.md.

## 17. Frontend Requirements

Implement a Readmission Prediction page.

The page shall provide:

- Input form for supported model features.
- Prediction submission button.
- Loading state.
- Input validation.
- Probability display.
- Risk band display.
- Model version display.
- Experimental-use disclaimer.
- Error handling.

## 18. Testing Requirements

Implement tests covering:

- Target encoding.
- Missing value handling.
- Feature selection.
- Patient-based dataset splitting.
- Absence of target leakage.
- Model training smoke test.
- Prediction input validation.
- Risk classification boundaries.
- Prediction response format.
- Model loading failures.

Existing Feature 01 and Feature 02 tests shall continue to pass.

## 19. Security and Limitations

- Use only public, synthetic or approved de-identified data.
- Never commit credentials or access tokens.
- Do not expose secrets in frontend code.
- Document historical dataset limitations.
- Do not present model outputs as medical advice.
- Do not use predictions for actual clinical decisions.

Required disclaimer:

"MediIntel provides experimental readmission risk estimates for educational and demonstration purposes only. It is not a medical device and must not be used for clinical decision-making."

## 20. Acceptance Criteria

- UCI dataset successfully ingested into Databricks.
- Bronze and Silver Delta tables created.
- ML-ready dataset generated.
- Patient overlap between dataset partitions is zero.
- Logistic Regression and XGBoost models trained and evaluated.
- Model metrics and artifacts recorded in MLflow.
- Final model selected and versioned.
- FastAPI prediction endpoint operational.
- React prediction page operational.
- Automated tests pass.
- Existing analytics functionality remains unaffected.
- Experimental-use disclaimer is displayed.
- Changes committed to feature/03-readmission-ml and submitted for pull-request review.

## 21. Out of Scope

- Real-time clinical decision support.
- Medical diagnosis or treatment recommendations.
- Production hospital integration.
- Real patient data ingestion.
- Automated model retraining.
- Clinical validation of risk thresholds.
- Migration of the existing Feature 02 local analytics pipeline.