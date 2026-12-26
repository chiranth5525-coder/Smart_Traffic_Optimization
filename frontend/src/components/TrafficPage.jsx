
import { useRef, useState } from "react";

import {
  Activity,
  Gauge,
  CarFront,
  Clock,
  CloudSun,
  Thermometer,
  Droplets,
  Wind,
  AlertTriangle,
  BrainCircuit,
  LoaderCircle,
  MapPin,
  RefreshCw,
} from "lucide-react";

import {
  MapContainer,
  TileLayer,
  CircleMarker,
  Popup,
} from "react-leaflet";

import "leaflet/dist/leaflet.css";

import StreetSearch, {
  getLocationName,
} from "./StreetSearch";

import { getTrafficReport } from "../services/api";

function formatValue(value, unit = "") {
  if (
    value === null ||
    value === undefined ||
    value === ""
  ) {
    return "Unavailable";
  }

  return `${value}${unit}`;
}

function trafficColor(category) {
  switch (category?.toLowerCase()) {
    case "low":
      return "#16a34a";

    case "medium":
      return "#ea580c";

    case "high":
    case "closed":
      return "#dc2626";

    default:
      return "#64748b";
  }
}

function MetricCard({ icon: Icon, label, value }) {
  return (
    <div className="metric-card">
      <Icon size={23} />

      <span>{label}</span>

      <strong>{value}</strong>
    </div>
  );
}

function TrafficStatus({ category }) {
  return (
    <span
      className="traffic-status-label"
      style={{
        color: trafficColor(category),
      }}
    >
      ● {category || "Unavailable"}
    </span>
  );
}

function CongestionBar({ value, category }) {
  if (
    value === null ||
    value === undefined ||
    !Number.isFinite(Number(value))
  ) {
    return null;
  }

  const percentage = Math.max(
    0,
    Math.min(100, Number(value))
  );

  return (
    <div className="congestion-section">
      <div className="congestion-heading">
        <span>Congestion level</span>
        <strong>{percentage}%</strong>
      </div>

      <div className="congestion-track">
        <div
          className="congestion-fill"
          style={{
            width: `${percentage}%`,
            background: trafficColor(category),
          }}
        />
      </div>

      <div className="congestion-scale">
        <span>0% — Free flow</span>
        <span>100% — Severe</span>
      </div>
    </div>
  );
}

function LiveTrafficPanel({ traffic }) {
  return (
    <section className="panel">
      <div className="monitor-heading">
        <h2>Current traffic conditions</h2>

        <TrafficStatus
          category={traffic?.traffic_category}
        />
      </div>

      {traffic?.error || !traffic ? (
        <div className="error-message">
          {traffic?.error ||
            "Live traffic data is unavailable."}
        </div>
      ) : (
        <>
          {traffic.road_closed && (
            <div className="error-message">
              Road closure reported by the
              traffic provider.
            </div>
          )}

          <div className="metric-grid">
            <MetricCard
              icon={Gauge}
              label="Current speed"
              value={formatValue(
                traffic.current_speed,
                " km/h"
              )}
            />

            <MetricCard
              icon={CarFront}
              label="Free-flow speed"
              value={formatValue(
                traffic.free_flow_speed,
                " km/h"
              )}
            />

            <MetricCard
              icon={Activity}
              label="Congestion"
              value={formatValue(
                traffic.congestion,
                "%"
              )}
            />

            <MetricCard
              icon={Clock}
              label="Segment delay"
              value={formatValue(
                traffic.delay_seconds,
                " sec"
              )}
            />
          </div>

          <CongestionBar
            value={traffic.congestion}
            category={traffic.traffic_category}
          />

          <p className="source-note">
            Source: TomTom Traffic API.
            Traffic measurements represent the
            matched road segment, not necessarily
            the entire street.
          </p>
        </>
      )}
    </section>
  );
}

