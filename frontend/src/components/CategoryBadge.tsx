import React from "react";

export default function CategoryBadge({ label }: { label?: string | null }) {
  const color =
    label === "Billing Issue" ? "#b91c1c" :
    label === "Technical Support" ? "#1d4ed8" :
    label === "Feedback" ? "#047857" :
    label ? "#6b7280" : "#9ca3af";
  return (
    <span style={{
      background: color, color: "white", padding: "2px 8px",
      borderRadius: 8, fontSize: 12
    }}>
      {label ?? "Unclassified"}
    </span>
  );
}