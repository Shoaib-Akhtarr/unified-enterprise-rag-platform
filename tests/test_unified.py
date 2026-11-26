from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert len(r.json()["engines_online"]) == 4

def test_adaptive_routing_all_4_engines():
    # 1. Legal CUAD
    r1 = client.post("/api/v1/unified/query", json={"query": "What is the aggregate liability cap and Delaware governing law?"})
    assert r1.status_code == 200
    assert r1.json()["routed_engine"] == "LEGAL_CUAD"

    # 2. FinQA Table
    r2 = client.post("/api/v1/unified/query", json={"query": "What was Data Center revenue in FY2026 and YoY growth from FY2025?"})
    assert r2.status_code == 200
    assert r2.json()["routed_engine"] == "FINQA_TABLE"
    assert r2.json()["result"]["computed_yoy_growth_pct"] == 46.2

    # 3. GraphRAG SEC 10-K
    r3 = client.post("/api/v1/unified/query", json={"query": "How does Carl Zeiss SMT affect Microsoft Azure?"})
    assert r3.status_code == 200
    assert r3.json()["routed_engine"] == "GRAPH_SEC_10K"
    assert "Microsoft Azure" in r3.json()["result"]["nodes_reached"]

    # 4. CRAG MultiHop
    r4 = client.post("/api/v1/unified/query", json={"query": "Who chairs the HSM encryption quorum for BioNova VALOR-2?"})
    assert r4.status_code == 200
    assert r4.json()["routed_engine"] == "CRAG_MULTIHOP"
    assert r4.json()["result"]["is_grounded"] is True
