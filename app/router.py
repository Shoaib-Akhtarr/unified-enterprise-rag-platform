import sys
import os
import time
import joblib
import importlib.util
from typing import Dict, Any

DESKTOP = r"C:\Users\mshoa\OneDrive\Desktop"

def _load_module(module_name: str, file_path: str, project_root: str):
    """Loads a sibling engine module cleanly without 'app' package namespace collisions."""
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

# Load specialized engines
_crag_store_mod = _load_module(
    "crag_store",
    os.path.join(DESKTOP, "corrective-rag-agent", "app", "retrieval", "store.py"),
    os.path.join(DESKTOP, "corrective-rag-agent")
)
# Register under expected import name for crag_workflow
sys.modules["app.retrieval"] = type(sys)("app.retrieval")
sys.modules["app.retrieval.store"] = _crag_store_mod

_crag_wf_mod = _load_module(
    "crag_wf",
    os.path.join(DESKTOP, "corrective-rag-agent", "app", "graph", "crag_workflow.py"),
    os.path.join(DESKTOP, "corrective-rag-agent")
)
_graph_mod = _load_module(
    "graph_rag",
    os.path.join(DESKTOP, "enterprise-graph-rag", "app", "graph", "knowledge_graph.py"),
    os.path.join(DESKTOP, "enterprise-graph-rag")
)
_vision_mod = _load_module(
    "vision_rag",
    os.path.join(DESKTOP, "multimodal-document-vision-rag", "app", "vision", "layout_parser.py"),
    os.path.join(DESKTOP, "multimodal-document-vision-rag")
)
_eval_mod = _load_module(
    "eval_rag",
    os.path.join(DESKTOP, "rag-evaluation-benchmark-harness", "app", "eval", "metrics.py"),
    os.path.join(DESKTOP, "rag-evaluation-benchmark-harness")
)

class UnifiedAdaptiveRouter:
    """
    Master Adaptive RAG Router orchestrating all 4 specialized engines:
      1. Corrective RAG (MultiHop-RAG)
      2. Enterprise GraphRAG (SEC 10-K)
      3. Multimodal Vision Table RAG (FinQA)
      4. Legal Contract Retrieval & Eval (Stanford CUAD)
    """
    def __init__(self):
        self.crag = _crag_wf_mod.CorrectiveRAGAgent()
        self.graph_rag = _graph_mod.EnterpriseGraphRAG(
            os.path.join(DESKTOP, "enterprise-graph-rag", "data", "sec_10k_corpus.json")
        )
        self.vision_rag = _vision_mod.LayoutVisionParser(
            os.path.join(DESKTOP, "multimodal-document-vision-rag", "data", "finqa_tables_corpus.json")
        )
        self.cuad_harness = _eval_mod.RAGEvaluationHarness(
            os.path.join(DESKTOP, "rag-evaluation-benchmark-harness", "data", "cuad_legal_corpus.json")
        )
        router_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "artifacts",
            "intent_router.joblib",
        )
        self.ml_router = joblib.load(router_path) if os.path.exists(router_path) else None

    def classify_intent(self, query: str) -> str:
        if self.ml_router is not None:
            probs = self.ml_router.predict_proba([query])[0]
            best_idx = int(probs.argmax())
            if float(probs[best_idx]) >= 0.45:
                return str(self.ml_router.classes_[best_idx])
        q = query.lower()
        if any(w in q for w in ["liability", "non-compete", "delaware", "termination", "assign", "msa", "agreement", "clause"]):
            return "LEGAL_CUAD"
        if any(w in q for w in ["yoy", "revenue", "gross margin", "fy2025", "fy2026", "table", "q4_2025", "automotive"]):
            return "FINQA_TABLE"
        if any(w in q for w in ["tsmc", "asml", "zeiss", "nvidia", "microsoft", "apple", "supply chain", "10-k", "chokepoint"]):
            return "GRAPH_SEC_10K"
        return "CRAG_MULTIHOP"

    def route_and_execute(self, query: str) -> Dict[str, Any]:
        start = time.perf_counter()
        route = self.classify_intent(query)

        if route == "LEGAL_CUAD":
            docs = self.cuad_harness.retrieve_top_k(query, k=2)
            answer = self.cuad_harness.generate_grounded_answer(docs)
            payload = {"matched_docs": [d["doc_id"] for d in docs], "answer": answer}
        elif route == "FINQA_TABLE":
            payload = self.vision_rag.query_table(query)
        elif route == "GRAPH_SEC_10K":
            if "global" in query.lower() or "systemic" in query.lower() or "all" in query.lower():
                payload = self.graph_rag.global_search(query)
            else:
                payload = self.graph_rag.local_search(query, max_hops=4)
        else:
            payload = self.crag.run(query)

        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        return {
            "routed_engine": route,
            "latency_ms": latency_ms,
            "result": payload
        }

unified_router = UnifiedAdaptiveRouter()
