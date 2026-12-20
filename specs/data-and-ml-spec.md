# MediIntel — Data and Machine Learning Specification

## 1. Overview

- Project: MediIntel
- Version: 1.0
- Status: Draft
- Related feature: FR-03-ML
- Environment: Databricks Free Edition and local development

This specification defines the data architecture, storage structure, preprocessing requirements, machine learning workflow and model artifact management for readmission risk prediction.

## 2. Data Sources

### Primary Dataset

- Name: UCI Diabetes 130-US Hospitals (1999–2008)
- Source: UCI Machine Learning Repository
- Dataset ID: 296
- Format: CSV
- Expected records: 101,766 hospital encounters
- Purpose: Model training, validation and evaluation

### Synthetic Dataset

- Path: databricks/data/synthetic_diabetes.csv
- Records: 12
- Purpose: Local development and automated testing

Synthetic dataset results shall not be presented as meaningful model performance.

## 3. Development Architecture

The project shall follow a hybrid development approach.

Local environment:

- VS Code
- Python
- Pandas
- Scikit-learn
- Pytest
- Git and GitHub

Databricks environment:

- PySpark
- Unity Catalog
- Delta Lake
- MLflow
- Scikit-learn
- XGBoost

The existing Feature 02 Pandas analytics pipeline shall remain unchanged.

## 4. Unity Catalog Structure

Proposed catalog: mediintel

| Schema | Purpose |
|---|---|
| raw | Source dataset storage |
| bronze | Raw encounter records |
| silver | Cleaned encounter records |
| gold | ML-ready features |
| ml | Model registration and management |

Proposed volume:

mediintel.raw.diabetes_source

Source file path:

/Volumes/mediintel/raw/diabetes_source/diabetic_data.csv

Catalog and schema names may be configured according to workspace permissions.

## 5. Bronze Layer

Table: mediintel.bronze.diabetes_encounters

Requirements:

- Read the source CSV using PySpark.
- Preserve original source columns.
- Initially ingest source columns as STRING.
- Add ingestion timestamp.
- Add source filename.
- Store records as a managed Delta table.
- Record ingestion counts.
- Support reproducible full-refresh ingestion without duplicating records.

Metadata columns:

| Column | Type |
|---|---|
| _ingested_at | TIMESTAMP |
| _source_file | STRING |

## 6. Silver Layer

Table: mediintel.silver.diabetes_encounters

Requirements:

- Replace recognised placeholder values with null.
- Validate required columns.
- Convert numerical columns to appropriate data types.
- Validate encounter identifiers.
- Detect duplicate encounter IDs.
- Reject or quarantine invalid records.
- Preserve legitimate repeated patient encounters.
- Generate the binary readmission target.

### Required Silver Columns

| Column | Data Type |
|---|---|
| encounter_id | STRING |
| patient_nbr | STRING |
| race | STRING |
| gender | STRING |
| age | STRING |
| time_in_hospital | INT |
| number_outpatient | INT |
| number_emergency | INT |
| number_inpatient | INT |
| readmitted | STRING |
| readmission_flag | INT |
| _ingested_at | TIMESTAMP |
| _source_file | STRING |

Additional source columns may be retained for exploratory data analysis.

## 7. Data Quality Rules

- encounter_id must not be null.
- patient_nbr must not be null.
- encounter_id must be unique in the accepted dataset.
- readmitted must contain one of: <30, >30, NO.
- time_in_hospital must be between 1 and 14 when present.
- Previous hospital visit counts must be non-negative integers when present.
- Invalid numeric strings must be detected and reported.
- Missing feature values may be retained for ML imputation.
- Records with missing or invalid targets must be rejected.
- Conflicting duplicate encounters must be investigated or quarantined.

Record the number of accepted and rejected records.

## 8. Gold ML Feature Layer

Table: mediintel.gold.readmission_features

Initial model features:

| Column | Type | Usage |
|---|---|---|
| age | STRING | Categorical feature |
| time_in_hospital | INT | Numerical feature |
| number_outpatient | INT | Numerical feature |
| number_emergency | INT | Numerical feature |
| number_inpatient | INT | Numerical feature |

Supporting columns:

- encounter_id: Traceability
- patient_nbr: Dataset splitting
- race: Fairness evaluation
- gender: Fairness evaluation
- readmission_flag: Target variable

