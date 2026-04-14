const API_BASE_URL =
  (process.env.REACT_APP_API_BASE_URL || "http://localhost:5000").replace(/\/+$/, "")

async function postJson(path, body) {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  })

  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const msg = data?.message || `Request failed (${res.status})`
    throw new Error(msg)
  }
  return data
}

async function getJson(path) {
  const res = await fetch(`${API_BASE_URL}${path}`, { method: "GET" })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const msg = data?.message || `Request failed (${res.status})`
    throw new Error(msg)
  }
  return data
}

export async function predictUrl(url) {
  return postJson("/predict_url", { url })
}

export async function predictEmail(emailText) {
  return postJson("/predict_email", { email: emailText })
}

export async function fetchDashboardStats() {
  return getJson("/api/dashboard_stats")
}

export async function fetchModelStats() {
  return getJson("/api/model-stats")
}

