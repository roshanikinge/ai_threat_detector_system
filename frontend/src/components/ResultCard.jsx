import React from "react"

export default function ResultCard({ badge, title, icon = null, children }) {
  const isDanger = Boolean(badge?.className && badge.className.includes("badgeDanger"))

  return (
    <div className="resultCard">
      <div className="resultTop">
        <div className="resultTitleRow">
          {icon ? <div className={isDanger ? "resultIcon resultIconDanger" : "resultIcon"}>{icon}</div> : null}
          <div className="resultTitle">{title}</div>
        </div>
        {badge ? <div className={badge.className}>{badge.text}</div> : null}
      </div>
      <div>{children}</div>
    </div>
  )
}

