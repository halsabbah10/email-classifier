import React from "react";
import { EmailDetail } from "../types";
import CategoryBadge from "./CategoryBadge";

export default function EmailDetailView({
  data, onOverride
}: { data: EmailDetail; onOverride: (label: string) => void }) {
  const labels = ["Billing Issue","Technical Support","Feedback","Other"];
  const email = data.email;

  return (
    <div style={{ border: "1px solid #ddd", padding: 16, borderRadius: 8 }}>
      <h3>#{email.id} — {email.subject}</h3>
      <p><strong>From:</strong> {email.sender ?? "-"}</p>
      <p><strong>Received:</strong> {email.received_at ?? "-"}</p>
      <pre style={{ whiteSpace: "pre-wrap" }}>{email.body}</pre>

      <h4>Classification History</h4>
      <ul>
        {data.classifications.map(c => (
          <li key={c.id}>
            <CategoryBadge label={c.label} /> — {c.method} {typeof c.confidence === "number" ? `(${(c.confidence * 100).toFixed(1)}%)` : ""}
          </li>
        ))}
      </ul>

      <div style={{ marginTop: 12 }}>
        <label>
          Override:&nbsp;
          <select onChange={(e) => onOverride(e.target.value)} defaultValue="">
            <option value="" disabled>Choose label</option>
            {labels.map(l => <option key={l} value={l}>{l}</option>)}
          </select>
        </label>
      </div>
    </div>
  );
}