from pathlib import Path

import pandas as pd

from databricks.pipeline import aggregate_gold, write_gold

output_dir = dbutils.widgets.get("output_dir")
database_url = dbutils.widgets.get("database_url")

silver = pd.read_parquet(Path(output_dir) / "silver.parquet")
gold = aggregate_gold(silver)
gold = write_gold(silver, gold, output_dir, database_url)
dbutils.notebook.exit(
    f"Generated Gold analytics for {gold['total_encounters']} encounters"
)