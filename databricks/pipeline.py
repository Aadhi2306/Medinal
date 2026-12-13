from datetime import datetime, timezone
import json
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.models.analytics import AnalyticsOverviewRow, Base


PLACEHOLDER_VALUES = {"?", "", "unknown", "not applicable", "not recorded"}
VALID_READMISSION_LABELS = {"<30", ">30", "NO"}


def bronze_ingest(source_csv: str, output_dir: str) -> pd.DataFrame:
    source_path = Path(source_csv)
    if not source_path.is_file():
        raise FileNotFoundError(f"Bronze source CSV not found: {source_path}")

    raw = pd.read_csv(source_path, dtype=str, keep_default_na=False)
    raw["_ingested_at"] = datetime.now(timezone.utc).isoformat()
    raw["_source_file"] = source_path.name

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    raw.to_parquet(destination / "bronze.parquet", index=False)
    raw.to_json(destination / "bronze.json", orient="records", indent=2)
    return raw


def silver_clean(bronze: pd.DataFrame) -> pd.DataFrame:
    if bronze.empty:
        raise ValueError("Bronze data is empty")

    required = {"encounter_id", "patient_nbr", "readmitted"}
    missing_columns = required.difference(bronze.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    silver = bronze.copy()
    for column in silver.columns:
        silver[column] = silver[column].apply(
            lambda value: pd.NA
            if isinstance(value, str)
            and value.strip().lower() in PLACEHOLDER_VALUES
            else value
        )

    silver["readmission_flag"] = silver["readmitted"].map(
        {"<30": 1, ">30": 0, "NO": 0}
    )
    validate_silver(silver)
    return silver


def validate_silver(silver: pd.DataFrame) -> None:
    if silver.empty:
        raise ValueError("Silver data is empty")
    if silver["encounter_id"].isna().all() or silver["patient_nbr"].isna().all():
        raise ValueError("All encounter IDs or patient numbers are null")
    invalid_labels = set(silver["readmitted"].dropna().unique()).difference(
        VALID_READMISSION_LABELS
    )
    if invalid_labels:
        raise ValueError(f"Invalid readmission labels: {sorted(invalid_labels)}")
    if silver["readmitted"].isna().any():
        raise ValueError("Null readmission labels are not valid")

    if "time_in_hospital" in silver.columns:
        numeric_los = pd.to_numeric(silver["time_in_hospital"], errors="coerce")
        if numeric_los.dropna().lt(1).any() or numeric_los.dropna().gt(14).any():
            raise ValueError("Length of stay values must be between 1 and 14")

    for column in (
        "number_outpatient",
        "number_emergency",
        "number_inpatient",
    ):
        if column in silver.columns:
            numeric_value = pd.to_numeric(silver[column], errors="coerce")
            if numeric_value.dropna().lt(0).any():
                raise ValueError(f"{column} values must be non-negative")


def _breakdown(silver: pd.DataFrame, column: str) -> dict:
    grouped = silver.groupby(column, dropna=False)
    result = {}
    for label, rows in grouped:
        key = "Unknown" if pd.isna(label) else str(label)
        total = int(len(rows))
        readmitted = int(rows["readmission_flag"].sum())
        result[key] = {
            "total_encounters": total,
            "readmission_rate_30d": round(readmitted / total, 6),
        }
    return result


def los_band(value) -> str:
    try:
        days = int(value)
    except (TypeError, ValueError):
        return "Unknown"
    if days <= 3:
        return "1-3"
    if days <= 7:
        return "4-7"
    if days <= 14:
        return "8-14"
    return "15+"


def prior_utilization_band(rows: pd.Series) -> str:
    try:
        prior = sum(int(rows[column]) for column in (
            "number_outpatient",
            "number_emergency",
            "number_inpatient",
        ))
    except (TypeError, ValueError, KeyError):
        return "Unknown"
    if prior == 0:
        return "0"
    if prior <= 2:
        return "1-2"
    return "3+"


def aggregate_gold(silver: pd.DataFrame) -> dict:
    validate_silver(silver)
    total_encounters = int(len(silver))
    readmitted = int(silver["readmission_flag"].sum())

    los = silver.copy()
    los["los_band"] = los["time_in_hospital"].apply(los_band)

    prior = silver.copy()
    prior["prior_utilization_band"] = prior.apply(
        prior_utilization_band,
        axis=1,
    )

    return {
        "total_encounters": total_encounters,
        "readmission_rate_30d": round(readmitted / total_encounters, 6),
        "age_breakdown": _breakdown(silver, "age"),
        "los_breakdown": _breakdown(los, "los_band"),
        "prior_utilization_breakdown": _breakdown(
            prior,
            "prior_utilization_band",
        ),
        "last_refreshed_at": datetime.now(timezone.utc).isoformat(),
    }


def write_gold(
    silver: pd.DataFrame,
    gold: dict,
    output_dir: str,
    database_url: str,
) -> dict:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    silver.to_parquet(destination / "silver.parquet", index=False)
    silver.to_json(destination / "silver.json", orient="records", indent=2)
    pd.json_normalize([gold]).to_parquet(
        destination / "gold_analytics.parquet",
        index=False,
    )
    (destination / "gold_analytics.json").write_text(
        json.dumps(gold, indent=2),
        encoding="utf-8",
    )

    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    refreshed_at = datetime.fromisoformat(gold["last_refreshed_at"])
    with Session(engine) as session:
        session.query(AnalyticsOverviewRow).delete()
        session.add(
            AnalyticsOverviewRow(
                total_encounters=gold["total_encounters"],
                readmission_rate_30d=gold["readmission_rate_30d"],
                age_breakdown=gold["age_breakdown"],
                los_breakdown=gold["los_breakdown"],
                prior_utilization_breakdown=gold["prior_utilization_breakdown"],
                last_refreshed_at=refreshed_at,
            )
        )
        session.commit()
    engine.dispose()
    return gold


def run_pipeline(source_csv: str, output_dir: str, database_url: str) -> dict:
    bronze = bronze_ingest(source_csv, output_dir)
    silver = silver_clean(bronze)
    silver_destination = Path(output_dir)
    silver_destination.mkdir(parents=True, exist_ok=True)
    gold = aggregate_gold(silver)
    return write_gold(silver, gold, output_dir, database_url)
