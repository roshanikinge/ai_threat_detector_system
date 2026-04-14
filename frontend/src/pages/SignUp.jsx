import React, { useContext, useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { AuthContext } from "../contexts/AuthContext"
import { LockIcon } from "../components/ThreatIcons"

export default function SignUp() {
  const auth = useContext(AuthContext)
  const navigate = useNavigate()

  const [form, setForm] = useState({ email: "", password: "" })
  const [message, setMessage] = useState({ type: "", text: "" })
  const [isLoading, setIsLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setIsLoading(true)
    setMessage({ type: "", text: "" })
    try {
      const res = await auth.signup(form.email, form.password)
      if (!res.success) {
        setMessage({ type: "error", text: res.message })
        setIsLoading(false)
        return
      }
      setMessage({ type: "success", text: res.message })
      setTimeout(() => navigate("/dashboard"), 500)
    } catch (err) {
      setMessage({ type: "error", text: err.message || "Sign up failed." })
      setIsLoading(false)
    }
  }

  return (
    <div className="grid2" style={{ alignItems: "stretch" }}>
      <div className="panel" style={{ gridColumn: "1 / -1" }}>
        <div className="panelInner">
          <div className="sectionTitle">
            <span style={{ color: "var(--neon)" }}>
              <LockIcon size={18} />
            </span>
            <h2>Sign Up</h2>
          </div>

          {message.text ? <div className={message.type === "error" ? "errorBox" : "resultCard"} style={{ marginBottom: 12 }}>{message.text}</div> : null}

          <form onSubmit={handleSubmit}>
            <div className="field">
              <label className="label" htmlFor="email">
                Email
              </label>
              <input
                id="email"
                className="input"
                type="email"
                value={form.email}
                required
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                placeholder="you@domain.com"
              />
            </div>

            <div className="field">
              <label className="label" htmlFor="password">
                Password
              </label>
              <input
                id="password"
                className="input"
                type="password"
                value={form.password}
                required
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                placeholder="Create a password"
              />
            </div>

            <div className="btnRow" style={{ marginTop: 8 }}>
              <button className="btn btnPrimary" type="submit" disabled={isLoading}>
                {isLoading ? <span className="spinner" /> : "Create Account"}
              </button>
              <Link to="/login" className="navLink" style={{ display: "inline-block" }}>
                Already have an account? Login
              </Link>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

