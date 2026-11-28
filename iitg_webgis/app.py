
from pathlib import Path
from math import hypot
import geopandas as gpd
import networkx as nx

from flask import Flask, jsonify, request
from flask_cors import CORS
from pyproj import Transformer
from shapely.geometry import Point
from shapely.ops import unary_union

app = Flask(__name__)
CORS(app)

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent
GIS_DIR = PROJECT_DIR.parent / "IITG_UTM46N"
ROAD_FILE = GIS_DIR / "Roads.shp"

# Projected campus coordinates in metres
CRS = "EPSG:32646"
TO_WGS84 = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True)

# Initial walking-speed assumption; not an ML prediction
WALKING_SPEED_MPS = 1.2

G = nx.Graph()
PLACES = {}


def node_key(coord):
    """Round coordinates to centimetres for consistent graph nodes."""
    return (round(coord[0], 2), round(coord[1], 2))


def load_road_graph():
    if not ROAD_FILE.exists():
        raise FileNotFoundError(f"Roads file not found: {ROAD_FILE}")

    roads = gpd.read_file(ROAD_FILE).to_crs(CRS)
    roads = roads[
        roads.geometry.notna() & ~roads.geometry.is_empty
    ]

    merged = unary_union(list(roads.geometry))

    if merged.geom_type == "LineString":
        lines = [merged]
    elif merged.geom_type == "MultiLineString":
        lines = list(merged.geoms)
    else:
        lines = [
            geom for geom in getattr(merged, "geoms", [])
            if geom.geom_type == "LineString"
        ]

    for line in lines:
        coords = list(line.coords)

        for a, b in zip(coords[:-1], coords[1:]):
            start = node_key(a)
            end = node_key(b)

            distance = hypot(b[0] - a[0], b[1] - a[1])

            if distance > 0:
                G.add_edge(start, end, weight=distance)

    if G.number_of_nodes() == 0:
        raise ValueError("No usable road segments were found.")

    print(f"Loaded road graph: {G.number_of_nodes()} nodes, "
          f"{G.number_of_edges()} edges")


def load_places():
    """Load campus features as selectable route endpoints."""
    excluded = {"Roads", "IITGBoundary"}

    for shp in GIS_DIR.rglob("*.shp"):
        layer = shp.stem

        if layer in excluded:
            continue

        try:
            data = gpd.read_file(shp)

            if data.empty:
                continue

            data = data.to_crs(CRS)

            for idx, row in data.iterrows():
                geom = row.geometry

                if geom is None or geom.is_empty:
                    continue

                # Use the point itself or the polygon's representative point.
                # Representative points stay inside their polygon.
                if geom.geom_type in ("Point", "MultiPoint"):
                    point = (
                        geom if geom.geom_type == "Point"
                        else geom.representative_point()
                    )
                else:
                    point = geom.representative_point()

                props = row.drop(labels=["geometry"]).to_dict()

                preferred_name = None
                for field in ("Name", "name", "Type", "BldgType"):
                    value = props.get(field)
                    if value is not None and str(value).strip():
                        preferred_name = str(value).strip()
                        break

                label = f"{layer}: {preferred_name or f'Feature {idx}'}"
                place_id = f"{layer}:{idx}"

                # Find nearest road node and measure the connector distance.
                nearest_node = min(
                    G.nodes,
                    key=lambda n: hypot(
                        n[0] - point.x,
                        n[1] - point.y
                    )
                )

                connector_distance = hypot(
                    nearest_node[0] - point.x,
                    nearest_node[1] - point.y
                )

                PLACES[place_id] = {
                    "id": place_id,
                    "name": label,
                    "layer": layer,
                    "x": point.x,
                    "y": point.y,
                    "node": nearest_node,
                    "connector_distance_m": round(
                        connector_distance, 2
                    )
                }

        except Exception as exc:
            print(f"Skipping {shp.name}: {exc}")

    print(f"Loaded selectable campus places: {len(PLACES)}")


def place_summary(place):
    lon, lat = TO_WGS84.transform(place["x"], place["y"])

    return {
        "id": place["id"],
        "name": place["name"],
        "layer": place["layer"],
        "lat": lat,
        "lon": lon,
        "connector_distance_m": place["connector_distance_m"]
    }


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "road_nodes": G.number_of_nodes(),
        "road_edges": G.number_of_edges(),
        "places": len(PLACES)
    })


@app.get("/api/places")
def places():
    return jsonify([
        place_summary(place)
        for place in sorted(
            PLACES.values(),
            key=lambda p: p["name"].lower()
        )
    ])


@app.get("/api/route")
def route():
    origin_id = request.args.get("origin")
    destination_id = request.args.get("destination")

    if origin_id not in PLACES or destination_id not in PLACES:
        return jsonify({
            "error": "Choose a valid origin and destination."
        }), 400

    origin = PLACES[origin_id]
    destination = PLACES[destination_id]

    if origin_id == destination_id:
        return jsonify({"error": "Choose two different places."}), 400

    # Warn rather than silently pretending a distant place is on a road.
    max_connector_m = 100
    if (origin["connector_distance_m"] > max_connector_m or
            destination["connector_distance_m"] > max_connector_m):
        return jsonify({
            "error": (
                "At least one selected place is more than 100 m "
                "from the nearest road node. Check its location."
            ),
            "origin_connector_m": origin["connector_distance_m"],
            "destination_connector_m":
                destination["connector_distance_m"]
        }), 400

    try:
        path = nx.shortest_path(
            G,
            source=origin["node"],
            target=destination["node"],
            weight="weight"
        )
    except nx.NetworkXNoPath:
        return jsonify({
            "error": "No road route connects these places."
        }), 404

    road_distance = sum(
        G[a][b]["weight"]
        for a, b in zip(path[:-1], path[1:])
    )

    # Include the distance from each amenity to its snapped road node.
    total_distance = (
        road_distance
        + origin["connector_distance_m"]
        + destination["connector_distance_m"]
    )

    route_coords = []
    for x, y in path:
        lon, lat = TO_WGS84.transform(x, y)
        route_coords.append([lon, lat])

    return jsonify({
        "origin": origin["name"],
        "destination": destination["name"],
        "distance_m": round(total_distance, 1),
        "distance_km": round(total_distance / 1000, 3),
        "estimated_walking_minutes": round(
            total_distance / WALKING_SPEED_MPS / 60, 1
        ),
        "walking_speed_mps": WALKING_SPEED_MPS,
        "time_method": "Baseline estimate using assumed walking speed; not an ML prediction",
        "route": {
            "type": "LineString",
            "coordinates": route_coords
        }
    })


if __name__ == "__main__":
    load_road_graph()
    load_places()
    app.run(host="127.0.0.1", port=5000, debug=False)
