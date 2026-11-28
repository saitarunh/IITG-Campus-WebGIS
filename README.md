# IITG Campus WebGIS – Interactive Campus Amenities & Navigation System

An interactive WebGIS application developed to visualize, explore, analyze, and navigate campus amenities at **Indian Institute of Technology Guwahati (IITG)**.

The project integrates geospatial data processing, web mapping, machine learning-based spatial clustering, and road-network shortest-path navigation into a unified web application.

---

## Project Overview

Navigating a large university campus and locating essential amenities can be challenging. This project addresses that problem by providing an interactive geographic information system that allows users to explore campus facilities, visualize spatial distributions, and identify routes between selected locations.

The application combines QGIS, GeoServer, Leaflet, Python, Flask, GeoPandas, Scikit-learn, and NetworkX.

## Key Features

- **Interactive Campus Map:** Visualizes IIT Guwahati campus amenities using OpenStreetMap as the basemap.
- **Multiple GIS Layers:** Integrates 15 geospatial layers, including roads, hostels, residential areas, eateries, lakes, utilities, activity areas, and other campus facilities.
- **Spatial Data Processing:** Processes campus shapefiles and converts spatial data into structured datasets using GeoPandas and Pandas.
- **ML-Based Spatial Clustering:** Applies K-Means clustering to identify geographical groupings of campus amenities.
- **Shortest-Path Navigation:** Uses Dijkstra's algorithm and NetworkX to calculate routes through the campus road network.
- **Route Information:** Displays the selected route, calculated distance, and estimated walking time.
- **Updated Eateries Dataset:** Incorporates updated campus eateries data into the spatial analysis dataset.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Backend development and data processing |
| Flask | REST API development |
| GeoPandas | Geospatial data processing |
| Pandas | Dataset preparation and analysis |
| Shapely | Geometric operations |
| PyProj | Coordinate reference system transformations |
| Scikit-learn | K-Means clustering |
| NetworkX | Road-network analysis and shortest-path routing |
| QGIS | Spatial data preparation and visualization |
| GeoServer | Geospatial data publishing through WMS |
| Leaflet.js | Interactive web mapping |
| HTML, CSS, JavaScript | Frontend development |
| OpenStreetMap | Basemap tiles |

## System Architecture

The application follows a layered architecture consisting of geospatial data management, backend processing, analytical modules, and an interactive frontend.

```text
             GEOSPATIAL DATA
                    |
          QGIS / Shapefiles
                    |
                    v
                GeoServer
                    |
             WMS SERVICES
                    |
                    v
       HTML / CSS / JavaScript
                    |
             Leaflet.js Map
                    |
        -----------------------
        |                     |
    GIS Layers          ML Clusters
        |                     |
        |                     |
        -----------------------
                    |
             Flask REST API
                    |
             Python Backend
                    |
        -----------------------
        |                     |
    NetworkX              Pandas
        |                     |
    Dijkstra             GeoPandas
    Algorithm                |
        |                Spatial Data
        |                Processing
        -----------------------
                    |
             Route Results
```

## Geospatial Data Processing

Campus spatial datasets are collected from shapefiles and processed using GeoPandas.

The preprocessing workflow includes:

1. Reading and inspecting campus shapefiles.
2. Excluding the road network and campus boundary from the amenity analysis dataset.
3. Replacing the older eateries dataset with the updated eateries dataset.
4. Converting spatial data into the projected coordinate reference system EPSG:32646.
5. Generating representative points for polygon geometries.
6. Transforming coordinates into EPSG:4326.
7. Extracting spatial attributes and exporting the processed data into CSV format.

**Updated dataset statistics:**

| Parameter | Value |
|---|---:|
| Total amenity records | 217 |
| Updated eateries | 25 |
| Unique categories | 75 |
| Spatial geometry types | Point and Polygon |

## Machine Learning – K-Means Spatial Clustering

The project implements K-Means clustering using Scikit-learn to analyze the geographical distribution of campus amenities.

**Implementation workflow:**

1. Extract projected spatial coordinates (X and Y).
2. Apply K-Means clustering for different values of K.
3. Evaluate clustering quality using the Silhouette Score.
4. Select the clustering configuration based on the evaluation.
5. Export cluster assignments for visualization on the Leaflet map.

The clustering identifies geographical proximity between amenities rather than classifying them by amenity type.

## Road-Network Navigation – Dijkstra's Algorithm

The application uses NetworkX to construct a graph from the campus road network.

- Road intersections and connected road segments are represented as graph nodes and edges.
- Edge weights represent road-segment distances.
- Dijkstra's shortest-path algorithm determines the minimum-distance route between selected locations.
- The resulting route is displayed on the interactive map.

**Road network statistics:**

| Parameter | Value |
|---|---:|
| Road features | 49 |
| Graph nodes | 1,044 |
| Graph edges | 1,076 |
| Connected components | 1 |

Walking time is estimated using an assumed walking speed of 1.2 m/s.

## Project Structure

```text
IITG-Campus-WebGIS/
│
├── IITG_UTM46N/
│   ├── Roads.shp
│   ├── Residency.shp
│   ├── Eateries.shp
│   └── Other GIS shapefiles
│
├── Updated_Eateries/
│   └── Eateries_updated.shp
│
├── iitg_webgis/
│   ├── app.py
│   ├── build_campus_dataset.py
│   ├── campus_analytics.py
│   ├── campus_clustering.py
│   ├── export_clusters.py
│   ├── campus_amenities.csv
│   └── Other analytical scripts
│
├── website/
│   ├── index.html
│   ├── script.js
│   ├── style.css
│   └── campus_clusters.json
│
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/saitarunh/IITG-Campus-WebGIS.git
cd IITG-Campus-WebGIS
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure GeoServer

- Install and start GeoServer.
- Create a workspace named `iitg`.
- Add the campus shapefiles as GeoServer data stores.
- Publish the required campus layers.
- Configure the WMS endpoint.

The configured local WMS endpoint is:

```text
http://localhost:8080/geoserver/iitg/wms
```

### 5. Start the Flask Backend

Navigate to the backend directory:

```bash
cd iitg_webgis
```

Run:

```bash
python app.py
```

The Flask backend runs at:

```text
http://127.0.0.1:5000
```

### 6. Launch the Frontend

Open the `website` folder in VS Code and launch `index.html` using the Live Server extension.

Ensure that GeoServer and Flask are running before using the application.

## Future Scope

- Implement amenity search and category-based filtering.
- Add interactive information popups for campus facilities.
- Improve route planning with accessibility-aware navigation.
- Integrate real-time campus information.
- Deploy the application on a cloud-based hosting platform.
- Develop advanced geospatial machine learning models.

## Learning Outcomes

This project provided practical experience in:

- End-to-end WebGIS application development.
- Geospatial data processing and coordinate transformations.
- GIS server configuration and WMS integration.
- Machine learning-based spatial analysis.
- Graph theory and shortest-path algorithms.
- Python backend and JavaScript frontend integration.

## Author

**Hanumakonda Sai Tarun**

M.Tech – Rural Technology  
Indian Institute of Technology Guwahati

**Project:** IITG Campus WebGIS – Interactive Campus Amenities & Navigation System

---

*Developed as an academic mini-project at IIT Guwahati.*