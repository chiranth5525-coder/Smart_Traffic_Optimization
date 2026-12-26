import { useState } from "react";

import {
  MapPin,
  RefreshCw,
  AlertTriangle,
  Activity,
  LoaderCircle,
  History,
  Ban
} from "lucide-react";

import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Popup
} from "react-leaflet";

import "leaflet/dist/leaflet.css";

import { getHotspots } from "../services/api";


// Traffic category colors
function getTrafficColor(category) {
  switch (category) {
    case "Low":
      return "#16a34a";

    case "Medium":
      return "#f59e0b";

    case "High":
      return "#dc2626";

    case "Closed":
      return "#991b1b";

    default:
      return "#64748b";
  }
}


// Format numerical values
function formatValue(value, unit = "") {
  if (value === null || value === undefined) {
    return "Unavailable";
  }

  return `${value}${unit}`;
}


// Summary card
function SummaryCard({ label, value, icon: Icon, color }) {
  return (
    <div className="metric-card">
      <Icon size={23} color={color} />

      <p className="muted">{label}</p>

      <h2 style={{ color }}>
        {value ?? "—"}
      </h2>
    </div>
  );
}


// Map legend
function MapLegend() {
  const categories = [
    "Low",
    "Medium",
    "High",
    "Closed",
    "Unavailable"
  ];

  return (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        gap: "18px",
        marginTop: "16px"
      }}
    >
      {categories.map((category) => (
        <div
          key={category}
          style={{
            display: "flex",
            alignItems: "center",
            gap: "7px"
          }}
        >
          <span
            style={{
              width: "12px",
              height: "12px",
              borderRadius: "50%",
              background: getTrafficColor(category)
            }}
          />

          <span>{category}</span>
        </div>
      ))}
    </div>
  );
}


// Interactive hotspot map
function HotspotMap({ markers = [] }) {

  const validMarkers = markers.filter(
    (marker) =>
      Number.isFinite(marker.latitude) &&
      Number.isFinite(marker.longitude)
  );

  return (
    <div className="panel">

      <h2>Interactive congestion map</h2>

      <p
        className="muted"
        style={{ margin: "10px 0 20px" }}
      >
        Select a marker to view live and historical
        traffic information.
      </p>

      <div className="route-map-container">

        <MapContainer
          center={[12.9716, 77.5946]}
          zoom={11}
          scrollWheelZoom={true}
          style={{
            height: "480px",
            width: "100%",
            borderRadius: "12px"
          }}
        >

          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          {validMarkers.map((marker, index) => {

            const category = marker.road_closed
              ? "Closed"
              : marker.traffic_category;

            return (
              <CircleMarker
                key={`${marker.name}-${index}`}
                center={[
                  marker.latitude,
                  marker.longitude
                ]}
                radius={10}
                pathOptions={{
                  color: "#ffffff",
                  weight: 2,
                  fillColor: getTrafficColor(category),
                  fillOpacity: 0.9
                }}
              >

                <Popup>

                  <strong>{marker.name}</strong>

                  <p>{marker.area}</p>

                  <hr />

                  <p>
                    Live traffic:{" "}
                    <strong>
                      {category || "Unavailable"}
                    </strong>
                  </p>

                  <p>
                    Live congestion:{" "}
                    {formatValue(marker.congestion, "%")}
                  </p>

                  <p>
                    Current speed:{" "}
                    {formatValue(
                      marker.current_speed,
                      " km/h"
                    )}
                  </p>

                  <p>
                    Historical congestion:{" "}
                    {formatValue(
                      marker.historical_congestion,
                      "%"
                    )}
                  </p>

                  <p>
                    Location:{" "}
                    {marker.location_verified
                      ? "Verified"
                      : "Provisional"}
                  </p>

                </Popup>

              </CircleMarker>
            );
          })}

        </MapContainer>

      </div>

      <MapLegend />

      <p className="source-note">
        Markers represent available candidate road
        locations, not complete Bengaluru road coverage.
        Provisional coordinates have not been independently
        verified.
      </p>

    </div>
  );
}


