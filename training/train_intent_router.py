import json
import os
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESKTOP = os.path.dirname(ROOT)
ARTIFACTS_DIR = os.path.join(ROOT, "artifacts")
BENCH_DIR = os.path.join(ROOT, "benchmarks")
os.makedirs(ARTIFACTS_DIR, exist_ok=True)
os.makedirs(BENCH_DIR, exist_ok=True)


def build_labeled_dataset():
    samples = []

    # 1. LEGAL_CUAD from CUAD eval_dataset + contract titles
    cuad_path = os.path.join(DESKTOP, "rag-evaluation-benchmark-harness", "data", "cuad_legal_corpus.json")
    with open(cuad_path, "r", encoding="utf-8") as f:
        cuad = json.load(f)
    for e in cuad["eval_dataset"]:
        samples.append((e["query"], "LEGAL_CUAD"))
    for c in cuad["contracts"][:8]:
        samples.append((f"Explain {c['clause_category']} in {c['title']}", "LEGAL_CUAD"))

    # 2. FINQA_TABLE from FinQA benchmark_queries + table titles
    finqa_path = os.path.join(DESKTOP, "multimodal-document-vision-rag", "data", "finqa_tables_corpus.json")
    with open(finqa_path, "r", encoding="utf-8") as f:
        finqa = json.load(f)
    for q in finqa["benchmark_queries"]:
        samples.append((q["query"], "FINQA_TABLE"))
    for d in finqa["documents"]:
        samples.append((f"Show financial table metrics for {d['title']}", "FINQA_TABLE"))

    # 3. GRAPH_SEC_10K from SEC 10-K entities, filings & systemic questions
    graph_path = os.path.join(DESKTOP, "enterprise-graph-rag", "data", "sec_10k_corpus.json")
    with open(graph_path, "r", encoding="utf-8") as f:
        graph = json.load(f)
    for f_doc in graph["filings"]:
        samples.append((f"Trace SEC 10-K supply chain dependencies for {f_doc['company']}", "GRAPH_SEC_10K"))
    for comm in graph["communities"]:
        samples.append((f"Global systemic chokepoint analysis: {comm['title']}", "GRAPH_SEC_10K"))
    samples.extend([
        ("How does Carl Zeiss SMT affect Microsoft Azure?", "GRAPH_SEC_10K"),
        ("Which companies depend on TSMC and ASML EUV lithography?", "GRAPH_SEC_10K"),
        ("Map the supply chain from Synopsys Inc. to NVIDIA Corporation", "GRAPH_SEC_10K"),
        ("What is the global systemic semiconductor chokepoint?", "GRAPH_SEC_10K"),
    ])

    # 4. CRAG_MULTIHOP from MultiHop-RAG queries + doc titles
    crag_path = os.path.join(DESKTOP, "corrective-rag-agent", "data", "multihop_corpus.json")
    with open(crag_path, "r", encoding="utf-8") as f:
        crag = json.load(f)
    for q in crag["benchmark_queries"]:
        samples.append((q["query"], "CRAG_MULTIHOP"))
    for d in crag["documents"][:16]:
        if "DISTRACTOR" not in d["title"]:
            samples.append((f"Verify multi-hop facts about {d['title']}", "CRAG_MULTIHOP"))

    return samples


def main():
    samples = build_labeled_dataset()
    texts = [s[0] for s in samples]
    labels = [s[1] for s in samples]

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=4000, sublinear_tf=True)),
        ("clf", LogisticRegression(C=3.0, max_iter=1000, random_state=42)),
    ])

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_acc = cross_val_score(pipeline, texts, labels, cv=cv, scoring="accuracy")
    cv_f1 = cross_val_score(pipeline, texts, labels, cv=cv, scoring="f1_macro")

    pipeline.fit(texts, labels)
    preds = pipeline.predict(texts)

    model_path = os.path.join(ARTIFACTS_DIR, "intent_router.joblib")
    joblib.dump(pipeline, model_path)

    classes = sorted(list(set(labels)))
    metrics = {
        "model": "TfidfVectorizer + Multinomial LogisticRegression",
        "total_labeled_queries": len(texts),
        "classes": classes,
        "cv_5fold_accuracy_mean": round(float(cv_acc.mean()), 4),
        "cv_5fold_macro_f1_mean": round(float(cv_f1.mean()), 4),
        "train_accuracy": round(float(accuracy_score(labels, preds)), 4),
        "train_macro_f1": round(float(f1_score(labels, preds, average="macro")), 4),
        "confusion_matrix": confusion_matrix(labels, preds, labels=classes).tolist(),
        "classification_report": classification_report(labels, preds, output_dict=True),
        "artifact_path": "artifacts/intent_router.joblib",
    }
    with open(os.path.join(BENCH_DIR, "router_training_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Saved {model_path} | 5-Fold CV Acc={metrics['cv_5fold_accuracy_mean']:.4f}, Macro-F1={metrics['cv_5fold_macro_f1_mean']:.4f}")


if __name__ == "__main__":
    main()
