# Unified FDE Enterprise AI Control Plane Benchmark

- **ML Intent Router (5-Fold CV):** Accuracy = **0.9**, Macro-F1 = **0.8933**
- **End-to-End Routing Accuracy:** **100.0%**

| Query | Expected | Routed | Latency (ms) |
|---|---|---|---:|
| What is the current default vector storage la... | TEMPORAL_CLAIM_DIFF | TEMPORAL_CLAIM_DIFF | 139.57 |
| Who authorizes HelixDB encryption key rotatio... | TEMPORAL_CLAIM_DIFF | TEMPORAL_CLAIM_DIFF | 161.2 |
| Run an adversarial red-team attack simulation... | ADVERSARIAL_REDTEAM_AUDIT | ADVERSARIAL_REDTEAM_AUDIT | 489.7 |
| Summarize the aggregate liability cap and Del... | GUARDED_POLICY_RAG | GUARDED_POLICY_RAG | 167.84 |