// Road-wise traffic table
function RoadTable({ roads = [] }) {

  const [filter, setFilter] = useState("All");

  const filteredRoads = roads.filter((road) => {

    if (filter === "All") {
      return true;
    }

    if (filter === "Historical hotspots") {
      return road.historical?.is_hotspot === true;
    }

    if (filter === "Live hotspots") {
      return road.live?.is_hotspot === true;
    }

    if (filter === "Closed roads") {
      return road.live?.road_closed === true;
    }

    if (filter === "Unavailable") {
      return (
        !road.live?.available ||
        road.live?.category === "Unavailable"
      );
    }

    return road.live?.category === filter;
  });


  const cellStyle = {
    padding: "15px 12px",
    textAlign: "left",
    borderBottom: "1px solid #e2e8f0"
  };


  return (
    <div className="panel">

      <h2>Road-wise traffic conditions</h2>

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px",
          margin: "20px 0"
        }}
      >

        <p className="muted">
          Showing {filteredRoads.length} of {roads.length} roads
        </p>

        <select
          value={filter}
          onChange={(event) =>
            setFilter(event.target.value)
          }
          style={{
            padding: "10px 15px",
            border: "1px solid #dbe2ea",
            borderRadius: "8px",
            background: "#ffffff"
          }}
        >

          <option>All</option>
          <option>Low</option>
          <option>Medium</option>
          <option>High</option>
          <option>Live hotspots</option>
          <option>Historical hotspots</option>
          <option>Closed roads</option>
          <option>Unavailable</option>

        </select>

      </div>

      <div style={{ overflowX: "auto" }}>

        <table
          style={{
            width: "100%",
            borderCollapse: "collapse",
            minWidth: "850px",
            fontSize: "14px"
          }}
        >

          <thead style={{ background: "#f4f7fb" }}>

            <tr>
              <th style={cellStyle}>Road / Intersection</th>
              <th style={cellStyle}>Historical congestion</th>
              <th style={cellStyle}>Live congestion</th>
              <th style={cellStyle}>Current speed</th>
              <th style={cellStyle}>Live status</th>
              <th style={cellStyle}>Location</th>
            </tr>

          </thead>

          <tbody>

            {filteredRoads.map((road, index) => {

              const historical = road.historical || {};
              const live = road.live || {};

              const category = live.road_closed
                ? "Closed"
                : live.category || "Unavailable";

              return (
                <tr key={`${road.road}-${index}`}>

                  <td style={cellStyle}>

                    <strong>{road.road}</strong>

                    <p
                      className="muted"
                      style={{ marginTop: "5px" }}
                    >
                      {road.area}
                    </p>

                  </td>

                  <td style={cellStyle}>

                    {formatValue(
                      historical.average_congestion,
                      "%"
                    )}

                    <p
                      style={{
                        color: getTrafficColor(
                          historical.category
                        ),
                        marginTop: "5px"
                      }}
                    >
                      {historical.category}
                    </p>

                  </td>

                  <td style={cellStyle}>
                    {formatValue(live.congestion, "%")}
                  </td>

                  <td style={cellStyle}>
                    {formatValue(
                      live.current_speed,
                      " km/h"
                    )}
                  </td>

                  <td style={cellStyle}>

                    <strong
                      style={{
                        color: getTrafficColor(category)
                      }}
                    >
                      ● {category}
                    </strong>

                    {!live.available && live.reason && (
                      <p
                        className="muted"
                        style={{
                          fontSize: "12px",
                          marginTop: "5px"
                        }}
                      >
                        {live.reason}
                      </p>
                    )}

                  </td>

                  <td style={cellStyle}>

                    {road.latitude == null ||
                    road.longitude == null
                      ? "Unavailable"
                      : road.location_verified
                        ? "Verified"
                        : "Provisional"}

                  </td>

                </tr>
              );
            })}

          </tbody>

        </table>

      </div>

      {filteredRoads.length === 0 && (
        <div
          className="empty-message"
          style={{ marginTop: "15px" }}
        >
          No roads match the selected filter.
        </div>
      )}

    </div>
  );
}


