import React from "react"
import { useNavigate } from "react-router-dom"
import GlowButton from "../components/GlowButton"
import { LockIcon, ShieldIcon, AlertIcon } from "../components/ThreatIcons"

export default function Home() {
  const navigate = useNavigate()

  return (
    <div className="hero">
      <div className="heroHeader">
        <h1>
          AI Cybersecurity <span style={{ color: "var(--neon)" }}>Threat Detection</span>
        </h1>
        
      </div>

      <div style={{ height: 16 }} />

      <div className="grid2 heroActions">
        <div className="panel actionCard">
          <div className="panelInner">
            <div className="actionTop">
              <ShieldIcon size={22} className="iconNeon" />
              <div className="actionText">
                <div className="actionTitle">URL Detection</div>
                <div className="actionSub">Predict risk + reasons</div>
              </div>
            </div>
            <div style={{ height: 10 }} />
            <GlowButton type="button" onClick={() => navigate("/url")}>
              Check URL
            </GlowButton>
          </div>
        </div>

        <div className="panel actionCard">
          <div className="panelInner">
            <LockIcon size={22} className="iconNeon" />
            <div style={{ height: 10 }} />
            <div className="actionTitle">Email Analysis</div>
            <div className="actionSub">Classify phishing content</div>
            <div style={{ height: 10 }} />
            <GlowButton type="button" onClick={() => navigate("/email")}>
              Analyze Email
            </GlowButton>
          </div>
        </div>

        <div className="panel actionCard">
          <div className="panelInner">
            <AlertIcon size={22} className="iconNeon" />
            <div style={{ height: 10 }} />
            <div className="actionTitle">Threat Dashboard</div>
            <div className="actionSub">Charts + model accuracy</div>
            <div style={{ height: 10 }} />
            <GlowButton type="button" onClick={() => navigate("/dashboard")}>
              View Dashboard
            </GlowButton>
          </div>
        </div>
      </div>

      <div className="heroFooter muted">
        Tip: You may be asked to login to access detection tools.
      </div>
    </div>
  )
}

