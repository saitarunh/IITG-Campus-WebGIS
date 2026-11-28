
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_FILE = PROJECT_DIR / "campus_amenities.csv"

df = pd.read_csv(CSV_FILE)

# Basic data quality checks
print("\n=== DATA QUALITY ===")
print("Total records:", len(df))
print("Duplicate IDs:", df["place_id"].duplicated().sum())
print("Missing values:")
print(df.isna().sum().to_string())

# Count features by their original shapefile layer.
layer_summary = (
    df.groupby("layer")
    .size()
    .reset_index(name="feature_count")
    .sort_values("feature_count", ascending=False)
)

# Count features by the current category field.
category_summary = (
    df.groupby("category")
    .size()
    .reset_index(name="feature_count")
    .sort_values("feature_count", ascending=False)
)

# Count feature geometry types.
geometry_summary = (
    df.groupby("geometry_type")
    .size()
    .reset_index(name="feature_count")
    .sort_values("feature_count", ascending=False)
)

# Export summaries for later use in the WebGIS.
layer_summary.to_csv(
    PROJECT_DIR / "layer_summary.csv", index=False
)
category_summary.to_csv(
    PROJECT_DIR / "category_summary.csv", index=False
)
geometry_summary.to_csv(
    PROJECT_DIR / "geometry_summary.csv", index=False
)

print("\n=== FEATURES BY SOURCE LAYER ===")
print(layer_summary.to_string(index=False))

print("\n=== FEATURES BY GEOMETRY TYPE ===")
print(geometry_summary.to_string(index=False))

print("\n=== TOP 10 CATEGORIES ===")
print(category_summary.head(10).to_string(index=False))

print("\nAnalytics files saved successfully.")
