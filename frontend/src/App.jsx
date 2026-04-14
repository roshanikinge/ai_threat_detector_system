import React, { useContext } from "react"
import { NavLink, Navigate, Route, Routes, Link } from "react-router-dom"
import { AuthProvider, AuthContext } from "./contexts/AuthContext"

import Home from "./pages/Home"
import Login from "./pages/Login"
import SignUp from "./pages/SignUp"
import URLDetection from "./pages/URLDetection"
import EmailAnalysis from "./pages/EmailAnalysis"
import Dashboard from "./pages/Dashboard"

function ProtectedRoute({ children }) {
  const { isAuthenticated } = useContext(AuthContext)
  return isAuthenticated ? children : <Navigate to="/login" />
}

function Navbar() {
  const { isAuthenticated, logout } = useContext(AuthContext)

  return (
    <div className="navbar">
      <div className="brand">
        <div className="brandMark" />
        <div className="brandText">
          <div className="brandTitle">AI Threat Detector</div>
          <div className="brandSub">URL + Email risk scanner</div>
        </div>
      </div>

      <div className="navLinks">
        <NavLink
          end
          className={({ isActive }) => `navLink ${isActive ? "navLinkActive" : ""}`}
          to="/"
        >
          Home
        </NavLink>
        <NavLink
          className={({ isActive }) => `navLink ${isActive ? "navLinkActive" : ""}`}
          to="/url"
        >
          URL Detection
        </NavLink>
        <NavLink
          className={({ isActive }) => `navLink ${isActive ? "navLinkActive" : ""}`}
          to="/email"
        >
          Email Analysis
        </NavLink>
        <NavLink
          className={({ isActive }) => `navLink ${isActive ? "navLinkActive" : ""}`}
          to="/dashboard"
        >
          Dashboard
        </NavLink>
        {isAuthenticated ? (
          <button className="navLink" onClick={logout} type="button" style={{ cursor: "pointer" }}>
            Logout
          </button>
        ) : (
          <Link className="navLink navLinkActive" to="/login">
            Login
          </Link>
        )}
      </div>
    </div>
  )
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<SignUp />} />
      <Route path="/url" element={<ProtectedRoute><URLDetection /></ProtectedRoute>} />
      <Route path="/email" element={<ProtectedRoute><EmailAnalysis /></ProtectedRoute>} />
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <div className="appWrap">
        <div className="topGlow" />
        <div className="container">
          <Navbar />
          <div className="mainArea">
            <AppRoutes />
          </div>
        </div>
      </div>
    </AuthProvider>
  )
}

