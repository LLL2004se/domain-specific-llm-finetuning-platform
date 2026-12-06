import argparse
import json
import time
from pathlib import Path

from app.services.mock_model import classify_ticket
from app.config import INFERENCE_BACKEND

def macro_f1(y_true, y_pred, labels):
    scores = []
    for label in labels:
        tp = sum(a == label and b == label for a, b in zip(y_true, y_pred))
        fp = sum(a != label and b == label for a, b in zip(y_true, y_pred))
        fn = sum(a == label and b != label for a, b in zip(y_true, y_pred))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        scores.append(2 * precision * recall / (precision + recall) if precision + recall else 0.0)
    return sum(scores) / len(scores) if scores else 0.0

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/processed/test.jsonl")
    parser.add_argument("--backend", choices=["mock", "hf"], default=INFERENCE_BACKEND)
    parser.add_argument("--output", default="evaluation/results.json")
    args = parser.parse_args()

    rows = [
        json.loads(line)
        for line in Path(args.input).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if args.backend == "mock":
        predict = classify_ticket
    else:
        from app.services.model import HuggingFaceTriageModel
        predict = HuggingFaceTriageModel().predict

    true_cat, pred_cat, true_sev, pred_sev = [], [], [], []
    component_ok, valid, latencies = 0, 0, []

    for row in rows:
        started = time.perf_counter()
        try:
            output = predict(row["text"])
            latencies.append((time.perf_counter() - started) * 1000)
            payload = output.model_dump()
            valid += 1
            true_cat.append(row["category"])
            pred_cat.append(payload["category"])
            true_sev.append(row["severity"])
            pred_sev.append(payload["severity"])
            component_ok += payload["affected_component"] == row["affected_component"]
        except Exception as exc:
            print(f"Failed {row['id']}: {type(exc).__name__}: {exc}")

    sorted_latency = sorted(latencies)
    result = {
        "n": len(rows),
        "valid_predictions": valid,
        "schema_validity": valid / len(rows) if rows else 0,
        "category_macro_f1": macro_f1(
            true_cat, pred_cat,
            ["backend", "frontend", "database", "network", "security", "infrastructure"]
        ) if valid else 0,
        "severity_macro_f1": macro_f1(
            true_sev, pred_sev, ["low", "medium", "high", "critical"]
        ) if valid else 0,
        "component_exact_match": component_ok / valid if valid else 0,
        "latency_p50_ms": sorted_latency[len(sorted_latency) // 2] if sorted_latency else None,
        "latency_p95_ms": sorted_latency[min(len(sorted_latency) - 1, int(len(sorted_latency) * .95))] if sorted_latency else None,
        "summary_factuality": "Requires human review; not automatically scored.",
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
