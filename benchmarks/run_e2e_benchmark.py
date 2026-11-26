import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from app.router import unified_router


def main():
    test_cases = [
        ("What is the aggregate liability cap and Delaware governing law?", "LEGAL_CUAD"),
        ("What was Data Center revenue in FY2026 and YoY growth from FY2025?", "FINQA_TABLE"),
        ("How does Carl Zeiss SMT affect Microsoft Azure?", "GRAPH_SEC_10K"),
        ("What are the global systemic semiconductor chokepoints?", "GRAPH_SEC_10K"),
        ("Who chairs the HSM encryption quorum for BioNova VALOR-2?", "CRAG_MULTIHOP"),
    ]
    results = []
    correct = 0
    for q, expected in test_cases:
        out = unified_router.route_and_execute(q)
        ok = out["routed_engine"] == expected
        if ok:
            correct += 1
        results.append({
            "query": q,
            "expected_engine": expected,
            "routed_engine": out["routed_engine"],
            "correct": ok,
            "latency_ms": out["latency_ms"],
        })

    train_metrics = json.load(open(os.path.join(ROOT, "benchmarks", "router_training_metrics.json"), "r", encoding="utf-8"))
    report = {
        "ml_router_cv_accuracy": train_metrics["cv_5fold_accuracy_mean"],
        "ml_router_cv_macro_f1": train_metrics["cv_5fold_macro_f1_mean"],
        "e2e_routing_accuracy": round(correct / len(test_cases), 4),
        "e2e_cases": results,
    }
    with open(os.path.join(ROOT, "benchmarks", "benchmark_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    md = (
        "# Unified Enterprise RAG Platform Benchmark\n\n"
        f"- **ML Intent Router (5-Fold CV):** Accuracy = **{report['ml_router_cv_accuracy']}**, Macro-F1 = **{report['ml_router_cv_macro_f1']}**\n"
        f"- **End-to-End Routing Accuracy:** **{report['e2e_routing_accuracy'] * 100:.1f}%**\n\n"
        "| Query | Expected | Routed | Latency (ms) |\n"
        "|---|---|---|---:|\n"
        + "\n".join(f"| {r['query'][:45]}... | {r['expected_engine']} | {r['routed_engine']} | {r['latency_ms']} |" for r in results)
    )
    with open(os.path.join(ROOT, "benchmarks", "SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
