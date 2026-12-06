\
import argparse
import json
import random
import re
from pathlib import Path

CASES = {
    "backend": {
        "components": ["payment_service", "auth_service", "checkout_api", "user_service"],
        "symptoms": [
            "the API returns HTTP 500 after deployment",
            "requests fail with an unhandled exception",
            "the service returns intermittent 503 responses",
            "the endpoint rejects valid requests",
        ],
        "causes": [
            "a recent configuration change",
            "an unhandled null value",
            "an incompatible service update",
            "a missing environment variable",
        ],
    },
    "frontend": {
        "components": ["web_client", "checkout_page", "admin_dashboard", "mobile_web"],
        "symptoms": [
            "the checkout button does not respond",
            "the page renders with missing components",
            "the browser console reports a JavaScript error",
            "the interface freezes after navigation",
        ],
        "causes": [
            "a recent bundle change",
            "a client-side state regression",
            "an incompatible browser script",
            "a failed asset request",
        ],
    },
    "database": {
        "components": ["postgresql", "orders_database", "redis", "customer_store"],
        "symptoms": [
            "database queries time out",
            "connections are exhausted in the connection pool",
            "transactions fail with a deadlock",
            "writes are not persisted",
        ],
        "causes": [
            "a missing index",
            "a connection leak",
            "a long-running transaction",
            "a database configuration change",
        ],
    },
    "network": {
        "components": ["dns_resolver", "api_gateway", "network_layer", "load_balancer"],
        "symptoms": [
            "DNS lookups intermittently fail",
            "connections are refused between services",
            "TLS handshakes time out",
            "request latency increases across regions",
        ],
        "causes": [
            "a routing change",
            "an expired certificate",
            "packet loss on an upstream link",
            "an incorrect DNS record",
        ],
    },
    "security": {
        "components": ["identity_security", "auth_service", "secrets_manager", "access_gateway"],
        "symptoms": [
            "users report unauthorized access attempts",
            "a credential may have been exposed",
            "requests fail authentication unexpectedly",
            "an access policy allows an unintended role",
        ],
        "causes": [
            "an incorrect access policy",
            "a leaked test credential",
            "a token validation regression",
            "a permission configuration change",
        ],
    },
    "infrastructure": {
        "components": ["kubernetes", "worker_cluster", "container_runtime", "deployment_infrastructure"],
        "symptoms": [
            "pods repeatedly restart",
            "the service runs out of memory",
            "containers fail their readiness checks",
            "disk usage reaches the configured limit",
        ],
        "causes": [
            "a resource limit change",
            "a failing health check",
            "a node capacity issue",
            "a container image update",
        ],
    },
}

SEVERITIES = ["low", "medium", "high", "critical"]
SEVERITY_PHRASES = {
    "low": "A small number of users are affected and a workaround is available.",
    "medium": "The issue is intermittent and users can retry the operation.",
    "high": "Multiple users are affected and the main workflow is degraded.",
    "critical": "The production workflow is unavailable for all affected customers.",
}

def build_records(count: int, seed: int):
    rng = random.Random(seed)
    categories = list(CASES)
    records = []

    # Cycle through labels to keep the generated dataset reasonably balanced.
    for i in range(count):
        category = categories[i % len(categories)]
        spec = CASES[category]
        component = rng.choice(spec["components"])
        symptom = rng.choice(spec["symptoms"])
        cause = rng.choice(spec["causes"])
        severity = SEVERITIES[(i // len(categories)) % len(SEVERITIES)]
        impact = SEVERITY_PHRASES[severity]

        # Unique incident reference prevents repeated templates from becoming duplicate rows.
        incident_ref = f"INC-{i + 1:06d}"
        text = (
            f"Incident {incident_ref}. Component {component}: {symptom}. "
            f"The investigation points to {cause}. {impact}"
        )
        summary = f"{component} is experiencing an issue: {symptom}. Reported context: {cause}."
        records.append({
            "id": f"TICKET-{i + 1:05d}",
            "text": text,
            "category": category,
            "severity": severity,
            "affected_component": component,
            "summary": summary,
        })

    rng.shuffle(records)
    return records

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=1200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()

    if args.count < 60:
        raise SystemExit("--count must be at least 60 to create useful splits")

    records = build_records(args.count, args.seed)
    normalized_texts = [
        re.sub(r"\s+", " ", row["text"].lower()).strip()
        for row in records
    ]
    if len(normalized_texts) != len(set(normalized_texts)):
        raise SystemExit("Duplicate ticket text detected; refusing to write dataset")

    n = len(records)
    train_end = int(n * 0.8)
    dev_end = int(n * 0.9)
    splits = {
        "train": records[:train_end],
        "dev": records[train_end:dev_end],
        "test": records[dev_end:],
    }

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for split_name, rows in splits.items():
        with (output_dir / f"{split_name}.jsonl").open("w", encoding="utf-8") as file:
            for row in rows:
                file.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(
        f"Generated {n} records: "
        f"train={len(splits['train'])}, "
        f"dev={len(splits['dev'])}, "
        f"test={len(splits['test'])}"
    )
    print(f"Output: {output_dir.resolve()}")

if __name__ == "__main__":
    main()
