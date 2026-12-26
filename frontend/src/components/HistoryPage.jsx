import { useEffect, useState } from "react";

import {
  History,
  CarFront,
  Route,
  Timer,
  RefreshCw,
  LoaderCircle,
  Database
} from "lucide-react";

import { getHistory } from "../services/api";


// ==========================================
// FORMAT COLUMN NAMES
// ==========================================

function formatColumnName(name) {

  const labels = {
    id: "Record ID",
    created_at: "Date and Time",
    location_name: "Location",
    intersection_name: "Intersection",
    source_name: "Source",
    destination_name: "Destination",
    current_speed: "Current Speed",
    free_flow_speed: "Free-flow Speed",
    congestion: "Congestion",
    traffic_category: "Traffic Status",
    distance_km: "Distance",
    travel_time_seconds: "Travel Time",
    traffic_delay_seconds: "Traffic Delay",
    north_south_demand: "North–South Demand",
    east_west_demand: "East–West Demand",
    north_south_green: "North–South Green",
    east_west_green: "East–West Green",
    cycle_time: "Cycle Duration",
    controller: "Controller"
  };

  return labels[name] ||
    name
      .replace(/_/g, " ")
      .replace(/\b\w/g, (letter) =>
        letter.toUpperCase()
      );
}


// ==========================================
// FORMAT DATABASE VALUES
// ==========================================

function formatValue(key, value) {

  if (
    value === null ||
    value === undefined ||
    value === ""
  ) {
    return "Unavailable";
  }

  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }

  if (typeof value === "object") {
    return JSON.stringify(value);
  }

  if (
    key === "created_at" ||
    key === "timestamp"
  ) {

    return String(value)
      .replace("T", " ");
  }

  if (
    key === "current_speed" ||
    key === "free_flow_speed"
  ) {
    return `${value} km/h`;
  }

  if (
    key === "congestion" ||
    key === "predicted_congestion"
  ) {
    return `${value}%`;
  }

  if (key === "distance_km") {
    return `${value} km`;
  }

  if (
    key.endsWith("_seconds") ||
    key === "north_south_green" ||
    key === "east_west_green" ||
    key === "cycle_time"
  ) {
    return `${value} sec`;
  }

  return String(value);
}


// ==========================================
// TRAFFIC STATUS COLOR
// ==========================================

function getStatusColor(value) {

  switch (String(value).toLowerCase()) {

    case "low":
      return "#16a34a";

    case "medium":
      return "#d97706";

    case "high":
    case "closed":
      return "#dc2626";

    default:
      return "#172033";
  }
}


// ==========================================
// HISTORY SUMMARY CARD
// ==========================================

function SummaryCard({
  label,
  value,
  icon: Icon,
  color
}) {

  return (
    <div className="metric-card">

      <Icon size={25} color={color} />

      <p className="muted">
        {label}
      </p>

      <h2 style={{ color }}>
        {value}
      </h2>

    </div>
  );
}


// ==========================================
// REUSABLE HISTORY TABLE
// ==========================================

function HistoryTable({ records, title }) {

  if (!records.length) {

    return (
      <div className="panel">

        <h2>{title}</h2>

        <div
          className="empty-message"
          style={{
            textAlign: "center",
            padding: "40px 20px",
            marginTop: "20px"
          }}
        >

          <History size={35} />

          <h3 style={{ marginTop: "12px" }}>
            No saved records
          </h3>

          <p style={{ marginTop: "10px" }}>
            Perform a traffic search, route search
            or signal optimization to create records.
          </p>

        </div>

      </div>
    );
  }


  // Read actual column names from the API.
  // This avoids assuming every history table
  // has the same database structure.

  const columns = [
    ...new Set(
      records.flatMap((record) =>
        Object.keys(record)
      )
    )
  ].filter((key) =>
    ![
      "id",
      "raw_response",
      "response_json",
      "report_json",
      "coordinates",
      "geometry"
    ].includes(key)
  );


  const cellStyle = {

    padding: "15px 12px",

    textAlign: "left",

    borderBottom: "1px solid #e2e8f0",

    whiteSpace: "nowrap",

    fontSize: "14px"

  };


  return (
    <div className="panel">

      <h2>{title}</h2>

      <p
        className="muted"
        style={{ margin: "12px 0 20px" }}
      >
        Showing {records.length} saved records
      </p>


      <div style={{ overflowX: "auto" }}>

        <table
          style={{
            width: "100%",
            borderCollapse: "collapse"
          }}
        >

          <thead
            style={{ background: "#f4f7fb" }}
          >

            <tr>

              {columns.map((column) => (

                <th
                  key={column}
                  style={cellStyle}
                >

                  {formatColumnName(column)}

                </th>

              ))}

            </tr>

          </thead>


          <tbody>

            {records.map((record, index) => (

              <tr key={record.id ?? index}>

                {columns.map((column) => (

                  <td
                    key={column}
                    style={{
                      ...cellStyle,
                      color:
                        column.includes("category")
                          ? getStatusColor(
                              record[column]
                            )
                          : "#172033"
                    }}
                  >

                    {formatValue(
                      column,
                      record[column]
                    )}

                  </td>

                ))}

              </tr>

            ))}

          </tbody>

        </table>

      </div>

    </div>
  );
}


