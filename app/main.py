import time
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, HTTPException
from app.config import MODEL_VERSION, INFERENCE_BACKEND, BASE_MODEL_ID
from app.schemas import PredictRequest, PredictResponse, BatchPredictRequest
from app.services.predictor import predict

app = FastAPI(
    title="Domain-Specific LLM Fine-Tuning & Inference Platform",
    version="1.0.0",
    description="Technical support ticket triage with a replaceable model backend."
)

app.mount(
    "/app",
    StaticFiles(
        directory="app/static",
        html=True
    ),
    name="frontend"
)

@app.get("/")
def root():
    return {"service": app.title, "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok", "backend": INFERENCE_BACKEND}

@app.get("/model-info")
def model_info():
    return {
        "backend": INFERENCE_BACKEND,
        "base_model": BASE_MODEL_ID,
        "model_version": MODEL_VERSION
    }

def run_one(item: PredictRequest):
    started = time.perf_counter()
    try:
        result = predict(item.text)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Inference failed: {type(exc).__name__}: {exc}")
    latency = (time.perf_counter() - started) * 1000
    return PredictResponse(
        ticket_id=item.ticket_id, prediction=result,
        model_version=MODEL_VERSION, latency_ms=round(latency, 2)
    )

@app.post("/predict", response_model=PredictResponse)
def predict_ticket(request: PredictRequest):
    return run_one(request)

@app.post("/predict/batch", response_model=list[PredictResponse])
def predict_batch(request: BatchPredictRequest):
    return [run_one(item) for item in request.items]
