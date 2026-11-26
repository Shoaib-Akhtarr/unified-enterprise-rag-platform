from typing import Optional
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.router import unified_router
from app.telemetry import telemetry_store

app = FastAPI(
    title="FDE Enterprise AI Control Plane (Unified RAG & Red-Team Gateway)",
    version="3.0.0",
    description="Multi-Tenant Workspace Ingestion, ML Intent Routing, Claim-Diff Synthesis, and Adversarial Firewall Telemetry.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class UnifiedQuery(BaseModel):
    query: str
    workspace_id: str = "default"
    simulate_attack: bool = False


@app.get("/health")
def health():
    return {"status": "healthy", **unified_router.get_topology()}


@app.post("/api/v1/workspaces/{workspace_id}/ingest")
async def ingest_workspace_doc(workspace_id: str, file: UploadFile = File(...)):
    raw = await file.read()
    return unified_router.ingest_document(workspace_id, file.filename, raw)


@app.get("/api/v1/workspaces/{workspace_id}/documents")
def list_workspace_docs(workspace_id: str):
    return {"workspace_id": workspace_id, "documents": telemetry_store.list_documents(workspace_id)}


@app.post("/api/v1/unified/query")
def query_unified(req: UnifiedQuery):
    return unified_router.route_and_execute(
        query=req.query,
        workspace_id=req.workspace_id,
        simulate_attack=req.simulate_attack,
    )


@app.get("/api/v1/telemetry")
def get_telemetry(workspace_id: Optional[str] = None, limit: int = 25):
    return telemetry_store.get_summary(workspace_id=workspace_id, limit=limit)
