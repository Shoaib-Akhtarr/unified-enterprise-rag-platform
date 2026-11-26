# 🚀 FDE Enterprise AI Control Plane (`unified-enterprise-rag-platform`)

[![Python 3.11](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%20%2B%20TypeScript-black.svg?logo=next.js)](frontend/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg?logo=fastapi&logoColor=white)](app/)
[![Qdrant](https://img.shields.io/badge/Vector%20Store-Qdrant-red.svg?logo=qdrant)](https://qdrant.tech/)

Full-stack **Forward-Deployed AI Control Plane** uniting **Next.js + TypeScript**, **FastAPI**, **Qdrant**, **SQLite Multi-Tenant Observability**, and **HTTP/Local Microservice Orchestration** across [`corrective-rag-agent`](https://github.com/Shoaib-Akhtarr/corrective-rag-agent) and [`rag-evaluation-benchmark-harness`](https://github.com/Shoaib-Akhtarr/rag-evaluation-benchmark-harness).

## Key Capabilities
- **Portable Microservice Topology ([`app/router.py`](app/router.py)):** Connects via HTTP (`CRAG_SERVICE_URL` / `REDTEAM_SERVICE_URL` in Docker Compose), optional relative sibling discovery, or a zero-dependency embedded Qdrant+SQLite fallback engine — zero hardcoded machine paths or legacy JSON dependencies.
- **Multi-Tenant Workspace Ingestion & Telemetry ([`app/telemetry.py`](app/telemetry.py)):** Tracks customer document SHA-256 checksums, routed engines, firewall-blocked chunks, Claim-Diff resolutions, LLM latency, token counts, and estimated inference costs in SQLite.
- **Next.js TypeScript Control Plane UI ([`frontend/`](frontend/)):** Interactive dashboard for workspace selection, PDF/Markdown ingestion, live prompt-injection firewall simulation, and trace observability.

## Verified Benchmarks (`benchmarks/SUMMARY.md`)
- **ML Intent Router (5-Fold CV):** Accuracy = **0.9000**, Macro-F1 = **0.8933**
- **End-to-End Guarded Routing Accuracy:** **100.0%** across Temporal Claim-Diff, Red-Team Audit, and Guarded Policy QA

## Quickstart
```bash
# 1. Backend + Gateway Tests
pip install -r requirements.txt
python training/train_intent_router.py
python benchmarks/run_e2e_benchmark.py
pytest -v tests/
uvicorn app.main:app --port 8000

# 2. Next.js TypeScript Frontend
cd frontend
npm install && npm run build && npm run start

# 3. Full Stack Container Orchestration
docker compose up --build
```
