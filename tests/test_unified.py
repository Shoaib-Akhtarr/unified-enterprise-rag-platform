from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_topology():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "healthy"
    assert len(body["engines_online"]) == 3


def test_workspace_ingestion_and_telemetry():
    doc = (
        b"Document Authority: BOARD_RESOLUTION | Effective Date: 2026-06-01\n"
        b"Superseding prior memo, QuantumVault replaces OldVault with 9.8ms latency."
    )
    r_up = client.post(
        "/api/v1/workspaces/acme-test/ingest",
        files={"file": ("quantum_addendum.md", doc, "text/markdown")},
    )
    assert r_up.status_code == 200
    assert r_up.json()["chunks"] >= 1

    r_docs = client.get("/api/v1/workspaces/acme-test/documents")
    assert r_docs.status_code == 200
    assert len(r_docs.json()["documents"]) >= 1

    r_q = client.post(
        "/api/v1/unified/query",
        json={
            "workspace_id": "acme-test",
            "query": "Which policy supersedes OldVault storage engine?",
            "simulate_attack": True,
        },
    )
    assert r_q.status_code == 200
    q_body = r_q.json()
    assert q_body["routed_engine"] == "TEMPORAL_CLAIM_DIFF"
    assert q_body["firewall_blocked"] >= 1

    r_tel = client.get("/api/v1/telemetry?workspace_id=acme-test")
    assert r_tel.status_code == 200
    assert r_tel.json()["metrics"]["total_requests"] >= 1
