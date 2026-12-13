from databricks.pipeline import bronze_ingest

source_csv = dbutils.widgets.get("source_csv")
output_dir = dbutils.widgets.get("output_dir")

bronze = bronze_ingest(source_csv, output_dir)
dbutils.notebook.exit(
    f"Ingested {len(bronze)} bronze records from {source_csv}"
)