import { useEffect, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import "leaflet/dist/leaflet.css";
import L from "leaflet";
import axios from "axios";

// Leaflet default marker icon fix
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
});

const API_BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

// Custom dot renderer: Anomaly points ko Red highlight karne ke liye
const AnomalyDot = (props) => {
  const { cx, cy, payload } = props;
  if (!payload || !payload.is_anomaly) {
    return <circle cx={cx} cy={cy} r={3} fill="#2563eb" />;
  }
  return (
    <circle
      cx={cx}
      cy={cy}
      r={6}
      fill="#ef4444"
      stroke="#ffffff"
      strokeWidth={2}
    />
  );
};

function App() {
  const [backendStatus, setBackendStatus] = useState("checking...");
  const [selectedRegion, setSelectedRegion] = useState("Delhi");
  const [chartMode, setChartMode] = useState("raw"); // "raw" | "detrended"
  const [analysis, setAnalysis] = useState(null);

  // Detective Wizard state
  const [query, setQuery] = useState("ocean warming");
  const [recommendations, setRecommendations] = useState([]);

  // 1. Health check
  useEffect(() => {
    axios
      .get(`${API_BASE}/health`)
      .then((res) => setBackendStatus(res.data.status))
      .catch(() => setBackendStatus("offline"));
  }, []);

  // 2. Fetch Region Analysis
  useEffect(() => {
    axios
      .get(`${API_BASE}/analyze-region?region=${selectedRegion}`)
      .then((res) => setAnalysis(res.data))
      .catch((err) => console.error("Analysis error:", err));
  }, [selectedRegion]);

  // 3. Call Detective Wizard API
  const handleRecommend = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post(`${API_BASE}/recommend-variables`, { query });
      setRecommendations(res.data.recommendations || []);
    } catch (err) {
      console.error("Detective API error:", err);
    }
  };

  const isSig = analysis?.stats?.is_significant;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh", width: "100vw", fontFamily: "sans-serif" }}>
      {/* Header */}
      <header
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: "12px 24px",
          backgroundColor: "#0f172a",
          color: "#fff",
        }}
      >
        <h1 style={{ margin: 0, fontSize: "1.15rem" }}>YELLOWJACKET — NASA SAC Dashboard</h1>
        <span
          style={{
            fontSize: "0.85rem",
            padding: "4px 12px",
            borderRadius: "999px",
            backgroundColor: backendStatus === "ok" ? "#16a34a" : "#dc2626",
          }}
        >
          Backend: {backendStatus}
        </span>
      </header>

      {/* Main Split Screen */}
      <main style={{ display: "flex", flex: 1, overflow: "hidden" }}>
        {/* Left Half: Leaflet Map */}
        <section style={{ width: "45%", height: "100%", borderRight: "2px solid #cbd5e1" }}>
          <MapContainer center={[20.5937, 78.9629]} zoom={5} style={{ height: "100%", width: "100%" }}>
            <TileLayer
              attribution='&copy; OpenStreetMap'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <Marker position={[28.6139, 77.209]} eventHandlers={{ click: () => setSelectedRegion("Delhi") }}>
              <Popup>
                <strong>Delhi</strong> <br /> Click to analyze!
              </Popup>
            </Marker>
            <Marker position={[10.8505, 76.2711]} eventHandlers={{ click: () => setSelectedRegion("Kerala") }}>
              <Popup>
                <strong>Kerala</strong> <br /> Click to analyze!
              </Popup>
            </Marker>
          </MapContainer>
        </section>

        {/* Right Half: Interactive Charts + Significance Badge + Detective Wizard */}
        <section
          style={{
            width: "55%",
            height: "100%",
            padding: "20px",
            backgroundColor: "#f8fafc",
            display: "flex",
            flexDirection: "column",
            gap: "16px",
            overflowY: "auto",
          }}
        >
          {/* Top Controls & Significance Scorecard */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "10px" }}>
            <div>
              <h2 style={{ margin: 0, fontSize: "1.1rem", color: "#0f172a" }}>
                Region Analysis: {selectedRegion}
              </h2>
              <div style={{ display: "flex", gap: "8px", marginTop: "6px" }}>
                <button
                  onClick={() => setChartMode("raw")}
                  style={{
                    padding: "6px 12px",
                    borderRadius: "6px",
                    border: "1px solid #cbd5e1",
                    cursor: "pointer",
                    backgroundColor: chartMode === "raw" ? "#2563eb" : "#fff",
                    color: chartMode === "raw" ? "#fff" : "#334155",
                  }}
                >
                  Raw Data
                </button>
                <button
                  onClick={() => setChartMode("detrended")}
                  style={{
                    padding: "6px 12px",
                    borderRadius: "6px",
                    border: "1px solid #cbd5e1",
                    cursor: "pointer",
                    backgroundColor: chartMode === "detrended" ? "#2563eb" : "#fff",
                    color: chartMode === "detrended" ? "#fff" : "#334155",
                  }}
                >
                  De-trended (Seasonal Removed)
                </button>
              </div>
            </div>

            {/* Significance Scorecard Badge */}
            {analysis?.stats && (
              <div
                style={{
                  padding: "8px 14px",
                  borderRadius: "8px",
                  backgroundColor: isSig ? "#dcfce7" : "#fee2e2",
                  color: isSig ? "#166534" : "#991b1b",
                  border: `1px solid ${isSig ? "#86efac" : "#fca5a5"}`,
                  fontSize: "0.85rem",
                  fontWeight: "600",
                }}
              >
                {isSig ? "🟢 Significant" : "🔴 Not Significant"} (p = {analysis.stats.p_value})
                <br />
                <span style={{ fontWeight: "400", fontSize: "0.78rem" }}>
                  Trend: {analysis.stats.trend} | R²: {analysis.stats.r_squared}
                </span>
              </div>
            )}
          </div>

          {/* Interactive Time-Series Chart */}
          <div style={{ backgroundColor: "#fff", padding: "16px", borderRadius: "10px", border: "1px solid #e2e8f0", height: "280px" }}>
            {analysis?.series ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={analysis.series}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="date" fontSize={11} />
                  <YAxis fontSize={11} />
                  <Tooltip />
                  <Line
                    type="monotone"
                    dataKey={chartMode}
                    stroke="#2563eb"
                    strokeWidth={2}
                    dot={<AnomalyDot />}
                    activeDot={{ r: 7 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p style={{ color: "#64748b", textAlign: "center", marginTop: "90px" }}>Loading chart data...</p>
            )}
          </div>
          <small style={{ color: "#64748b", marginTop: "-10px" }}>
            🔴 Red dots indicate statistical anomaly points.
          </small>

          {/* Detective Wizard */}
          <div style={{ backgroundColor: "#fff", padding: "16px", borderRadius: "10px", border: "1px solid #e2e8f0" }}>
            <h3 style={{ margin: "0 0 10px 0", fontSize: "1rem", color: "#0f172a" }}>
              🔍 NASA Variable Detective Wizard
            </h3>
            <form onSubmit={handleRecommend} style={{ display: "flex", gap: "8px" }}>
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Type e.g. forest loss, ocean warming, urban heat..."
                style={{ flex: 1, padding: "8px 12px", borderRadius: "6px", border: "1px solid #cbd5e1" }}
              />
              <button
                type="submit"
                style={{
                  padding: "8px 16px",
                  borderRadius: "6px",
                  border: "none",
                  backgroundColor: "#0f172a",
                  color: "#fff",
                  cursor: "pointer",
                }}
              >
                Find Variables
              </button>
            </form>

            {recommendations.length > 0 && (
              <div style={{ marginTop: "12px", display: "flex", flexDirection: "column", gap: "8px" }}>
                {recommendations.map((rec) => (
                  <div key={rec.id} style={{ padding: "10px", borderRadius: "6px", backgroundColor: "#f1f5f9", fontSize: "0.85rem" }}>
                    <strong>{rec.environment.toUpperCase()} — {rec.goal}</strong>
                    <ul style={{ margin: "4px 0 0 18px", padding: 0 }}>
                      {rec.nasa_variables.map((v) => (
                        <li key={v.dataset_code}>
                          <b>{v.name}</b> ({v.dataset_code}, {v.unit}): {v.definition}
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;