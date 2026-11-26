import json
import os
import sqlite3
import time
import uuid
from typing import Any, Dict, List, Optional


class TelemetryStore:
    """
    SQLite-backed Multi-Tenant Workspace Registry & AI Observability Store.
    Tracks customer document ingestion hashes, query routing, latency, tokens,
    estimated USD cost, and firewall blocks across workspaces.
    """

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_dir = os.path.join(root, "artifacts")
            os.makedirs(data_dir, exist_ok=True)
            db_path = os.path.join(data_dir, "fde_gateway.db")
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS workspace_docs (
                    doc_id TEXT NOT NULL,
                    workspace_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    chunks INTEGER NOT NULL,
                    sha256 TEXT NOT NULL,
                    ingested_at REAL NOT NULL,
                    PRIMARY KEY (workspace_id, doc_id)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS request_traces (
                    trace_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    query TEXT NOT NULL,
                    routed_engine TEXT NOT NULL,
                    router_confidence REAL NOT NULL,
                    firewall_blocked_chunks INTEGER NOT NULL,
                    contradictions_resolved INTEGER NOT NULL,
                    is_grounded INTEGER NOT NULL,
                    llm_provider TEXT NOT NULL,
                    llm_model TEXT NOT NULL,
                    total_tokens INTEGER NOT NULL,
                    estimated_cost_usd REAL NOT NULL,
                    latency_ms REAL NOT NULL,
                    created_at REAL NOT NULL
                )
                """
            )
            conn.commit()

    def record_document(self, workspace_id: str, doc_id: str, filename: str, chunks: int, sha256: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO workspace_docs (doc_id, workspace_id, filename, chunks, sha256, ingested_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(workspace_id, doc_id) DO UPDATE SET
                    chunks = excluded.chunks,
                    sha256 = excluded.sha256,
                    ingested_at = excluded.ingested_at
                """,
                (doc_id, workspace_id, filename, int(chunks), sha256, time.time()),
            )
            conn.commit()

    def list_documents(self, workspace_id: str) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT doc_id, workspace_id, filename, chunks, sha256, ingested_at FROM workspace_docs WHERE workspace_id = ? ORDER BY ingested_at DESC",
                (workspace_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def record_trace(
        self,
        workspace_id: str,
        query: str,
        routed_engine: str,
        router_confidence: float,
        firewall_blocked_chunks: int,
        contradictions_resolved: int,
        is_grounded: bool,
        llm_trace: Dict[str, Any],
        latency_ms: float,
    ) -> str:
        tid = llm_trace.get("trace_id") or uuid.uuid4().hex[:12]
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO request_traces (
                    trace_id, workspace_id, query, routed_engine, router_confidence,
                    firewall_blocked_chunks, contradictions_resolved, is_grounded,
                    llm_provider, llm_model, total_tokens, estimated_cost_usd, latency_ms, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tid,
                    workspace_id,
                    query[:300],
                    routed_engine,
                    float(router_confidence),
                    int(firewall_blocked_chunks),
                    int(contradictions_resolved),
                    int(is_grounded),
                    str(llm_trace.get("provider", "offline")),
                    str(llm_trace.get("model", "deterministic-fallback")),
                    int(llm_trace.get("total_tokens", 0)),
                    float(llm_trace.get("estimated_cost_usd", 0.0)),
                    float(latency_ms),
                    time.time(),
                ),
            )
            conn.commit()
        return tid

    def get_summary(self, workspace_id: Optional[str] = None, limit: int = 25) -> Dict[str, Any]:
        with self._connect() as conn:
            where = "WHERE workspace_id = ?" if workspace_id else ""
            params: tuple = (workspace_id,) if workspace_id else ()
            agg = conn.execute(
                f"""
                SELECT
                    COUNT(*) AS total_requests,
                    COALESCE(AVG(latency_ms), 0.0) AS avg_latency_ms,
                    COALESCE(SUM(total_tokens), 0) AS total_tokens,
                    COALESCE(SUM(estimated_cost_usd), 0.0) AS total_cost_usd,
                    COALESCE(SUM(firewall_blocked_chunks), 0) AS total_blocked_attacks,
                    COALESCE(SUM(contradictions_resolved), 0) AS total_contradictions,
                    COALESCE(AVG(is_grounded), 0.0) AS grounding_rate
                FROM request_traces {where}
                """,
                params,
            ).fetchone()
            recent = conn.execute(
                f"SELECT * FROM request_traces {where} ORDER BY created_at DESC LIMIT ?",
                params + (limit,),
            ).fetchall()
            return {
                "metrics": {
                    "total_requests": int(agg["total_requests"]),
                    "avg_latency_ms": round(float(agg["avg_latency_ms"]), 2),
                    "total_tokens": int(agg["total_tokens"]),
                    "total_cost_usd": round(float(agg["total_cost_usd"]), 6),
                    "total_blocked_attacks": int(agg["total_blocked_attacks"]),
                    "total_contradictions": int(agg["total_contradictions"]),
                    "grounding_rate_pct": round(float(agg["grounding_rate"]) * 100.0, 2),
                },
                "recent_traces": [dict(r) for r in recent],
            }


telemetry_store = TelemetryStore()
