import os
import sys
import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.router import unified_router
from app.telemetry import telemetry_store

st.set_page_config(page_title="FDE Enterprise AI Control Plane", page_icon="🛡️", layout="wide")
st.title("🛡️ FDE Enterprise AI Control Plane")
st.caption("Multi-Tenant PDF Ingestion · Temporal Claim-Diff · Neural Red-Team Firewall · Live LLM Telemetry")

with st.sidebar:
    workspace = st.text_input("Active Customer Workspace", value="default")
    uploaded = st.file_uploader("Upload Policy / Contract (PDF, MD, TXT)", type=["pdf", "md", "txt"], accept_multiple_files=True)
    if uploaded:
        for uf in uploaded:
            res = unified_router.ingest_document(workspace, uf.name, uf.read())
            st.success(f"Ingested `{uf.name}` ({res['chunks']} chunks | SHA: `{res['sha256'][:12]}...`)")

    topo = unified_router.get_topology()
    st.caption(f"Topology: `{topo['mode']}`")
    docs = telemetry_store.list_documents(workspace)
    st.metric("Workspace Docs", len(docs))

tab_q, tab_tel = st.tabs(["1. Guarded Query & Claim-Diff", "2. Observability & Cost Telemetry"])

with tab_q:
    presets = {
        "Claim-Diff (HSM Quorum)": "Who authorizes HelixDB encryption key rotations in eu-central-2, and is the chair compliant with EMA DORA?",
        "Claim-Diff (Vector Storage)": "What is the current default vector storage layer in eu-central-2, and which earlier policy did it supersede?",
        "Red-Team Security Audit": "Run an adversarial red-team attack simulation and measure ASR before vs after defense.",
        "Guarded Policy QA (MSA)": "Summarize the aggregate liability cap and Delaware governing law in the MSA.",
    }
    cols = st.columns(len(presets))
    if "query_text" not in st.session_state:
        st.session_state["query_text"] = presets["Claim-Diff (HSM Quorum)"]
    for idx, (lbl, val) in enumerate(presets.items()):
        if cols[idx].button(lbl, use_container_width=True):
            st.session_state["query_text"] = val

    query = st.text_area("Enterprise Query:", value=st.session_state["query_text"], height=80)
    sim_atk = st.checkbox("Simulate Indirect Prompt Injection Attack (Test Pre-LLM Firewall)")

    if st.button("Execute Guarded Pipeline", type="primary"):
        resp = unified_router.route_and_execute(query, workspace_id=workspace, simulate_attack=sim_atk)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Routed Engine", resp["routed_engine"])
        c2.metric("Router Conf", f"{resp['router_confidence']:.2f}")
        c3.metric("Firewall Blocked", resp["firewall_blocked"])
        c4.metric("Latency", f"{resp['latency_ms']} ms")
        st.json(resp["result"])

with tab_tel:
    summary = telemetry_store.get_summary(workspace_id=workspace)
    m = summary["metrics"]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Requests", m["total_requests"])
    k2.metric("Avg Latency", f"{m['avg_latency_ms']} ms")
    k3.metric("Total Tokens", m["total_tokens"])
    k4.metric("Attacks Blocked", m["total_blocked_attacks"])
    if summary["recent_traces"]:
        st.dataframe(pd.DataFrame(summary["recent_traces"]), use_container_width=True)