// Main Traffic Hotspots page
function HotspotsPage() {

  const [report, setReport] = useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");


  async function loadHotspots() {

    setLoading(true);

    setError("");

    try {

      const data = await getHotspots();

      setReport(data);

    } catch (err) {

      setError(
        err.response?.data?.detail ||
        "Unable to retrieve traffic hotspots. Please try again."
      );

    } finally {

      setLoading(false);
    }
  }


  const summary = report?.summary || {};


  return (
    <div>

      <div className="panel">

        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: "20px"
          }}
        >

          <div>

            <h1>Traffic Hotspots</h1>

            <p
              className="muted"
              style={{ marginTop: "10px" }}
            >
              Monitor congestion across supported Bengaluru
              roads and intersections.
            </p>

          </div>

          <button
            className="primary-button"
            onClick={loadHotspots}
            disabled={loading}
          >

            {loading ? (
              <LoaderCircle
                size={18}
                className="spin"
              />
            ) : (
              <RefreshCw size={18} />
            )}

            {loading
              ? "Fetching traffic..."
              : report
                ? "Refresh Hotspots"
                : "Load Traffic Hotspots"}

          </button>

        </div>

        {report?.timestamp && (
          <p
            className="source-note"
            style={{ marginTop: "20px" }}
          >
            Last updated:{" "}
            {new Date(report.timestamp).toLocaleString(
              "en-IN",
              { timeZone: "Asia/Kolkata" }
            )} IST
          </p>
        )}

      </div>


      {error && (
        <div className="error-message">
          {typeof error === "string"
            ? error
            : "Unable to retrieve hotspot information."}
        </div>
      )}


      {loading && (
        <div className="panel">

          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px"
            }}
          >

            <LoaderCircle
              className="spin"
              color="#2563eb"
            />

            Fetching live traffic for supported roads.
            Please wait...

          </div>

        </div>
      )}


      {!report && !loading && (
        <div className="panel">

          <div
            style={{
              textAlign: "center",
              padding: "50px 20px"
            }}
          >

            <MapPin
              size={48}
              color="#2563eb"
            />

            <h2 style={{ marginTop: "15px" }}>
              Explore Bengaluru traffic hotspots
            </h2>

            <p
              className="muted"
              style={{ marginTop: "10px" }}
            >
              Click Load Traffic Hotspots to retrieve
              the latest available traffic information.
            </p>

          </div>

        </div>
      )}


      {report && (

        <>

          <div
            className="metric-grid"
            style={{ marginBottom: "22px" }}
          >

            <SummaryCard
              label="Dataset roads"
              value={summary.total_roads}
              icon={MapPin}
              color="#2563eb"
            />

            <SummaryCard
              label="Live hotspots"
              value={summary.live_hotspots}
              icon={Activity}
              color="#dc2626"
            />

            <SummaryCard
              label="Historical hotspots"
              value={summary.historical_hotspots}
              icon={History}
              color="#d97706"
            />

            <SummaryCard
              label="Road closures"
              value={summary.closed_roads}
              icon={Ban}
              color="#991b1b"
            />

            <SummaryCard
              label="Low traffic roads"
              value={summary.low_traffic}
              icon={Activity}
              color="#16a34a"
            />

            <SummaryCard
              label="Medium traffic roads"
              value={summary.medium_traffic}
              icon={Activity}
              color="#d97706"
            />

            <SummaryCard
              label="High traffic roads"
              value={summary.high_traffic}
              icon={AlertTriangle}
              color="#dc2626"
            />

            <SummaryCard
              label="Unavailable roads"
              value={summary.unavailable_roads}
              icon={AlertTriangle}
              color="#64748b"
            />

          </div>


          <HotspotMap
            markers={report.map_markers || []}
          />


          <RoadTable
            roads={report.roads || []}
          />


          <div className="panel">

            <h3>About traffic hotspots</h3>

            <p
              className="muted"
              style={{ marginTop: "12px", lineHeight: 1.8 }}
            >
              Live hotspots are identified using current
              traffic congestion from TomTom. Historical
              hotspots are identified using average
              congestion from our Bengaluru dataset.
              A road may be a historical hotspot without
              experiencing high traffic at the current time.
            </p>

            <p
              className="source-note"
              style={{ marginTop: "12px" }}
            >
              {report.warning ||
                "Live traffic availability depends on API coverage."}
            </p>

          </div>

        </>

      )}

    </div>
  );
}

export default HotspotsPage;