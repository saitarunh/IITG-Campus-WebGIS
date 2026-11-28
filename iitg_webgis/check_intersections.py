
from pathlib import Path
import geopandas as gpd
import networkx as nx
from shapely.ops import unary_union

GIS_ROOT = Path(__file__).resolve().parent.parent
matches = list(GIS_ROOT.rglob("Roads.shp"))

if not matches:
    raise FileNotFoundError("Could not find Roads.shp")

roads = gpd.read_file(matches[0]).to_crs("EPSG:32646")
roads = roads[roads.geometry.notna() & ~roads.geometry.is_empty]

# Split road lines at intersections
merged = unary_union(list(roads.geometry))

G = nx.Graph()

lines = (
    list(merged.geoms)
    if merged.geom_type == "MultiLineString"
    else [merged]
)

for line in lines:
    if line.geom_type != "LineString":
        continue

    coords = list(line.coords)

    for a, b in zip(coords[:-1], coords[1:]):
        if a != b:
            G.add_edge(
                (round(a[0], 2), round(a[1], 2)),
                (round(b[0], 2), round(b[1], 2)),
                weight=((b[0] - a[0]) ** 2 +
                        (b[1] - a[1]) ** 2) ** 0.5
            )

components = list(nx.connected_components(G))

print("Road features:", len(roads))
print("Graph nodes:", G.number_of_nodes())
print("Graph edges:", G.number_of_edges())
print("Connected road networks:", len(components))
print("Largest network nodes:",
      max((len(c) for c in components), default=0))
print("Small networks (nodes):",
      sorted(len(c) for c in components)[:20])
