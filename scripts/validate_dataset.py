import json
from pathlib import Path
from collections import Counter

REQUIRED = {"id", "text", "category", "severity", "affected_component", "summary"}
CATEGORIES = {"backend", "frontend", "database", "network", "security", "infrastructure"}
SEVERITIES = {"low", "medium", "high", "critical"}

def main():
    root = Path("data/processed")
    all_ids, all_texts = set(), set()
    for split in ("train", "dev", "test"):
        path = root / f"{split}.jsonl"
        if not path.exists():
            raise SystemExit(f"Missing {path}; run generate_dataset.py first")
        rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
        if not rows:
            raise SystemExit(f"{split} split is empty")
        cats, sevs = Counter(), Counter()
        for row in rows:
            missing = REQUIRED - row.keys()
            if missing:
                raise SystemExit(f"{split}: missing fields {missing}")
            if row["category"] not in CATEGORIES or row["severity"] not in SEVERITIES:
                raise SystemExit(f"{split}: invalid label in {row['id']}")
            if row["id"] in all_ids:
                raise SystemExit(f"Duplicate ID across splits: {row['id']}")
            norm = " ".join(row["text"].lower().split())
            if norm in all_texts:
                raise SystemExit(f"Duplicate text across splits: {row['id']}")
            all_ids.add(row["id"]); all_texts.add(norm)
            cats[row["category"]] += 1; sevs[row["severity"]] += 1
        print(f"{split}: {len(rows)} records | categories={dict(cats)} | severity={dict(sevs)}")
    print(f"VALID: {len(all_ids)} unique records")

if __name__ == "__main__":
    main()