function WeatherPanel({ weather }) {
  return (
    <section className="panel">
      <div className="monitor-heading">
        <h2>Automatic weather</h2>
        <CloudSun size={25} color="#2563eb" />
      </div>

      {weather?.error || !weather ? (
        <div className="error-message">
          {weather?.error ||
            "Weather data is unavailable."}
        </div>
      ) : (
        <>
          <div className="weather-banner">
            <CloudSun size={42} />

            <div>
              <strong>
                {formatValue(
                  weather.temperature,
                  " °C"
                )}
              </strong>

              <p>
                {weather.weather_condition ||
                  "Unknown weather"}
              </p>
            </div>
          </div>

          <div className="metric-grid">
            <MetricCard
              icon={Thermometer}
              label="Feels like"
              value={formatValue(
                weather.feels_like,
                " °C"
              )}
            />

            <MetricCard
              icon={Droplets}
              label="Humidity"
              value={formatValue(
                weather.humidity,
                "%"
              )}
            />

            <MetricCard
              icon={Wind}
              label="Wind speed"
              value={formatValue(
                weather.wind_speed,
                " km/h"
              )}
            />

            <MetricCard
              icon={Droplets}
              label="Rainfall"
              value={formatValue(
                weather.rainfall,
                " mm"
              )}
            />
          </div>

          <p className="source-note">
            Source: Open-Meteo.
            Weather is retrieved automatically
            using the selected coordinates.
          </p>
        </>
      )}
    </section>
  );
}

function PredictionPanel({ prediction }) {
  return (
    <section className="panel">
      <div className="monitor-heading">
        <h2>ML-based traffic prediction</h2>

        <BrainCircuit
          size={26}
          color="#7c3aed"
        />
      </div>

      {!prediction?.available ? (
        <div className="empty-message">
          <strong>Prediction unavailable</strong>

          <p>
            {prediction?.reason ||
              "No supported historical prediction is available for this location."}
          </p>

          <p>
            Live traffic and weather can still
            be used for this location.
          </p>
        </div>
      ) : (
        <>
          <div className="prediction-banner">
            <span>
              Estimated daily congestion range
            </span>

            <strong>
              {formatValue(
                prediction.minimum_congestion,
                "%"
              )}
              {" – "}
              {formatValue(
                prediction.maximum_congestion,
                "%"
              )}
            </strong>

            <TrafficStatus
              category={prediction.traffic_category}
            />
          </div>

          <div className="metric-grid">
            <MetricCard
              icon={Activity}
              label="Without roadwork"
              value={formatValue(
                prediction.prediction_without_roadwork,
                "%"
              )}
            />

            <MetricCard
              icon={Activity}
              label="With roadwork"
              value={formatValue(
                prediction.prediction_with_roadwork,
                "%"
              )}
            />

            <MetricCard
              icon={Clock}
              label="Historical average"
              value={formatValue(
                prediction.historical_average,
                "%"
              )}
            />

            <MetricCard
              icon={CloudSun}
              label="Weather used"
              value={formatValue(
                prediction.weather_used
              )}
            />
          </div>

          <div className="prediction-details">
            <p>
              <strong>Model:</strong>{" "}
              {prediction.model}
            </p>

            <p>
              <strong>Dataset road:</strong>{" "}
              {prediction.road}
            </p>

            <p>
              <strong>Prediction date:</strong>{" "}
              {prediction.prediction_date}
            </p>

            <p>
              <strong>Nearby roadwork:</strong>{" "}
              {prediction.roadwork_status ||
                "Unknown"}
            </p>
          </div>

          <div className="info-message">
            This is a daily historical model
            estimate, not a live or hourly
            forecast. The range represents
            roadwork scenarios, not a statistical
            confidence interval.
          </div>
        </>
      )}
    </section>
  );
}

function IncidentPanel({ incidents }) {
  return (
    <section className="panel">
      <div className="monitor-heading">
        <h2>Nearby traffic incidents</h2>

        <AlertTriangle
          size={24}
          color="#ea580c"
        />
      </div>

      {incidents?.error || !incidents ? (
        <div className="error-message">
          {incidents?.error ||
            "Incident information is unavailable."}
        </div>
      ) : (
        <>
          <div className="metric-grid">
            <MetricCard
              icon={AlertTriangle}
              label="Total incidents"
              value={formatValue(
                incidents.total_incidents
              )}
            />

            <MetricCard
              icon={CarFront}
              label="Accidents"
              value={formatValue(
                incidents.accident_count
              )}
            />

            <MetricCard
              icon={AlertTriangle}
              label="Roadwork"
              value={formatValue(
                incidents.roadwork_count
              )}
            />

            <MetricCard
              icon={Activity}
              label="Road closures"
              value={formatValue(
                incidents.road_closure_count
              )}
            />
          </div>

          {incidents.incidents?.length > 0 ? (
            <div className="incident-list">
              {incidents.incidents.map(
                (incident, index) => (
                  <div
                    className="incident-item"
                    key={incident.id || index}
                  >
                    <AlertTriangle
                      size={20}
                      color="#ea580c"
                    />

                    <div>
                      <strong>
                        {incident.incident_type}
                      </strong>

                      <p>
                        {incident.description}
                      </p>

                      {(incident.from ||
                        incident.to) && (
                        <p>
                          {incident.from || ""}
                          {" → "}
                          {incident.to || ""}
                        </p>
                      )}
                    </div>
                  </div>
                )
              )}
            </div>
          ) : (
            <div className="empty-message">
              No nearby incidents returned
              by the provider.
            </div>
          )}

          <p className="source-note">
            Source: TomTom Incident API.
            No reported incidents does not
            guarantee that the road is clear.
          </p>
        </>
      )}
    </section>
  );
}