// ==========================================
// MAIN HISTORY PAGE
// ==========================================

function HistoryPage() {

  const [history, setHistory] = useState({

    traffic_history: [],

    route_history: [],

    signal_history: []

  });


  const [activeTab, setActiveTab] =
    useState("traffic");


  const [loading, setLoading] =
    useState(true);


  const [error, setError] =
    useState("");


  const [lastUpdated, setLastUpdated] =
    useState(null);


  const [refreshKey, setRefreshKey] =
    useState(0);


  // Retrieve saved records when the page opens
  // or when the Refresh History button is clicked.

  useEffect(() => {

    let active = true;

    async function loadHistory() {

      setLoading(true);

      setError("");

      try {

        const data = await getHistory();

        if (!active) {
          return;
        }

        setHistory({

          traffic_history:
            data.traffic_history || [],

          route_history:
            data.route_history || [],

          signal_history:
            data.signal_history || []

        });

        setLastUpdated(new Date());

      } catch (err) {

        if (active) {

          const detail =
            err.response?.data?.detail;

          setError(
            typeof detail === "string"
              ? detail
              : "Unable to retrieve saved history. Check the backend connection."
          );

        }

      } finally {

        if (active) {
          setLoading(false);
        }

      }

    }

    loadHistory();

    return () => {
      active = false;
    };

  }, [refreshKey]);


  const tabs = [

    {
      id: "traffic",
      label: "Traffic History",
      icon: CarFront
    },

    {
      id: "routes",
      label: "Route History",
      icon: Route
    },

    {
      id: "signals",
      label: "Signal History",
      icon: Timer
    }

  ];


  return (
    <div>

      {/* Page heading */}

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

            <h1>Search History</h1>

            <p
              className="muted"
              style={{ marginTop: "10px" }}
            >

              View previously saved traffic searches,
              route recommendations and signal
              optimization records.

            </p>

          </div>


          <button
            className="primary-button"
            disabled={loading}
            onClick={() =>
              setRefreshKey(
                (previous) => previous + 1
              )
            }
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
              ? "Loading History..."
              : "Refresh History"}

          </button>

        </div>


        {lastUpdated && (

          <p
            className="source-note"
            style={{ marginTop: "20px" }}
          >

            Last refreshed:{" "}

            {lastUpdated.toLocaleString(
              "en-IN",
              { timeZone: "Asia/Kolkata" }
            )} IST

          </p>

        )}

      </div>


      {/* Error message */}

      {error && (

        <div className="error-message">

          {error}

        </div>

      )}


      {/* Loading message */}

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

            Retrieving saved database records...

          </div>

        </div>

      )}


      {!loading && !error && (

        <>

          {/* Summary cards */}

          <div
            style={{
              display: "grid",
              gridTemplateColumns:
                "repeat(auto-fit, minmax(200px, 1fr))",
              gap: "20px",
              marginBottom: "22px"
            }}
          >

            <SummaryCard
              label="Recent traffic searches"
              value={history.traffic_history.length}
              icon={CarFront}
              color="#2563eb"
            />

            <SummaryCard
              label="Recent route searches"
              value={history.route_history.length}
              icon={Route}
              color="#16a34a"
            />

            <SummaryCard
              label="Recent signal optimizations"
              value={history.signal_history.length}
              icon={Timer}
              color="#9333ea"
            />

          </div>


          {/* History tabs */}

          <div
            className="panel"
            style={{
              display: "flex",
              flexWrap: "wrap",
              gap: "12px"
            }}
          >

            {tabs.map((tab) => {

              const Icon = tab.icon;

              const selected =
                activeTab === tab.id;

              return (

                <button
                  key={tab.id}
                  className="primary-button"
                  onClick={() =>
                    setActiveTab(tab.id)
                  }
                  style={{
                    background: selected
                      ? "#2563eb"
                      : "#f1f5f9",
                    color: selected
                      ? "#ffffff"
                      : "#475569"
                  }}
                >

                  <Icon size={18} />

                  {tab.label}

                </button>

              );

            })}

          </div>


          {/* Traffic history */}

          {activeTab === "traffic" && (

            <HistoryTable
              title="Traffic Monitoring History"
              records={history.traffic_history}
            />

          )}


          {/* Route history */}

          {activeTab === "routes" && (

            <HistoryTable
              title="Route Recommendation History"
              records={history.route_history}
            />

          )}


          {/* Signal history */}

          {activeTab === "signals" && (

            <HistoryTable
              title="Signal Optimization History"
              records={history.signal_history}
            />

          )}


          {/* Database information */}

          <div className="panel">

            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: "12px"
              }}
            >

              <Database
                size={27}
                color="#2563eb"
              />

              <h3>SQLite Database</h3>

            </div>

            <p
              className="muted"
              style={{
                marginTop: "12px",
                lineHeight: 1.8
              }}
            >

              Successfully saved traffic operations
              are stored in the local SQLite database
              and remain available after restarting
              the application.

            </p>

            <p
              className="source-note"
              style={{ marginTop: "12px" }}
            >

              History records are previously saved
              results, not current live traffic.
              Counts represent retrieved recent
              records, not lifetime database totals.

            </p>

          </div>

        </>

      )}

    </div>
  );
}

export default HistoryPage;