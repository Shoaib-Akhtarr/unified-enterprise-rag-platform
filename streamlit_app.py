import os
import sys
import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.router import unified_router

st.set_page_config(page_title="Unified Enterprise RAG Platform", page_icon="🚀", layout="wide")
st.title("🚀 Unified Adaptive Enterprise RAG Platform")
st.caption("Intelligent Intent Routing across Corrective RAG, GraphRAG, Multimodal Vision Table RAG & CUAD Legal Eval")

with st.sidebar:
    st.header("Connected RAG Engines")
    st.success("1. CRAG Multi-Hop (50 docs)")
    st.success("2. GraphRAG SEC 10-K (15 filings, 55 triples)")
    st.success("3. Vision Table FinQA (12 tables)")
    st.success("4. CUAD Legal Harness (22 clauses)")

presets = {
    "Legal (CUAD)": "What is the aggregate liability cap and Delaware governing law?",
    "Financial Table (FinQA)": "What was Data Center revenue in FY2026 and YoY growth from FY2025?",
    "Supply Chain Graph (SEC 10-K)": "How does Carl Zeiss SMT affect Microsoft Azure?",
    "Global Graph (SEC 10-K)": "What are the global systemic semiconductor chokepoints?",
    "Multi-Hop Adversarial (CRAG)": "Who chairs the HSM encryption quorum for BioNova VALOR-2?",
}

cols = st.columns(len(presets))
if "query_text" not in st.session_state:
    st.session_state["query_text"] = presets["Financial Table (FinQA)"]

for idx, (label, q_val) in enumerate(presets.items()):
    if cols[idx].button(label, use_container_width=True):
        st.session_state["query_text"] = q_val

query = st.text_area("Enter your enterprise query:", value=st.session_state["query_text"], height=80)

if st.button("Route & Execute", type="primary"):
    response = unified_router.route_and_execute(query)
    c1, c2 = st.columns(2)
    c1.metric("Routed Engine", response["routed_engine"])
    c2.metric("End-to-End Latency", f"{response['latency_ms']} ms")

    result = response["result"]
    engine = response["routed_engine"]

    if engine == "FINQA_TABLE":
        st.subheader(f"Table: {result.get('doc_id')} (Page {result.get('page')})")
        st.metric("Matched Row", result.get("matched_row_label"))
        if result.get("computed_yoy_growth_pct") is not None:
            st.metric("Deterministic YoY Growth", f"{result['computed_yoy_growth_pct']}%")
        st.json(result.get("extracted_cells", {}))
    elif engine == "GRAPH_SEC_10K":
        if "nodes_reached" in result:
            st.subheader("Local Graph Traversal")
            st.write("Nodes Reached:", ", ".join(result["nodes_reached"]))
            if result.get("edges"):
                st.dataframe(pd.DataFrame(result["edges"]), use_container_width=True)
        else:
            st.subheader("Global Community Synthesis")
            st.info(result.get("synthesized_insight", ""))
    elif engine == "LEGAL_CUAD":
        st.subheader("Matched Legal Clauses: " + ", ".join(result.get("matched_docs", [])))
        st.info(result.get("answer", ""))
    else:
        st.subheader("Corrective RAG Synthesis")
        st.markdown(result.get("draft_answer", ""))
        st.caption(f"Distractors Rejected: {result.get('rejected_distractors', [])}")

    with st.expander("Raw JSON Response"):
        st.json(response)
