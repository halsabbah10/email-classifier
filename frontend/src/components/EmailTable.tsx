import React from "react";
import CategoryBadge from "./CategoryBadge";
import { EmailListItem } from "../types";

export default function EmailTable({
  items, onSelect
}: { items: EmailListItem[]; onSelect: (id: number) => void }) {
  return (
    <table style={{ width: "100%", borderCollapse: "collapse" }}>
      <thead>
        <tr>
          <th align="left">ID</th>
          <th align="left">Sender</th>
          <th align="left">Subject</th>
          <th align="left">Category</th>
          <th align="left">Received</th>
        </tr>
      </thead>
      <tbody>
        {items.map(row => (
          <tr key={row.id} style={{ cursor: "pointer" }} onClick={() => onSelect(row.id)}>
            <td>{row.id}</td>
            <td>{row.sender ?? "-"}</td>
            <td>{row.subject}</td>
            <td><CategoryBadge label={row.latest_label} /></td>
            <td>{row.received_at ?? "-"}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}