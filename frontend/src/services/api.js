
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
  timeout: 120000,
});

export const checkBackend = async () => {
  const response = await api.get("/");
  return response.data;
};

export const searchStreets = async (query) => {
  const response = await api.get("/api/search", {
    params: { q: query },
  });
  return response.data.results || [];
};

export const getTrafficReport = async (selected) => {
  const response = await api.post("/api/traffic", {
    selected,
  });
  return response.data;
};

export const getBestRoutes = async (source, destination) => {
  const response = await api.post("/api/routes", {
    source,
    destination,
  });
  return response.data;
};

export const getHotspots = async () => {
  const response = await api.get("/api/hotspots");
  return response.data;
};

export const getAnalytics = async () => {
  const response = await api.get("/api/analytics");
  return response.data;
};

export const optimizeSignals = async (data) => {
  const response = await api.post(
    "/api/signals/optimize",
    data
  );
  return response.data;
};

export const getHistory = async () => {
  const response = await api.get("/api/history");
  return response.data;
};

export default api;
