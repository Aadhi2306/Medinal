from pathlib import Path

import pandas as pd

from databricks.pipeline import silver_clean

output_dir = dbutils.widgets.get("output_dir")
bronze_path = Path(output_dir) / "bronze.parquet"
bronze = pd.read_parquet(bronze_path)
silver = silver_clean(bronze)

destination = Path(output_dir)
silver.to_parquet(destination / "silver.parquet", index=False)
silver.to_json(destination / "silver.json", orient="records", indent=2)
dbutils.notebook.exit(f"Validated {len(silver)} silver records")