
import { useEffect } from "react";

import {
  MapContainer,
  TileLayer,
  Polyline,
  CircleMarker,
  Popup,
  useMap,
} from "react-leaflet";

import "leaflet/dist/leaflet.css";

function FitRoute({ coordinates }) {
  const map = useMap();

  useEffect(() => {
    if (coordinates?.length > 0) {
      map.fitBounds(coordinates, {
        padding: [35, 35],
        maxZoom: 16,
      });
    }
  }, [coordinates, map]);

  return null;
}

function RouteMap({
  routes = [],
  selectedRouteId,
  source,
  destination,
  onRouteSelect,
}) {
  const activeRoute =
    routes.find(
      (route) => route.route_id === selectedRouteId
    ) || routes[0];

  const alternativeRoutes = routes.filter(
    (route) =>
      route.route_id !== activeRoute?.route_id
  );

  const sourcePosition = source?.position
    ? [source.position.lat, source.position.lon]
    : null;

  const destinationPosition = destination?.position
    ? [
        destination.position.lat,
        destination.position.lon,
      ]
    : null;

  return (
    <div className="route-map-container">
      <MapContainer
        center={[12.9716, 77.5946]}
        zoom={12}
        scrollWheelZoom={true}
        style={{
          height: "450px",
          width: "100%",
          borderRadius: "12px",
        }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {alternativeRoutes.map((route) => (
          <Polyline
            key={route.route_id}
            positions={route.coordinates}
            pathOptions={{
              color: "#94a3b8",
              weight: 5,
              opacity: 0.8,
            }}
            eventHandlers={{
              click: () =>
                onRouteSelect?.(route.route_id),
            }}
          >
            <Popup>
              <strong>Route {route.route_id}</strong>
              <br />
              Distance: {route.distance_km} km
              <br />
              Travel time: {route.travel_time}
              <br />
              Reported delay: {route.traffic_delay}
            </Popup>
          </Polyline>
        ))}

        {activeRoute && (
          <Polyline
            key={`active-${activeRoute.route_id}`}
            positions={activeRoute.coordinates}
            pathOptions={{
              color: "#2563eb",
              weight: 7,
              opacity: 0.95,
            }}
          >
            <Popup>
              <strong>
                Selected Route {activeRoute.route_id}
              </strong>
              <br />
              Distance: {activeRoute.distance_km} km
              <br />
              Travel time: {activeRoute.travel_time}
              <br />
              Reported delay: {activeRoute.traffic_delay}
            </Popup>
          </Polyline>
        )}

        {sourcePosition && (
          <CircleMarker
            center={sourcePosition}
            radius={9}
            pathOptions={{
              color: "#ffffff",
              fillColor: "#16a34a",
              fillOpacity: 1,
              weight: 3,
            }}
          >
            <Popup>
              <strong>Starting Location</strong>
              <br />
              {source.poi?.name ||
                source.address?.streetName ||
                source.address?.freeformAddress}
            </Popup>
          </CircleMarker>
        )}

        {destinationPosition && (
          <CircleMarker
            center={destinationPosition}
            radius={9}
            pathOptions={{
              color: "#ffffff",
              fillColor: "#dc2626",
              fillOpacity: 1,
              weight: 3,
            }}
          >
            <Popup>
              <strong>Destination</strong>
              <br />
              {destination.poi?.name ||
                destination.address?.streetName ||
                destination.address?.freeformAddress}
            </Popup>
          </CircleMarker>
        )}

        <FitRoute
          coordinates={activeRoute?.coordinates}
        />
      </MapContainer>

      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          gap: "18px",
          padding: "15px 0",
          fontSize: "12px",
        }}
      >
        <span style={{ color: "#16a34a" }}>
          ● Starting location
        </span>

        <span style={{ color: "#dc2626" }}>
          ● Destination
        </span>

        <span style={{ color: "#2563eb" }}>
          ━ Selected route
        </span>

        <span style={{ color: "#64748b" }}>
          ━ Alternative routes
        </span>
      </div>
    </div>
  );
}

export default RouteMap;
