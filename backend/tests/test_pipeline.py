import pandas as pd
import pytest

from databricks.pipeline import aggregate_gold, silver_clean


def test_placeholder_values_are_normalized():
    bronze = pd.DataFrame(
        [
            {
                "encounter_id": "100",
                "patient_nbr": "500",
                "race": "?",
                "readmitted": "<30",
            }
        ]
    )

    silver = silver_clean(bronze)

    assert pd.isna(silver.loc[0, "race"])
    assert silver.loc[0, "readmission_flag"] == 1


def test_repeated_patient_numbers_are_preserved_as_encounters():
    bronze = pd.DataFrame(
        [
            {
                "encounter_id": "100",
                "patient_nbr": "500",
                "race": "Caucasian",
                "age": "[70-80)",
                "time_in_hospital": "3",
                "number_outpatient": "0",
                "number_emergency": "0",
                "number_inpatient": "1",
                "readmitted": "<30",
            },
            {
                "encounter_id": "101",
                "patient_nbr": "500",
                "race": "Caucasian",
                "age": "[70-80)",
                "time_in_hospital": "5",
                "number_outpatient": "0",
                "number_emergency": "0",
                "number_inpatient": "0",
                "readmitted": "NO",
            },
        ]
    )

    silver = silver_clean(bronze)
    gold = aggregate_gold(silver)

    assert list(silver["patient_nbr"]) == ["500", "500"]
    assert silver["encounter_id"].nunique() == 2
    assert gold["total_encounters"] == 2
    assert gold["readmission_rate_30d"] == 0.5


def test_empty_bronze_is_rejected():
    with pytest.raises(ValueError, match="Bronze data is empty"):
        silver_clean(pd.DataFrame())


def test_invalid_readmission_label_is_rejected():
    bronze = pd.DataFrame(
        [
            {
                "encounter_id": "100",
                "patient_nbr": "500",
                "readmitted": "INVALID",
            }
        ]
    )

    with pytest.raises(ValueError, match="Invalid readmission labels"):
        silver_clean(bronze)
