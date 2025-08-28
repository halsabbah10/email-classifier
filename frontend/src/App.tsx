import React, { useEffect, useState } from "react";
import api from "./api/client";
import EmailTable from "./components/EmailTable";
import EmailDetailView from "./components/EmailDetail";
import { PaginatedEmails, EmailDetail } from "./types";

export default function App() {
  const [page, setPage] = useState(1);
  const [data, setData] = useState<PaginatedEmails | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [detail, setDetail] = useState<EmailDetail | null>(null);

  const load = async (p = page) => {
    const res = await api.get<PaginatedEmails>(`/emails?page=${p}&page_size=10`);
    setData(res.data);
  };

  const loadDetail = async (id: number) => {
    const res = await api.get<EmailDetail>(`/emails/${id}`);
    setSelectedId(id);
    setDetail(res.data);
  };

  const doOverride = async (label: string) => {
    if (!selectedId) return;
    await api.post(`/emails/${selectedId}/override`, { label });
    await loadDetail(selectedId);
    await load(page);
  };

  useEffect(() => { load(1); }, []);

  return (
    <div style={{ maxWidth: 1100, margin: "0 auto", padding: 24 }}>
      <h2>Email Classifier</h2>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
        <div>
          <h3>Inbox</h3>
          {data && <EmailTable items={data.items} onSelect={loadDetail} />}
          <div style={{ marginTop: 12 }}>
            <button disabled={!data || page <= 1} onClick={() => { setPage(page - 1); load(page - 1); }}>Prev</button>
            <span style={{ margin: "0 8px" }}>Page {page}</span>
            <button disabled={!data || (data.page * data.page_size >= data.total)} onClick={() => { setPage(page + 1); load(page + 1); }}>Next</button>
          </div>
        </div>

        <div>
          <h3>Details</h3>
          {detail ? (
            <EmailDetailView data={detail} onOverride={doOverride} />
          ) : (
            <p>Select an email to view details.</p>
          )}
        </div>
      </div>
    </div>
  );
}