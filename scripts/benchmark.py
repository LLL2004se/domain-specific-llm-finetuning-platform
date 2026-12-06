import argparse, statistics, time
from fastapi.testclient import TestClient
from app.main import app

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--requests", type=int, default=30)
    args = p.parse_args()
    client = TestClient(app)
    samples = []
    payload = {"ticket_id": "BENCH-1", "text": "payment_service returns HTTP 500 and customers cannot complete transactions after deployment."}
    for _ in range(args.requests):
        start = time.perf_counter()
        response = client.post("/predict", json=payload)
        response.raise_for_status()
        samples.append((time.perf_counter() - start) * 1000)
    ordered = sorted(samples)
    print({
        "requests": len(samples),
        "p50_ms": round(statistics.median(ordered), 2),
        "p95_ms": round(ordered[min(len(ordered)-1, int(.95*len(ordered)))], 2)
    })

if __name__ == "__main__":
    main()
