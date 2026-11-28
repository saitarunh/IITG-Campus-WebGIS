
const map = L.map("map").setView([26.19, 91.69], 15);

// Background map
const osm = L.tileLayer(
  "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
  {
    attribution: "&copy; OpenStreetMap contributors",
    maxZoom: 19
  }
).addTo(map);

// GeoServer Roads layer
const roads = L.tileLayer.wms(
  "http://localhost:8080/geoserver/iitg/wms",
  {
    layers: "iitg:Roads",
    format: "image/png",
    transparent: true,
    version: "1.1.1"
  }
).addTo(map);
// GeoServer Accident Site layer
const accidentSite = L.tileLayer.wms(
  "http://localhost:8080/geoserver/iitg/wms",
  {
    layers: "iitg:AccidentSite",
    format: "image/png",
    transparent: true,
    version: "1.1.1"
  }
);
// GeoServer Residency layer
const residency = L.tileLayer.wms(
  "http://localhost:8080/geoserver/iitg/wms",
  {
    layers: "iitg:Residency",
    format: "image/png",
    transparent: true,
    version: "1.1.1"
  }
);
// GeoServer Hospital layer
const hospital = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:Hospital",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// GeoServer BramhaputraHostel layer
const brahmaputraHostel = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:BrahmaputraHostel",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// GeoServer GourangHostel layer
const gourangHostel = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:GourangHostel",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// GeoServer DhansiriHostel layer
const dhansiriHostel = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:DhansiriHostel",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// GeoServer Utility layer
const utility = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:Utility",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// GeoServer SARTBuilding layer
const sartBuilding = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:SARTBuilding",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// GeoServer Class1005 layer
const class1005 = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:Class1005",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)

// GeoServer Eateries layer
const eateries = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:Eateries",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// GeoServer Lake layer
const lake = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:Lake",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
//GeoServer BuildArea layer
const buildArea = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:BuildArea",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
//GeoServer ActivityArea layer
const activityArea = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:ActivityArea",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
//GeoServer IITGBoundary layer
const iitgBoundary = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:IITGBoundary",
        styles: "boundary_outline",
        format: "image/png",
        transparent: true,
        version: "1.1.1"
    }
)
// Layer selection control
L.control.layers(
  { "OpenStreetMap": osm },
  {
    "Campus Roads": roads,
    "Residency": residency,
    "Accident Site": accidentSite,
    "Hospital": hospital,
    "BrahmaputraHostel": brahmaputraHostel,
    "GourangHostel": gourangHostel,
    "DhansiriHostel": dhansiriHostel,
    "Utility": utility,
    "SARTBuilding" : sartBuilding,
    "CLass1005": class1005,
    "Eateries": eateries,
    "Lake": lake,
    "BuildArea": buildArea,
    "ActivityArea": activityArea,
    "IITGBoundary": iitgBoundary
  }
).addTo(map);


/* ===== Campus Route Planner ===== */

const ROUTE_API = "http://127.0.0.1:5000/api";

const originSelect = document.getElementById("route-origin");
const destinationSelect = document.getElementById("route-destination");
const routeButton = document.getElementById("find-route");
const routeStatus = document.getElementById("route-status");
const routeResult = document.getElementById("route-result");

console.log("Origin:", originSelect);
console.log("Destination:", destinationSelect);
console.log("Button:", routeButton);
console.log("Status:", routeStatus);
console.log("Result:", routeResult);

let campusRouteLayer = null;
let campusPlaces = [];

async function loadCampusPlaces() {
  try {
    routeStatus.textContent = "Loading campus places...";

    const response = await fetch(`${ROUTE_API}/places`);

    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }

    campusPlaces = await response.json();

    originSelect.replaceChildren();
    destinationSelect.replaceChildren();

    originSelect.add(new Option("Choose starting point", ""));
    destinationSelect.add(new Option("Choose destination", ""));

    campusPlaces.forEach((place) => {
      originSelect.add(new Option(place.name, place.id));
      destinationSelect.add(new Option(place.name, place.id));
    });

    routeStatus.textContent =
      `Loaded ${campusPlaces.length} campus features. Choose two places.`;
  } catch (error) {
    console.error("Could not load campus places:", error);
    routeStatus.textContent =
      "Could not load places. Check that the Python backend is running.";
  }
}

