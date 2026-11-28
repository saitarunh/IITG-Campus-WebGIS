
from pathlib import Path
import geopandas as gpd

# Both folders are siblings of iitg_website.
PARENT = Path(__file__).resolve().parent.parent
GIS_ROOT = PARENT / "IITG_UTM46N"

print("GIS folder:", GIS_ROOT)

files = list(GIS_ROOT.rglob("*.shp"))

if not files:
    print("No Shapefiles found. Check the folder name and location.")
else:
    for file in files:
        print("\n" + "=" * 50)
        print("FILE:", file.name)

        try:
            gdf = gpd.read_file(file)
            print("Features:", len(gdf))
            print("Geometry:", gdf.geom_type.value_counts().to_dict())
            print("CRS:", gdf.crs)
            print("Columns:", list(gdf.columns))
            print(gdf.drop(columns="geometry", errors="ignore").head(2))
        except Exception as error:
            print("Error:", error)
