import React from "react"

function BaseIcon({ children, size = 20, className = "", viewBox = "0 0 24 24" }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox={viewBox}
      className={className}
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
    >
      {children}
    </svg>
  )
}

export function ShieldIcon({ size = 20, className = "" }) {
  return (
    <BaseIcon size={size} className={className}>
      <path
        d="M12 2l7 4v6c0 5-3.1 9.7-7 10-3.9-.3-7-5-7-10V6l7-4z"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinejoin="round"
      />
      <path
        d="M9.5 12l1.7 1.7L14.8 10"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </BaseIcon>
  )
}

export function AlertIcon({ size = 20, className = "" }) {
  return (
    <BaseIcon size={size} className={className}>
      <path
        d="M12 9v4"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
      <path
        d="M12 17h.01"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
      />
      <path
        d="M10.3 3.6L2.7 18.1c-.6 1.2.2 2.7 1.6 2.7h15.4c1.4 0 2.2-1.5 1.6-2.7L13.7 3.6c-.7-1.4-2.8-1.4-3.4 0z"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinejoin="round"
      />
    </BaseIcon>
  )
}

export function LockIcon({ size = 20, className = "" }) {
  return (
    <BaseIcon size={size} className={className}>
      <path
        d="M7 11V8a5 5 0 0110 0v3"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
      <path
        d="M6 11h12v10H6V11z"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinejoin="round"
      />
      <path
        d="M12 15v3"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
    </BaseIcon>
  )
}

