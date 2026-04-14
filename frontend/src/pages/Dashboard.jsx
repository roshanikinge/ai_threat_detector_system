import React, { useEffect, useMemo, useState } from "react"
import { Bar, Doughnut } from "react-chartjs-2"
import {
  ArcElement,
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip,
} from "chart.js"

import { fetchDashboardStats, fetchModelStats } from "../api"
import { ShieldIcon, AlertIcon } from "../components/ThreatIcons"

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend)

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [modelStats, setModelStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    let isMounted = true
    async function load() {
      setLoading(true)
      setError("")
      try {
        const [dashboardData, modelData] = await Promise.all([
          fetchDashboardStats(),
          fetchModelStats(),
        ])
        if (isMounted) {
          setStats(dashboardData)
          setModelStats(modelData)
        }
      } catch (err) {
        if (isMounted) setError(err.message || "Failed to load dashboard stats.")
      } finally {
        if (isMounted) setLoading(false)
      }
    }
    load()
    return () => {
      isMounted = false
    }
  }, [])

  const barData = useMemo(() => {
    const phishing = stats?.phishing_vs_legitimate?.phishing ?? 0
    const legitimate = stats?.phishing_vs_legitimate?.legitimate ?? 0
    return {
      labels: ["Phishing", "Legitimate"],
      datasets: [
        {
          label: "Predictions",
          data: [phishing, legitimate],
          backgroundColor: [
            "rgba(255, 59, 107, 0.35)",
            "rgba(0, 255, 204, 0.25)",
          ],
          borderColor: ["rgba(255, 59, 107, 0.85)", "rgba(0, 255, 204, 0.85)"],
          borderWidth: 1.5,
        },
      ],
    }
  }, [stats])

  const doughnutData = useMemo(() => {
    const getBestAccuracy = (models, bestName) => {
      if (!Array.isArray(models) || models.length === 0) return null
      const row = models.find((m) => m.model === bestName) || models[0]
      const val = Number(row?.accuracy)
      return Number.isFinite(val) ? val : null
    }

    // Prefer real CSV evaluation stats from /api/model-stats.
    const urlPctFromModels = getBestAccuracy(modelStats?.url_models, modelStats?.best_url_model)
    const emailPctFromModels = getBestAccuracy(modelStats?.email_models, modelStats?.best_email_model)

    // Fallback to /api/dashboard_stats legacy values (0..1) if needed.
    const fallbackUrl = Math.max(0, Math.min(100, (stats?.model_accuracy?.url_model_accuracy ?? 0) * 100))
    const fallbackEmail = Math.max(0, Math.min(100, (stats?.model_accuracy?.email_model_accuracy ?? 0) * 100))

    const urlPct = urlPctFromModels ?? fallbackUrl
    const emailPct = emailPctFromModels ?? fallbackEmail

    return {
      labels: ["URL Model Accuracy", "Email Model Accuracy"],
      datasets: [
        {
          label: "Accuracy",
          data: [urlPct, emailPct],
          backgroundColor: ["rgba(0, 255, 204, 0.25)", "rgba(124, 77, 255, 0.22)"],
          borderColor: ["rgba(0, 255, 204, 0.90)", "rgba(124, 77, 255, 0.85)"],
          borderWidth: 1.5,
        },
      ],
    }
  }, [stats, modelStats])

  const chartOptions = useMemo(() => {
    return {
      responsive: true,
      plugins: {
        legend: { labels: { color: "rgba(185, 255, 240, 0.9)" } },
        tooltip: { enabled: true },
      },
      scales: {
        x: { ticks: { color: "rgba(185, 255, 240, 0.85)" }, grid: { color: "rgba(185, 255, 240, 0.08)" } },
        y: { ticks: { color: "rgba(185, 255, 240, 0.85)" }, grid: { color: "rgba(185, 255, 240, 0.08)" } },
      },
    }
  }, [])

  return (
    <div className="hero">
      <div className="panel">
        <div className="panelInner">
          <div className="sectionTitle">
              <span style={{ color: "var(--neon)" }}>
                <ShieldIcon size={18} />
              </span>
            <h2>Threat Dashboard</h2>
          </div>
          <p className="muted" style={{ marginTop: 0 }}>
            Live visualization of phishing vs legitimate predictions, plus model accuracy.
          </p>

          {loading ? (
            <div style={{ paddingTop: 10, display: "flex", alignItems: "center", gap: 10 }}>
              <span className="spinner" /> Loading stats...
            </div>
          ) : null}

          {error ? <div className="errorBox" style={{ marginTop: 12 }}>{error}</div> : null}

          {!loading && stats ? (
            <>
              <div className="metricRow" style={{ marginTop: 10 }}>
                <div className="kpi">
                  <div className="kTitle">Overall Predictions</div>
                  <div className="kValue">{stats.total_predictions?.overall ?? 0}</div>
                </div>
                <div className="kpi">
                  <div className="kTitle">URL vs Email</div>
                  <div className="kValue" style={{ fontSize: 16 }}>
                    URL: {stats.total_predictions?.url ?? 0} | Email: {stats.total_predictions?.email ?? 0}
                  </div>
                </div>
              </div>

              <div style={{ height: 14 }} />

              <div className="grid2" style={{ alignItems: "stretch" }}>
                <div className="panel" style={{ padding: 12 }}>
                  <div className="sectionTitle" style={{ marginBottom: 8 }}>
                    <h2 style={{ fontSize: 14, margin: 0 }}>Phishing vs Legitimate</h2>
                  </div>
                  <Bar data={barData} options={chartOptions} />
                </div>

                <div className="panel" style={{ padding: 12 }}>
                  <div className="sectionTitle" style={{ marginBottom: 8 }}>
                    <h2 style={{ fontSize: 14, margin: 0 }}>Model Accuracy</h2>
                  </div>
                  <Doughnut data={doughnutData} />
                </div>
              </div>

              <ModelComparison data={modelStats} loading={loading} />
            </>
          ) : null}
        </div>
      </div>
    </div>
  )
}