function LocationMap({ location, traffic }) {
  const latitude = location?.latitude;
  const longitude = location?.longitude;

  if (
    !Number.isFinite(latitude) ||
    !Number.isFinite(longitude)
  ) {
    return null;
  }

  const category =
    traffic?.traffic_category || "Unavailable";

  return (
    <section className="panel">
      <h2>Selected traffic location</h2>

      <p className="muted">
        {location.address || location.name}
      </p>

      <div className="route-map-container">
        <MapContainer
          key={`${latitude}-${longitude}`}
          center={[latitude, longitude]}
          zoom={15}
          style={{
            height: "350px",
            width: "100%",
            borderRadius: "12px",
          }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          <CircleMarker
            center={[latitude, longitude]}
            radius={12}
            pathOptions={{
              color: "#ffffff",
              fillColor: trafficColor(category),
              fillOpacity: 1,
              weight: 3,
            }}
          >
            <Popup>
              <strong>{location.name}</strong>
              <br />
              Traffic: {category}
              <br />
              Congestion:{" "}
              {formatValue(
                traffic?.congestion,
                "%"
              )}
            </Popup>
          </CircleMarker>
        </MapContainer>
      </div>
    </section>
  );
}

function TrafficPage() {
  const [selected, setSelected] =
    useState(null);

  const [report, setReport] =
    useState(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const requestId = useRef(0);

  function handleSelection(location) {
    requestId.current += 1;

    setSelected(location);
    setReport(null);
    setError("");
    setLoading(false);
  }

  async function fetchTraffic() {
    if (!selected) return;

    const id = ++requestId.current;

    setLoading(true);
    setError("");
    setReport(null);

    try {
      const data = await getTrafficReport(
        selected
      );

      if (id !== requestId.current) return;

      setReport(data);
    } catch (err) {
      if (id !== requestId.current) return;

      const detail =
        err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Unable to retrieve traffic information."
      );
    } finally {
      if (id === requestId.current) {
        setLoading(false);
      }
    }
  }

  return (
    <>
      <section className="panel">
        <h2>Live traffic monitor</h2>

        <p className="muted">
          Select any available Bengaluru street
          or junction to retrieve traffic,
          weather and supported ML predictions.
        </p>

        <StreetSearch
          label="Street or intersection"
          placeholder="Example: Silk Board"
          onSelect={handleSelection}
        />

        <button
          className="primary-button"
          disabled={!selected || loading}
          onClick={fetchTraffic}
        >
          {loading ? (
            <LoaderCircle
              size={19}
              className="spin"
            />
          ) : report ? (
            <RefreshCw size={19} />
          ) : (
            <Activity size={19} />
          )}

          {loading
            ? "Fetching traffic information..."
            : report
              ? "Refresh Traffic"
              : "Check Live Traffic"}
        </button>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}
      </section>

      {report && (
        <>
          <section className="panel">
            <div className="monitor-heading">
              <h2>
                {report.location?.name ||
                  getLocationName(selected)}
              </h2>

              <MapPin
                size={24}
                color="#2563eb"
              />
            </div>

            <p className="muted">
              {report.location?.address}
            </p>

            <p className="source-note">
              Retrieved:{" "}
              {report.timestamp
                ? new Date(
                    report.timestamp
                  ).toLocaleString("en-IN", {
                    timeZone: "Asia/Kolkata",
                  })
                : "Unavailable"}
              {" — IST"}
            </p>
          </section>

          <LiveTrafficPanel
            traffic={report.live_traffic}
          />

          <LocationMap
            location={report.location}
            traffic={report.live_traffic}
          />

          <WeatherPanel
            weather={report.weather}
          />

          <PredictionPanel
            prediction={report.ml_prediction}
          />

          <IncidentPanel
            incidents={report.incidents}
          />
        </>
      )}
    </>
  );
}

export default TrafficPage;
