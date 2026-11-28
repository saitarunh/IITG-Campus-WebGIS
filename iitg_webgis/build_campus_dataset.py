
from pathlib import Path
import pandas as pd
import geopandas as gpd
from pyproj import Transformer

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent
GIS_DIR = PROJECT_DIR.parent / "IITG_UTM46N"
UPDATED_EATERIES_DIR = PROJECT_DIR.parent / "Updated_Eateries"

OUTPUT_FILE = PROJECT_DIR / "campus_amenities.csv"

# Coordinate systems
PROJECTED_CRS = "EPSG:32646"

transformer = Transformer.from_crs(
    PROJECTED_CRS,
    "EPSG:4326",
    always_xy=True
)

# Exclude roads, campus boundary and old eateries
EXCLUDED_LAYERS = {
    "Roads",
    "IITGBoundary",
    "Eateries"
}

# Collect existing campus shapefiles
shapefiles = [
    shp for shp in GIS_DIR.rglob("*.shp")
    if shp.stem not in EXCLUDED_LAYERS
]

# Add updated eateries from the separate folder
if UPDATED_EATERIES_DIR.exists():
    updated_files = list(
        UPDATED_EATERIES_DIR.rglob("*.shp")
    )
    shapefiles.extend(updated_files)
else:
    raise FileNotFoundError(
        f"Updated eateries folder not found: {UPDATED_EATERIES_DIR}"
    )

records = []

for shp in sorted(shapefiles):

    print(f"Reading: {shp.name}")

    gdf = gpd.read_file(shp)

    if gdf.crs is None:
        print(f"Skipping {shp.name}: CRS is missing.")
        continue

    gdf = gdf.to_crs(PROJECTED_CRS)

    for idx, row in gdf.iterrows():

        geom = row.geometry

        if geom is None or geom.is_empty:
            continue

        # Find representative location
        point = (
            geom if geom.geom_type in ("Point", "MultiPoint")
            else geom.representative_point()
        )

        if point.geom_type == "MultiPoint":
            point = point.geoms[0]

        x = point.x
        y = point.y

        longitude, latitude = transformer.transform(x, y)

        # Extract original attributes
        attrs = row.drop(
            labels=["geometry"]
        ).to_dict()

        def first_value(keys):
            for key in keys:
                value = attrs.get(key)

                if value is not None and not pd.isna(value):
                    value = str(value).strip()

                    if value and value.lower() != "nan":
                        return value

            return None

        name = first_value([
            "Name", "name", "BldgName",
            "BuildingName", "Type", "BldgType"
        ])

        category = first_value([
            "Category", "category",
            "Type", "BldgType"
        ])

        records.append({
            "place_id": f"{shp.stem}:{idx}",
            "name": name or f"Feature {idx}",
            "category": category or shp.stem,
            "layer": shp.stem,
            "longitude": longitude,
            "latitude": latitude,
            "x_utm_m": x,
            "y_utm_m": y,
            "geometry_type": geom.geom_type
        })

# Create Pandas DataFrame
df = pd.DataFrame(records)

if df.empty:
    raise RuntimeError(
        "No campus features were found. Check the GIS folder."
    )

# Remove duplicate IDs
df = df.drop_duplicates(subset="place_id")

# Export dataset
df.to_csv(OUTPUT_FILE, index=False)

print("\n--- CAMPUS DATASET SUMMARY ---")
print(f"Total features: {len(df)}")
print(f"Unique categories: {df['category'].nunique()}")

print("\nFeatures by layer:")
print(df["layer"].value_counts().to_string())

print("\nFeatures by category:")
print(df["category"].value_counts().to_string())

print(f"\nCSV saved to: {OUTPUT_FILE}")

print("\nFirst five records:")
print(df.head().to_string(index=False))