function ModelComparison({ data, loading }) {
  useEffect(() => {
    if (!document.getElementById("chartjs-cdn")) {
      const script = document.createElement("script");
      script.id = "chartjs-cdn";
      script.src = "https://cdn.jsdelivr.net/npm/chart.js";
      document.head.appendChild(script);
    }
  }, []);

  useEffect(() => {
    if (!loading && data) {
      setTimeout(() => {
        if (!window.Chart) return;
        
        const renderChart = (canvasId, models, bestModel) => {
          const ctx = document.getElementById(canvasId);
          if (!ctx) return;
          if (window[canvasId + '_instance']) {
              window[canvasId + '_instance'].destroy();
          }
          
          const labels = models.map(m => m.model);
          const f1Scores = models.map(m => m.f1);
          const bgColors = models.map(m => m.model === bestModel ? "rgba(0, 255, 204, 0.6)" : "rgba(185, 255, 240, 0.2)");
          const borderColors = models.map(m => m.model === bestModel ? "rgba(0, 255, 204, 1)" : "rgba(185, 255, 240, 0.5)");

          window[canvasId + '_instance'] = new window.Chart(ctx, {
            type: 'bar',
            data: {
              labels,
              datasets: [{
                label: 'F1 Score',
                data: f1Scores,
                backgroundColor: bgColors,
                borderColor: borderColors,
                borderWidth: 1
              }]
            },
            options: {
              indexAxis: 'y',
              responsive: true,
              plugins: { legend: { display: false } },
              scales: {
                x: { max: 100, ticks: { color: "rgba(185, 255, 240, 0.85)" }, grid: { color: "rgba(185, 255, 240, 0.08)"} },
                y: { ticks: { color: "rgba(185, 255, 240, 0.85)" }, grid: { display: false} }
              }
            }
          });
        };
        
        renderChart("urlModelChart", data.url_models || [], data.best_url_model);
        renderChart("emailModelChart", data.email_models || [], data.best_email_model);
      }, 500);
    }
  }, [loading, data]);

  if (loading) {
    return (
      <div style={{ marginTop: 20 }}>
        <h2 style={{ fontSize: 18 }}>Model Comparison</h2>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span className="spinner" /> Fetching model-stats... (may take up to 20s for initial training)
        </div>
      </div>
    );
  }

  if (!data) return null;

  const renderTable = (models, bestModel) => (
    <table style={{ width: "100%", textAlign: "left", borderCollapse: "collapse", marginBottom: 20 }}>
      <thead>
        <tr style={{ borderBottom: "1px solid rgba(185, 255, 240, 0.2)" }}>
          <th style={{ padding: "8px 0" }}>Model</th>
          <th>Accuracy</th>
          <th>Precision</th>
          <th>Recall</th>
          <th>F1</th>
        </tr>
      </thead>
      <tbody>
        {(models || []).map(m => (
          <tr key={m.model} style={{ color: m.model === bestModel ? "var(--neon)" : "inherit" }}>
            <td style={{ padding: "8px 0" }}>
              {m.model}
              {m.error ? <span className="muted" style={{ marginLeft: 8 }}>(failed)</span> : null}
            </td>
            <td>{m.accuracy}%</td>
            <td>{m.precision}%</td>
            <td>{m.recall}%</td>
            <td>{m.f1}%</td>
          </tr>
        ))}
      </tbody>
    </table>
  );

  return (
    <div style={{ marginTop: 40 }}>
      <div className="sectionTitle" style={{ marginBottom: 16 }}>
        <h2>Model Comparison</h2>
      </div>

      <div className="grid2" style={{ alignItems: "stretch" }}>
        <div className="panel" style={{ padding: 12 }}>
          <h3 style={{ fontSize: 16, marginTop: 0, marginBottom: 12 }}>URL Detection Models</h3>
          {data.deployed_url_model ? (
            <div className="muted" style={{ marginBottom: 8 }}>
              Deployed model: <strong>{data.deployed_url_model}</strong>
            </div>
          ) : null}
          {renderTable(data.url_models, data.best_url_model)}
          <canvas id="urlModelChart"></canvas>
        </div>

        <div className="panel" style={{ padding: 12 }}>
          <h3 style={{ fontSize: 16, marginTop: 0, marginBottom: 12 }}>Email Detection Models</h3>
          {renderTable(data.email_models, data.best_email_model)}
          <canvas id="emailModelChart"></canvas>
        </div>
      </div>
    </div>
  );
}

