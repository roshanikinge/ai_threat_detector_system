import React from "react"

export default function GlowButton({ children, className = "", ...rest }) {
  const cn = `btn btnPrimary ${className}`.trim()
  return (
    <button className={cn} {...rest}>
      {children}
    </button>
  )
}

