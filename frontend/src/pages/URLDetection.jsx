import React, { useState } from "react"
import GlowButton from "../components/GlowButton"
import ResultCard from "../components/ResultCard"
import { predictUrl } from "../api"
import { AlertIcon, ShieldIcon } from "../components/ThreatIcons"

export default function URLDetection() {
  const [url, setUrl] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [result, setResult] = useState(null)

  async function handleCheck(e) {
    e.preventDefault()
    setLoading(true)
    setError("")
    setResult(null)
    try {
      const data = await predictUrl(url)
      setResult(data)
    } catch (err) {
      setError(err.message || "URL prediction failed.")
    } finally {
      setLoading(false)
    }
  }

  const isPhishing = result?.prediction === "Phishing"

  return (
    <div className="hero">
      <div className="panel">
        <div className="panelInner">
          <div className="sectionTitle">
            <h2>URL Detection</h2>
          </div>
          <p className="muted" style={{ marginTop: 0 }}>
            Paste a URL to get a phishing prediction, a risk score, and explainable reasons.
          </p>

          <form onSubmit={handleCheck}>
            <div className="field">
              <label className="label" htmlFor="url">
                URL
              </label>
              <input
                id="url"
                className="input"
                type="url"
                value={url}
                required
                placeholder="https://example.com/login"
                onChange={(e) => setUrl(e.target.value)}
              />
            </div>

            <div className="btnRow">
              <GlowButton type="submit" disabled={loading}>
                {loading ? (
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}>
                    <span className="spinner" /> Scanning...
                  </span>
                ) : (
                  "Check URL"
                )}
              </GlowButton>
              <button
                className="btn"
                type="button"
                onClick={() => {
                  setUrl("")
                  setResult(null)
                  setError("")
                }}
              >
                Clear
              </button>
            </div>
          </form>

          {error ? <div className="errorBox">{error}</div> : null}
        </div>
      </div>

      <div style={{ height: 14 }} />

      {result ? (
        <div className="panel">
          <div className="panelInner">
            <ResultCard
              title="Prediction Result"
                  icon={isPhishing ? <AlertIcon size={18} className="iconDanger" /> : <ShieldIcon size={18} className="iconNeon" />}
              badge={{
                text: result.prediction,
                className: `badge ${isPhishing ? "badgeDanger" : ""}`,
              }}
            >
              <div className="metricRow">
                <div className="kpi">
                  <div className="kTitle">Risk Score</div>
                  <div className="kValue">{result.risk_score} / 100</div>
                </div>
                <div className="kpi">
                  <div className="kTitle">Model Hint</div>
                  <div className="kValue" style={{ fontSize: 16 }}>
                    Pattern-based features + ML
                  </div>
                </div>
              </div>

              <div style={{ height: 12 }} />

              <div className="resultTitle" style={{ marginBottom: 8 }}>
                Reasons
              </div>
              <ul className="reasonList">
                {Array.isArray(result.reasons) && result.reasons.length > 0 ? (
                  result.reasons.map((r, idx) => <li key={idx}>{r}</li>)
                ) : (
                  <li>No reasons were generated.</li>
                )}
              </ul>
            </ResultCard>
          </div>
        </div>
      ) : (
        <div className="muted" style={{ marginTop: 12 }}>
          Enter a URL and click <b>Check URL</b>.
        </div>
      )}
    </div>
  )
}

