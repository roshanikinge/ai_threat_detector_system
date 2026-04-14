import React, { useState } from "react"
import GlowButton from "../components/GlowButton"
import ResultCard from "../components/ResultCard"
import { predictEmail } from "../api"
import { AlertIcon, ShieldIcon } from "../components/ThreatIcons"

export default function EmailAnalysis() {
  const [emailText, setEmailText] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const [result, setResult] = useState(null)

  async function handleAnalyze(e) {
    e.preventDefault()
    setLoading(true)
    setError("")
    setResult(null)
    try {
      const data = await predictEmail(emailText)
      setResult(data)
    } catch (err) {
      setError(err.message || "Email analysis failed.")
    } finally {
      setLoading(false)
    }
  }

  const isPhishing = result?.category === "Phishing"

  return (
    <div className="hero">
      <div className="panel">
        <div className="panelInner">
          <div className="sectionTitle">
            <h2>Email Analysis</h2>
          </div>
          <p className="muted" style={{ marginTop: 0 }}>
            Paste email text to classify it as phishing or legitimate. Returns category and confidence.
          </p>

          <form onSubmit={handleAnalyze}>
            <div className="field">
              <label className="label" htmlFor="emailText">
                Email Text
              </label>
              <textarea
                id="emailText"
                className="textarea"
                value={emailText}
                required
                placeholder="Paste the email content here..."
                onChange={(e) => setEmailText(e.target.value)}
              />
            </div>

            <div className="btnRow">
              <GlowButton type="submit" disabled={loading}>
                {loading ? (
                  <span style={{ display: "inline-flex", alignItems: "center", gap: 10 }}>
                    <span className="spinner" /> Scanning...
                  </span>
                ) : (
                  "Analyze Email"
                )}
              </GlowButton>
              <button
                className="btn"
                type="button"
                onClick={() => {
                  setEmailText("")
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
              title="Email Classification"
                  icon={isPhishing ? <AlertIcon size={18} className="iconDanger" /> : <ShieldIcon size={18} className="iconNeon" />}
              badge={{
                text: result.category,
                className: `badge ${isPhishing ? "badgeDanger" : ""}`,
              }}
            >
              <div className="metricRow">
                <div className="kpi">
                  <div className="kTitle">Confidence</div>
                  <div className="kValue">{Math.round((result.confidence || 0) * 100)}%</div>
                </div>
                <div className="kpi">
                  <div className="kTitle">Model Type</div>
                  <div className="kValue" style={{ fontSize: 16 }}>
                    Naive Bayes + NLP preprocessing
                  </div>
                </div>
              </div>
            </ResultCard>
          </div>
        </div>
      ) : null}
    </div>
  )
}