Supporting columns shall not be included in the model input matrix.

## 9. Target Definition

Target column: readmission_flag

| Source Label | Target |
|---|---|
| <30 | 1 |
| >30 | 0 |
| NO | 0 |

Positive class: Recorded readmission within 30 days.

Negative class: No recorded readmission within 30 days.

Prediction point: End of the hospital encounter.

## 10. Exploratory Data Analysis

Before training, analyse:

- Total encounters.
- Unique patients.
- Duplicate encounters.
- Missing values by column.
- Numerical feature distributions.
- Age group distribution.
- Readmission class distribution.
- Class imbalance.
- Readmission rates across demographic groups.

Document the findings and dataset limitations.

## 11. Dataset Splitting

Grouping column: patient_nbr

Proposed allocation:

- Training: 70%
- Validation: 15%
- Testing: 15%

Random seed: 42

Requirements:

- Split records by patient group.
- Verify zero patient overlap between partitions.
- Verify both target classes exist in each partition.
- Report actual encounter and patient counts for each partition.
- Fit preprocessing exclusively on training data.
- Reserve the test dataset for final evaluation.

## 12. ML Preprocessing

Numerical features:

- Convert to numeric data types.
- Apply median imputation.
- Apply StandardScaler for Logistic Regression where appropriate.

Categorical features:

- Handle missing values.
- Apply OneHotEncoder.
- Ignore previously unseen categories during inference.

Use Scikit-learn ColumnTransformer and Pipeline to package preprocessing with each model.

Do not fit preprocessing on validation or test data.

## 13. Model Training

Baseline models:

- DummyClassifier for minimum performance comparison.
- LogisticRegression for the primary baseline.

Advanced model:

- XGBClassifier.

Requirements:

- Evaluate class imbalance.
- Document class weighting or other imbalance-handling techniques.
- Apply any resampling exclusively within training data.
- Use validation data for model comparison.
- Evaluate probability calibration.
- Do not use test data for hyperparameter tuning.

## 14. Model Evaluation

Required metrics:

- Accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- Average Precision
- Brier score
- Confusion matrix

Evaluate calibration using a reliability curve where feasible.

Report demographic subgroup performance where sample sizes permit.

Select the final model using validation performance, probability calibration and operational simplicity.

## 15. MLflow Experiment Tracking

Proposed experiment name:

mediintel-readmission-ml

Track:

- Algorithm name.
- Hyperparameters.
- Dataset checksum or Delta table version.
- Feature list.
- Random seed.
- Dataset partition sizes.
- Evaluation metrics.
- Preprocessing pipeline.
- Model artifact.
- Dependency versions.
- Git commit identifier.
- MLflow run ID.

## 16. Model Registration and Artifact Management

Proposed registered model name:

mediintel.ml.readmission_classifier

The approved model shall include its fitted preprocessing pipeline.

If Unity Catalog model registration is unavailable, use MLflow run artifacts and an explicit model version identifier.

Export the approved artifact for local FastAPI inference using a supported mechanism.

Only trusted model artifacts shall be loaded.

## 17. Risk Classification

| Probability | Risk Band |
|---|---|
| p < 0.30 | Low |
| 0.30 ≤ p ≤ 0.60 | Medium |
| p > 0.60 | High |

The risk thresholds are project-defined and are not clinically validated.

## 18. Reproducibility

Each model training run shall record:

- Source dataset version.
- Data processing configuration.
- Selected features.
- Random seed.
- Dependency versions.
- Model parameters.
- Git commit identifier.
- MLflow run ID.

## 19. Security and Privacy

- Use only public, synthetic or approved de-identified data.
- Never commit credentials or access tokens.
- Do not expose patient identifiers in prediction responses.
- Avoid logging sensitive encounter information.
- Keep environment-specific configuration outside source code.
- Use only trusted model artifacts.

## 20. Limitations

- The dataset represents historical diabetes encounters from 1999–2008.
- Results may not generalise to current hospital populations.
- Recorded outcomes may not capture every subsequent hospital admission.
- Patient-group splitting does not establish temporal generalisation.
- Risk thresholds are experimental.
- The model is not clinically validated.
- MediIntel is an educational prototype and must not be used for clinical decision-making.