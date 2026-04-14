import React, { createContext, useEffect, useMemo, useState } from "react"

export const AuthContext = createContext(null)

const STORAGE_USERS_KEY = "ai_td_users_v1"
const STORAGE_SESSION_KEY = "ai_td_session_v1"

function safeParse(json, fallback) {
  if (json === null || json === undefined || json === "") return fallback
  try {
    const parsed = JSON.parse(json)
    // localStorage may contain the literal string "null"
    return parsed === null ? fallback : parsed
  } catch {
    return fallback
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)

  useEffect(() => {
    const session = safeParse(localStorage.getItem(STORAGE_SESSION_KEY), null)
    if (session && session.email) {
      setUser({ email: session.email })
    }
  }, [])

  const api = useMemo(() => {
    return {
      user,
      isAuthenticated: Boolean(user),
      signup: async (email, password) => {
        const parsed = safeParse(localStorage.getItem(STORAGE_USERS_KEY), [])
        const users = Array.isArray(parsed) ? parsed : []
        const normalizedEmail = (email || "").trim().toLowerCase()
        if (!normalizedEmail || !password) {
          return { success: false, message: "Email and password are required." }
        }
        if (users.some((u) => u.email === normalizedEmail)) {
          return { success: false, message: "Account already exists." }
        }
        // Demo-only: store plaintext. Replace with real auth on the backend for production.
        users.push({ email: normalizedEmail, password })
        localStorage.setItem(STORAGE_USERS_KEY, JSON.stringify(users))
        localStorage.setItem(STORAGE_SESSION_KEY, JSON.stringify({ email: normalizedEmail }))
        setUser({ email: normalizedEmail })
        return { success: true, message: "Account created. Welcome." }
      },
      login: async (email, password) => {
        const parsed = safeParse(localStorage.getItem(STORAGE_USERS_KEY), [])
        const users = Array.isArray(parsed) ? parsed : []
        const normalizedEmail = (email || "").trim().toLowerCase()
        const found = users.find((u) => u.email === normalizedEmail)
        if (!found || found.password !== password) {
          return { success: false, message: "Invalid email or password." }
        }
        localStorage.setItem(STORAGE_SESSION_KEY, JSON.stringify({ email: normalizedEmail }))
        setUser({ email: normalizedEmail })
        return { success: true, message: "Logged in successfully." }
      },
      logout: () => {
        localStorage.removeItem(STORAGE_SESSION_KEY)
        setUser(null)
      },
    }
  }, [user])

  return <AuthContext.Provider value={api}>{children}</AuthContext.Provider>
}

