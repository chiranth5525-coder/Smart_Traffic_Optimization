
import { useRef, useState } from "react";

import {
  Navigation,
  Clock,
  Route,
  CarFront,
  LoaderCircle,
  CheckCircle,
} from "lucide-react";

import StreetSearch, {
  getLocationName,
} from "./StreetSearch";

import RouteMap from "./RouteMap";

import { getBestRoutes } from "../services/api";

function getTrafficColor(category) {
  switch (category?.toLowerCase()) {
    case "low":
      return "#16a34a";

    case "medium":
      return "#ea580c";

    case "high":
      return "#dc2626";

    default:
      return "#64748b";
  }
}

export default function RoutePage() {
  const [source, setSource] = useState(null);

  const [destination, setDestination] =
    useState(null);

  const [report, setReport] = useState(null);

  const [selectedRouteId, setSelectedRouteId] =
    useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const requestId = useRef(0);

  function resetResults() {
    requestId.current += 1;

    setReport(null);
    setSelectedRouteId(null);
    setError("");
    setLoading(false);
  }

  function handleSource(location) {
    setSource(location);
    resetResults();
  }

  function handleDestination(location) {
    setDestination(location);
    resetResults();
  }

  async function calculateRoutes() {
    if (!source || !destination) {
      setError(
        "Please select both starting location and destination."
      );
      return;
    }

    if (
      source.position.lat ===
        destination.position.lat &&
      source.position.lon ===
        destination.position.lon
    ) {
      setError(
        "Starting location and destination must be different."
      );
      return;
    }

    const id = ++requestId.current;

    setLoading(true);
    setError("");
    setReport(null);
    setSelectedRouteId(null);

    try {
      const data = await getBestRoutes(
        source,
        destination
      );

      if (id !== requestId.current) return;

      if (!data.routes?.length) {
        throw new Error("No routes found.");
      }

      const recommended =
        data.routes.find(
          (route) => route.recommended
        ) || data.routes[0];

      setReport(data);

      setSelectedRouteId(
        recommended.route_id
      );
    } catch (err) {
      if (id !== requestId.current) return;

      const detail =
        err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : err.message ||
            "Unable to calculate routes."
      );
    } finally {
      if (id === requestId.current) {
        setLoading(false);
      }
    }
  }

  const selectedRoute = report?.routes?.find(
    (route) =>
      route.route_id === selectedRouteId
  );

  return (
    <>
      <section className="panel">
        <h2>Find your best route</h2>

        <p className="muted">
          Compare traffic-aware routes across
          Bengaluru and choose a suitable journey.
        </p>

        <StreetSearch
          label="Starting location"
          placeholder="Example: Hebbal"
          onSelect={handleSource}
        />

        <StreetSearch
          label="Destination"
          placeholder="Example: Silk Board"
          onSelect={handleDestination}
        />

        {source && destination && (
          <div className="info-message">
            {getLocationName(source)}
            {" → "}
            {getLocationName(destination)}
          </div>
        )}

        <button
          className="primary-button"
          style={{ marginTop: "20px" }}
          disabled={
            loading || !source || !destination
          }
          onClick={calculateRoutes}
        >
          {loading ? (
            <LoaderCircle
              size={19}
              className="spin"
            />
          ) : (
            <Navigation size={19} />
          )}

          {loading
            ? "Calculating routes..."
            : "Find Best Route"}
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
            <h2>Available routes</h2>

            <p className="muted">
              {report.routes.length} route(s) found.
              Select a route to view it on the map.
            </p>

            <div className="route-options">
              {report.routes.map((route) => (
                <button
                  type="button"
                  key={route.route_id}
                  className={`route-option ${
                    selectedRouteId ===
                    route.route_id
                      ? "route-selected"
                      : ""
                  }`}
                  onClick={() =>
                    setSelectedRouteId(
                      route.route_id
                    )
                  }
                >
                  <div className="route-card-header">
                    <h3>Route {route.route_id}</h3>

                    {selectedRouteId ===
                      route.route_id && (
                      <CheckCircle
                        size={21}
                        color="#2563eb"
                      />
                    )}
                  </div>

                  <div className="route-tags">
                    {route.recommended && (
                      <span className="route-tag recommended-tag">
                        Recommended
                      </span>
                    )}

                    {route.route_id ===
                      report.least_traffic_route_id && (
                      <span className="route-tag">
                        Least Reported Delay
                      </span>
                    )}

                    {route.route_id ===
                      report.fastest_route_id && (
                      <span className="route-tag">
                        Fastest
                      </span>
                    )}

                    {route.route_id ===
                      report.shortest_route_id && (
                      <span className="route-tag">
                        Shortest
                      </span>
                    )}
                  </div>

                  <div className="route-metric">
                    <Clock size={18} />

                    <span>Travel time</span>

                    <strong>
                      {route.travel_time}
                    </strong>
                  </div>

                  <div className="route-metric">
                    <Route size={18} />

                    <span>Distance</span>

                    <strong>
                      {route.distance_km} km
                    </strong>
                  </div>

                  <div className="route-metric">
                    <CarFront size={18} />

                    <span>Reported delay</span>

                    <strong>
                      {route.traffic_delay}
                    </strong>
                  </div>

                  <div
                    className="traffic-indicator"
                    style={{
                      color: getTrafficColor(
                        route.traffic_category
                      ),
                    }}
                  >
                    ● {route.traffic_category ||
                      "Unavailable"} Traffic
                  </div>
                </button>
              ))}
            </div>

            <div className="info-message">
              Recommended routes are ranked using
              reported traffic delay (50%), travel
              time (35%) and distance (15%).
            </div>
          </section>

          <section className="panel">
            <h2>Interactive route map</h2>

            <p className="muted">
              Selected route: Route{" "}
              {selectedRouteId}
            </p>

            <RouteMap
              routes={report.routes}
              selectedRouteId={selectedRouteId}
              source={source}
              destination={destination}
              onRouteSelect={setSelectedRouteId}
            />
          </section>

          {selectedRoute && (
            <section className="panel">
              <h2>Selected journey summary</h2>

              <div className="journey-summary">
                <div>
                  <Clock size={22} />

                  <span>Estimated travel time</span>

                  <strong>
                    {selectedRoute.travel_time}
                  </strong>
                </div>

                <div>
                  <Route size={22} />

                  <span>Total distance</span>

                  <strong>
                    {selectedRoute.distance_km} km
                  </strong>
                </div>

                <div>
                  <CarFront size={22} />

                  <span>Reported traffic delay</span>

                  <strong>
                    {selectedRoute.traffic_delay}
                  </strong>
                </div>
              </div>

              <p className="muted">
                Source: TomTom Routing API.
                Travel times are estimates and may
                change with traffic conditions.
                Reported delay does not necessarily
                include all congestion-related delay.
              </p>
            </section>
          )}
        </>
      )}
    </>
  );
}
