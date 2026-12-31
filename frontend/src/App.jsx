import { useEffect, useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import axios from "axios";

// Production (Vercel/Netlify) par VITE_API_URL use hoga, local par localhost:8000
const API_BASE = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

function App() {
  const [backendStatus, setBackendStatus] = useState("checking...");
  const [activeCase, setActiveCase] = useState("case_01_polar_ice");
  const [chartMode, setChartMode] = useState("raw"); // "raw" | "detrended"
  const [compareData, setCompareData] = useState(null);
  const [loading, setLoading] = useState(false);

  // Health check using API_BASE
  useEffect(() => {
    axios
      .get(`${API_BASE}/health`)
      .then((res) => setBackendStatus(res.data.status))
      .catch(() => setBackendStatus("offline"));
  }, []);

  // Load Dual-Region Comparison using API_BASE
  useEffect(() => {
    setLoading(true);
    axios
      .get(`${API_BASE}/compare-regions?case_id=${activeCase}`)
      .then((res) => setCompareData(res.data))
      .catch((err) => console.error("Compare API error:", err))
      .finally(() => setLoading(false));
  }, [activeCase]);

  const renderRegionCard = (regionInfo, color) => {
    if (!regionInfo) return null;
    const isSig = regionInfo.stats.mann_kendall.is_significant;

    return (
      <div className="card">
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: "8px",
            marginBottom: "12px",
          }}
        >
          <h3 style={{ margin: 0, fontSize: "1.05rem", color: "#f8fafc" }}>
            {regionInfo.name}
          </h3>
          <span
            style={{
              fontSize: "0.78rem",
              padding: "4px 10px",
              borderRadius: "999px",
              fontWeight: 600,
              backgroundColor: isSig ? "#064e3b" : "#7f1d1d",
              color: isSig ? "#6ee7b7" : "#fca5a5",
            }}
          >
            {isSig ? "Significant" : "Not Significant"} (p=
            {regionInfo.stats.mann_kendall.p_value})
          </span>
        </div>

        <div style={{ height: "260px", width: "100%" }}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={regionInfo.series} syncId="dual-sync">
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="year" stroke="#94a3b8" fontSize={12} />
              <YAxis stroke="#94a3b8" fontSize={12} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0f172a",
                  borderColor: "#334155",
                  color: "#f8fafc",
                }}
              />
              <Line
                type="monotone"
                dataKey={chartMode}
                stroke={color}
                strokeWidth={2.5}
                dot={{ r: 4 }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <p
          style={{
            margin: "10px 0 0 0",
            fontSize: "0.82rem",
            color: "#94a3b8",
          }}
        >
          Trend:{" "}
          <b style={{ color: "#e2e8f0" }}>
            {regionInfo.stats.mann_kendall.trend}
          </b>{" "}
          | R²:{" "}
          <b style={{ color: "#e2e8f0" }}>
            {regionInfo.stats.linear_regression.r_squared}
          </b>
        </p>
      </div>
    );
  };

  return (
    <div className="app-layout">
      {/* Header */}
      <header
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: "14px 20px",
          backgroundColor: "#0f172a",
          borderBottom: "1px solid #1e293b",
          flexWrap: "wrap",
          gap: "10px",
        }}
      >
        <h1 style={{ margin: 0, fontSize: "1.2rem", color: "#f8fafc" }}>
          YELLOWJACKET — Dual-Region Climate Dashboard
        </h1>
        <span
          style={{
            fontSize: "0.8rem",
            padding: "4px 12px",
            borderRadius: "999px",
            backgroundColor: backendStatus === "ok" ? "#15803d" : "#b91c1c",
            color: "#fff",
          }}
        >
          API: {backendStatus}
        </span>
      </header>

      {/* Controls Bar */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: "12px 20px",
          flexWrap: "wrap",
          gap: "12px",
          backgroundColor: "#111827",
          borderBottom: "1px solid #1e293b",
        }}
      >
        <div
          style={{
            display: "flex",
            gap: "8px",
            flexWrap: "wrap",
            alignItems: "center",
          }}
        >
          <span style={{ fontSize: "0.85rem", color: "#94a3b8" }}>
            Try Demo Case Study:
          </span>
          <button
            onClick={() => setActiveCase("case_01_polar_ice")}
            style={{
              padding: "6px 12px",
              borderRadius: "6px",
              border: "none",
              cursor: "pointer",
              fontWeight: 500,
              backgroundColor:
                activeCase === "case_01_polar_ice" ? "#0284c7" : "#334155",
              color: "#fff",
            }}
          >
            Arctic vs Antarctic Sea Ice
          </button>
          <button
            onClick={() => setActiveCase("case_02_amazon_climate")}
            style={{
              padding: "6px 12px",
              borderRadius: "6px",
              border: "none",
              cursor: "pointer",
              fontWeight: 500,
              backgroundColor:
                activeCase === "case_02_amazon_climate" ? "#0284c7" : "#334155",
              color: "#fff",
            }}
          >
            Amazon Deforestation vs Temp
          </button>
        </div>

        <div style={{ display: "flex", gap: "6px" }}>
          <button
            onClick={() => setChartMode("raw")}
            style={{
              padding: "6px 12px",
              borderRadius: "6px",
              border: "1px solid #475569",
              cursor: "pointer",
              backgroundColor: chartMode === "raw" ? "#f8fafc" : "transparent",
              color: chartMode === "raw" ? "#0f172a" : "#cbd5e1",
            }}
          >
            Raw Data
          </button>
          <button
            onClick={() => setChartMode("detrended")}
            style={{
              padding: "6px 12px",
              borderRadius: "6px",
              border: "1px solid #475569",
              cursor: "pointer",
              backgroundColor:
                chartMode === "detrended" ? "#f8fafc" : "transparent",
              color: chartMode === "detrended" ? "#0f172a" : "#cbd5e1",
            }}
          >
            De-trended
          </button>
        </div>
      </div>

      {/* Main Content */}
      {loading ? (
        <div className="spinner" />
      ) : (
        <>
          <div className="main-grid">
            {renderRegionCard(compareData?.region_a, "#38bdf8")}
            {renderRegionCard(compareData?.region_b, "#f59e0b")}
          </div>

          {compareData?.summary && (
            <div style={{ padding: "0 16px 20px 16px" }}>
              <div className="card" style={{ borderLeft: "4px solid #38bdf8" }}>
                <strong style={{ color: "#f8fafc" }}>
                  {compareData.title} ({compareData.timeline}):
                </strong>{" "}
                <span style={{ color: "#cbd5e1" }}>{compareData.summary}</span>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default App;