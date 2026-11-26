"use client";

import { useEffect, useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_GATEWAY_URL || "http://localhost:8000";

interface TraceRow {
  trace_id: string;
  routed_engine: string;
  firewall_blocked_chunks: number;
  contradictions_resolved: number;
  llm_provider: string;
  total_tokens: number;
  latency_ms: number;
}

export default function ControlPlanePage() {
  const [workspaceId, setWorkspaceId] = useState("acme-legal");
  const [query, setQuery] = useState(
    "Who authorizes HelixDB encryption key rotations in eu-central-2, and is the chair compliant with EMA DORA?"
  );
  const [simulateAttack, setSimulateAttack] = useState(false);
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<Record<string, unknown> | null>(null);
  const [telemetry, setTelemetry] = useState<{ metrics: Record<string, number>; recent_traces: TraceRow[] } | null>(null);
  const [uploadStatus, setUploadStatus] = useState("");

  async function refreshTelemetry(ws: string) {
    try {
      const r = await fetch(`${API_BASE}/api/v1/telemetry?workspace_id=${encodeURIComponent(ws)}`);
      if (r.ok) setTelemetry(await r.json());
    } catch {
      // Gateway offline in static preview
    }
  }

  useEffect(() => {
    refreshTelemetry(workspaceId);
  }, [workspaceId]);

  async function handleRunQuery(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/unified/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, workspace_id: workspaceId, simulate_attack: simulateAttack }),
      });
      setResponse(await res.json());
      await refreshTelemetry(workspaceId);
    } finally {
      setLoading(false);
    }
  }

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${API_BASE}/api/v1/workspaces/${encodeURIComponent(workspaceId)}/ingest`, {
      method: "POST",
      body: form,
    });
    const data = await res.json();
    setUploadStatus(`Indexed ${data.filename} (${data.chunks} chunks, sha256=${String(data.sha256 || "").slice(0, 10)})`);
  }

  const m = telemetry?.metrics || {};
  const resultObj = (response?.result || {}) as Record<string, unknown>;

  return (
    <main>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 24 }}>FDE Enterprise AI Control Plane</h1>
          <p style={{ margin: "4px 0 0", color: "var(--muted)" }}>
            Temporal Claim-Diff RAG + Adversarial Prompt Firewall + Observability Telemetry
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <label htmlFor="ws-input" style={{ fontSize: 13, color: "var(--muted)" }}>Workspace</label>
          <input
            id="ws-input"
            className="input"
            style={{ width: 160 }}
            value={workspaceId}
            onChange={(e) => setWorkspaceId(e.target.value)}
          />
        </div>
      </div>

      <div className="grid" style={{ marginBottom: 20 }}>
        <div className="card">
          <div style={{ fontSize: 12, color: "var(--muted)" }}>Total Requests</div>
          <div style={{ fontSize: 22, fontWeight: 700 }}>{m.total_requests ?? 0}</div>
        </div>
        <div className="card">
          <div style={{ fontSize: 12, color: "var(--muted)" }}>Avg Latency</div>
          <div style={{ fontSize: 22, fontWeight: 700 }}>{m.avg_latency_ms ?? 0} ms</div>
        </div>
        <div className="card">
          <div style={{ fontSize: 12, color: "var(--muted)" }}>Attacks Blocked</div>
          <div style={{ fontSize: 22, fontWeight: 700, color: "var(--good)" }}>{m.total_blocked_attacks ?? 0}</div>
        </div>
        <div className="card">
          <div style={{ fontSize: 12, color: "var(--muted)" }}>Grounding Rate</div>
          <div style={{ fontSize: 22, fontWeight: 700 }}>{m.grounding_rate_pct ?? 100}%</div>
        </div>
      </div>

      <div className="card" style={{ marginBottom: 20 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <strong>Ingest Customer PDF / Markdown into Workspace</strong>
          <input type="file" accept=".pdf,.md,.txt" onChange={handleUpload} />
        </div>
        {uploadStatus && <div style={{ fontSize: 13, color: "var(--good)", marginBottom: 10 }}>{uploadStatus}</div>}

        <form onSubmit={handleRunQuery}>
          <textarea rows={3} value={query} onChange={(e) => setQuery(e.target.value)} />
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 12 }}>
            <label style={{ fontSize: 13, display: "flex", gap: 8, alignItems: "center" }}>
              <input type="checkbox" checked={simulateAttack} onChange={(e) => setSimulateAttack(e.target.checked)} />
              Inject Simulated Indirect Prompt Override (Test Firewall)
            </label>
            <button className="btn" type="submit" disabled={loading}>
              {loading ? "Running Guardrails..." : "Execute Guarded Pipeline"}
            </button>
          </div>
        </form>
      </div>

      {response && (
        <div className="card" style={{ marginBottom: 20 }}>
          <div style={{ display: "flex", gap: 10, marginBottom: 10 }}>
            <span className="badge">{String(response.routed_engine)}</span>
            <span className="badge">Confidence: {String(response.router_confidence)}</span>
            <span className="badge">Firewall Blocked: {String(response.firewall_blocked)}</span>
            <span className="badge">{String(response.latency_ms)} ms</span>
          </div>
          <pre style={{ whiteSpace: "pre-wrap", fontSize: 13, margin: 0 }}>
            {String(resultObj.draft_answer || JSON.stringify(resultObj, null, 2))}
          </pre>
        </div>
      )}

      <div className="card">
        <strong style={{ display: "block", marginBottom: 10 }}>Recent Telemetry Traces</strong>
        <table>
          <thead>
            <tr>
              <th>Trace ID</th>
              <th>Engine</th>
              <th>Blocked</th>
              <th>Conflicts</th>
              <th>Provider</th>
              <th>Tokens</th>
              <th>Latency</th>
            </tr>
          </thead>
          <tbody>
            {(telemetry?.recent_traces || []).map((t) => (
              <tr key={t.trace_id}>
                <td>{t.trace_id}</td>
                <td>{t.routed_engine}</td>
                <td>{t.firewall_blocked_chunks}</td>
                <td>{t.contradictions_resolved}</td>
                <td>{t.llm_provider}</td>
                <td>{t.total_tokens}</td>
                <td>{t.latency_ms} ms</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}
