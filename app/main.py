from fastapi import FastAPI
from pydantic import BaseModel
from app.router import unified_router

app = FastAPI(
    title="Unified Enterprise RAG Platform (Master Suite)",
    version="1.0.0",
    description="Adaptive Cross-Corpus RAG orchestrating CRAG, GraphRAG, Multimodal FinQA, and CUAD Legal Evaluation."
)

class UnifiedQuery(BaseModel):
    query: str

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "engines_online": ["CRAG_MULTIHOP", "GRAPH_SEC_10K", "FINQA_TABLE", "LEGAL_CUAD"]
    }

@app.post("/api/v1/unified/query")
def query_unified(req: UnifiedQuery):
    return unified_router.route_and_execute(req.query)
