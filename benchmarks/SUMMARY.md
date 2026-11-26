# Unified Enterprise RAG Platform Benchmark

- **ML Intent Router (5-Fold CV):** Accuracy = **0.9374**, Macro-F1 = **0.9384**
- **End-to-End Routing Accuracy:** **100.0%**

| Query | Expected | Routed | Latency (ms) |
|---|---|---|---:|
| What is the aggregate liability cap and Delaw... | LEGAL_CUAD | LEGAL_CUAD | 56.72 |
| What was Data Center revenue in FY2026 and Yo... | FINQA_TABLE | FINQA_TABLE | 3.28 |
| How does Carl Zeiss SMT affect Microsoft Azur... | GRAPH_SEC_10K | GRAPH_SEC_10K | 4.05 |
| What are the global systemic semiconductor ch... | GRAPH_SEC_10K | GRAPH_SEC_10K | 2.51 |
| Who chairs the HSM encryption quorum for BioN... | CRAG_MULTIHOP | CRAG_MULTIHOP | 76.47 |