import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000/api",
  timeout: 10000,
});

export const fetchCatalog = () => api.get("/catalog");
export const fetchCorrelations = () => api.get("/correlations");
export const fetchDemoCases = () => api.get("/demo-cases");
export const fetchTrends = () => api.get("/trends");
export const predictVegetation = (ocean_temperature) =>
  api.post("/predict/vegetation", { ocean_temperature });
export const predictCluster = (payload) =>
  api.post("/predict/cluster", payload);

export default api;