async function findCampusRoute() {
  const origin = originSelect.value;
  const destination = destinationSelect.value;

  if (!origin || !destination) {
    routeStatus.textContent = "Please select both places.";
    routeResult.textContent = "";
    return;
  }

  if (origin === destination) {
    routeStatus.textContent = "Choose two different places.";
    routeResult.textContent = "";
    return;
  }

  routeButton.disabled = true;
  routeStatus.textContent = "Calculating shortest route...";
  routeResult.textContent = "";

  try {
    const params = new URLSearchParams({ origin, destination });
    const response = await fetch(`${ROUTE_API}/route?${params}`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Route calculation failed.");
    }

    if (campusRouteLayer) {
      map.removeLayer(campusRouteLayer);
    }

    const latLngs = data.route.coordinates.map(
      ([longitude, latitude]) => [latitude, longitude]
    );

    campusRouteLayer = L.polyline(latLngs, {
      color: "#e63946",
      weight: 6,
      opacity: 0.9
    }).addTo(map);

    map.fitBounds(campusRouteLayer.getBounds(), {
      padding: [40, 40]
    });

    routeStatus.textContent = "Route found!";
    routeResult.innerHTML = `
      <p><strong>Distance:</strong> ${data.distance_m} m
      (${data.distance_km} km)</p>
      <p><strong>Estimated walking time:</strong>
      ${data.estimated_walking_minutes} minutes</p>
      <p><small>${data.time_method}</small></p>
    `;
  } catch (error) {
    console.error("Route calculation error:", error);
    routeStatus.textContent = error.message;
  } finally {
    routeButton.disabled = false;
  }
}

if (routeButton) {
  routeButton.addEventListener("click", findCampusRoute);
} else {
  console.error(
    "Route planner button not found. Check for id='find-route' in index.html."
  );
}

loadCampusPlaces();


// ==========================================
// ML SPATIAL CLUSTERS - K-MEANS OVERLAY
// ==========================================

// Five colors for the five K-Means clusters
const clusterColors = [
    "#e6194b", // Cluster 1
    "#3cb44b", // Cluster 2
    "#4363d8", // Cluster 3
    "#f58231", // Cluster 4
    "#911eb4"  // Cluster 5
];

// Create a separate Leaflet layer for the clusters
const clusterLayer = L.layerGroup();

// Load clustered campus amenities from JSON
fetch("./campus_clusters.json")
    .then(response => {
        if (!response.ok) {
            throw new Error("Unable to load campus_clusters.json");
        }

        return response.json();
    })
    .then(places => {

        places.forEach(place => {

            const latitude = Number(place.latitude);
            const longitude = Number(place.longitude);
            const clusterId = Number(place.cluster);

            // Skip invalid coordinates
            if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
                return;
            }

            // Select color based on cluster ID
            const color = clusterColors[clusterId] || "#808080";

            // Create a circle marker
            const marker = L.circleMarker(
                [latitude, longitude],
                {
                    radius: 6,
                    color: "#ffffff",
                    weight: 1,
                    fillColor: color,
                    fillOpacity: 0.85
                }
            );

            // Add popup information
            marker.bindPopup(`
                <b>${place.name || "Campus Amenity"}</b><br>
                Layer: ${place.layer || "Unknown"}<br>
                ML Cluster: ${clusterId + 1}
            `);

            // Add marker to the cluster layer
            clusterLayer.addLayer(marker);
        });

        console.log(
            "ML Spatial Clusters loaded:",
            clusterLayer.getLayers().length
        );
    })
    .catch(error => {
        console.error("Error loading ML clusters:", error);
    });

// Add a separate layer control for ML clusters
L.control.layers(
    null,
    {
        "ML Spatial Clusters": clusterLayer
    },
    {
        collapsed: true
    }
).addTo(map);


// ======================================
// UPDATED EATERIES - GEOSERVER WMS LAYER
// ======================================

const updatedEateriesLayer = L.tileLayer.wms(
    "http://localhost:8080/geoserver/iitg/wms",
    {
        layers: "iitg:Eateries_updated",
        format: "image/png",
        transparent: true,
        version: "1.1.0"
    }
);

// Add updated eateries to the map
updatedEateriesLayer.addTo(map);

// Create a separate layer control
L.control.layers(
    null,
    {
        "Updated Eateries": updatedEateriesLayer
    },
    {
        collapsed: true
    }
).addTo(map);
