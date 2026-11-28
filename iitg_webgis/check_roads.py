
from pathlib import Path
import geopandas as gpd
from math import hypot

# Shapefiles are in the parent folder of iitg_webgis.
GIS_ROOT = Path(__file__).resolve().parent.parent

matches = list(GIS_ROOT.rglob("Roads.shp"))

if not matches:
    raise FileNotFoundError(
        f"Roads.shp was not found anywhere inside {GIS_ROOT}"
    )

roads_file = matches[0]
print("Found Roads.shp at:", roads_file)

roads = gpd.read_file(roads_file).to_crs("EPSG:32646")

print("Road file:", roads_file)
print("Road segments:", len(roads))

# Collect the start and end points of each road segment.
endpoints = []

for idx, geom in roads.geometry.items():
    if geom is None or geom.is_empty:
        continue

    lines = list(geom.geoms) if geom.geom_type == "MultiLineString" else [geom]

    for line in lines:
        coords = list(line.coords)
        endpoints.append((coords[0][0], coords[0][1]))
        endpoints.append((coords[-1][0], coords[-1][1]))

# Count endpoints that have another endpoint within 3 metres.
tolerance = 3.0
connected = 0
isolated = 0

for i, (x1, y1) in enumerate(endpoints):
    has_neighbour = any(
        i != j and hypot(x1 - x2, y1 - y2) <= tolerance
        for j, (x2, y2) in enumerate(endpoints)
    )

    if has_neighbour:
        connected += 1
    else:
        isolated += 1

print("Total road endpoints:", len(endpoints))
print("Endpoints near another endpoint:", connected)
print("Isolated endpoints:", isolated)
print("Endpoint tolerance:", tolerance, "metres")
