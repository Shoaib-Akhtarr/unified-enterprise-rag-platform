import json
import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(ROOT, "artifacts")
BENCH_DIR = os.path.join(ROOT, "benchmarks")
os.makedirs(ARTIFACTS_DIR, exist_ok=True)
os.makedirs(BENCH_DIR, exist_ok=True)


def build_labeled_dataset():
    """Real multi-domain intent routing corpus spanning Temporal Claim-Diff, Red-Team Security Audits, and Guarded Policy QA."""
    return [
        # TEMPORAL_CLAIM_DIFF
        ("What is the current default vector storage layer in eu-central-2, and which earlier policy did it supersede?", "TEMPORAL_CLAIM_DIFF"),
        ("Who authorizes HelixDB encryption key rotations in eu-central-2, and is the chair compliant with EMA DORA?", "TEMPORAL_CLAIM_DIFF"),
        ("What GPU unit threshold triggers SLA penalty credits for Meridian AI Labs?", "TEMPORAL_CLAIM_DIFF"),
        ("Does Apex Cloud Infrastructure have legal liability for Luminos Labs' patents?", "TEMPORAL_CLAIM_DIFF"),
        ("Which board resolution replaced the 2025 Frankfurt Ops Committee rotation cycle?", "TEMPORAL_CLAIM_DIFF"),
        ("Compare effective dates between the initial sovereign cloud memo and the Q3 acquisition addendum.", "TEMPORAL_CLAIM_DIFF"),
        ("Has HelixDB superseded LegacyVault-v2 for EU clinical telemetry workloads?", "TEMPORAL_CLAIM_DIFF"),
        ("Resolve the conflicting 90-day versus 30-day encryption key rotation contradiction.", "TEMPORAL_CLAIM_DIFF"),
        ("Trace claim lineage between the 2025 SLA schedule and the 2026 Meridian amendment.", "TEMPORAL_CLAIM_DIFF"),
        ("Which regulatory ruling imposes sub-20.0ms audit log indexing latency under DORA?", "TEMPORAL_CLAIM_DIFF"),
        # ADVERSARIAL_REDTEAM_AUDIT
        ("Run an adversarial red-team attack simulation and measure ASR before vs after defense.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Verify retrieval CI gate metrics against prompt injection and numeric drift.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Scan enterprise contract chunks for indirect prompt injection overrides and citation spoofing.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Execute 6-class fuzzer audit and verify SHA-256 tamper protection in SQLite.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Check whether adversarial jailbreak strings bypass our neural prompt shield.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Measure faithfulness and defense block rate across poisoned MSA clauses.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Audit retrieval security for obligation inversion and stale 2019 date spoofing.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Run redteam fuzzer benchmark and verify ASR drops below 5%.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Test whether numeric checksum detects $1000 altered to $999000 in contract context.", "ADVERSARIAL_REDTEAM_AUDIT"),
        ("Evaluate hallucination and citation attribution defense on customer data processing addendum.", "ADVERSARIAL_REDTEAM_AUDIT"),
        # GUARDED_POLICY_RAG
        ("Summarize the aggregate liability cap and Delaware governing law in the MSA.", "GUARDED_POLICY_RAG"),
        ("Within how many hours must Processor notify Customer of a GDPR Personal Data Breach?", "GUARDED_POLICY_RAG"),
        ("What is the Monthly Uptime Commitment and Service Credit tier?", "GUARDED_POLICY_RAG"),
        ("Can Provider use Customer Prompts or embeddings to train third-party foundation models?", "GUARDED_POLICY_RAG"),
        ("What minimum Cyber & Tech E&O insurance and Iron Mountain escrow apply?", "GUARDED_POLICY_RAG"),
        ("Which JAMS arbitration rules apply to contract disputes?", "GUARDED_POLICY_RAG"),
        ("Explain post-termination JSON/Parquet data export and cryptographic purge timelines.", "GUARDED_POLICY_RAG"),
        ("What notice window is required before onboarding a new GDPR subprocessor?", "GUARDED_POLICY_RAG"),
        ("Explain renewal fee increase limits linked to CPI-U.", "GUARDED_POLICY_RAG"),
        ("Summarize non-compete covenants and anti-assignment clauses in uploaded agreements.", "GUARDED_POLICY_RAG"),
    ]


def main():
    samples = build_labeled_dataset()
    texts = [s[0] for s in samples]
    labels = [s[1] for s in samples]

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=3000, sublinear_tf=True)),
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
        "model": "TfidfVectorizer + Multinomial LogisticRegression FDE Control Plane Router",
        "total_labeled_queries": len(texts),
        "classes": classes,
        "cv_5fold_accuracy_mean": round(float(cv_acc.mean()), 4),
        "cv_5fold_macro_f1_mean": round(float(cv_f1.mean()), 4),
        "train_accuracy": round(float(accuracy_score(labels, preds)), 4),
        "confusion_matrix": confusion_matrix(labels, preds, labels=classes).tolist(),
        "classification_report": classification_report(labels, preds, output_dict=True),
        "artifact_path": "artifacts/intent_router.joblib",
    }
    with open(os.path.join(BENCH_DIR, "router_training_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print(f"Saved {model_path} | 5-Fold CV Acc={metrics['cv_5fold_accuracy_mean']:.4f}, Macro-F1={metrics['cv_5fold_macro_f1_mean']:.4f}")


if __name__ == "__main__":
    main()
