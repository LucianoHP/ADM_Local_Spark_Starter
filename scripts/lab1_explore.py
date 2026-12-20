"""Explore the Bike Sharing CSV with Spark and save reproducible evidence."""
import json

from common import ROOT, ensure_dirs, spark_session


INPUT_PATH = ROOT / "data" / "raw" / "hour.csv"
OUTPUT_PATH = ROOT / "reports" / "lab1" / "bike_sharing_exploration.json"
SUMMARY_COLUMNS = ("temp", "hum", "windspeed", "cnt")

ensure_dirs()
spark = spark_session("Lab1-BikeSharing-Exploration")
try:
    df = spark.read.csv(str(INPUT_PATH), header=True, inferSchema=True)
    missing_columns = sorted(set(SUMMARY_COLUMNS) - set(df.columns))
    if missing_columns:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing_columns)}")
    if len(df.columns) != 17:
        raise ValueError(f"Expected 17 columns, found {len(df.columns)}")

    df.printSchema()
    df.show(10, truncate=False)
    row_count = df.count()
    print("Number of rows:", row_count)
    print("Number of columns:", len(df.columns))

    statistics = [
        row.asDict(recursive=True)
        for row in df.select(*SUMMARY_COLUMNS).describe().collect()
    ]
    print("Descriptive statistics:")
    for row in statistics:
        print(row)

    result = {
        "input_file": str(INPUT_PATH.relative_to(ROOT)),
        "row_count": row_count,
        "column_count": len(df.columns),
        "schema": [
            {
                "name": field.name,
                "type": field.dataType.simpleString(),
                "nullable": field.nullable,
            }
            for field in df.schema.fields
        ],
        "sample_rows": [
            row.asDict(recursive=True)
            for row in df.limit(10).collect()
        ],
        "descriptive_statistics": statistics,
        "summary_columns": list(SUMMARY_COLUMNS),
        "schema_inference_note": (
            "inferSchema is used for initial exploration only; Lab 2 should define "
            "an explicit schema."
        ),
    }
    OUTPUT_PATH.write_text(
        json.dumps(result, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    print(f"Evidence written to: {OUTPUT_PATH}")
finally:
    spark.stop()
