from functools import lru_cache
from app.config import INFERENCE_BACKEND
from app.services.mock_model import classify_ticket

@lru_cache(maxsize=1)
def get_hf_model():
    from app.services.model import HuggingFaceTriageModel
    return HuggingFaceTriageModel()

def predict(text: str):
    if INFERENCE_BACKEND == "mock":
        return classify_ticket(text)
    if INFERENCE_BACKEND == "hf":
        return get_hf_model().predict(text)
    raise RuntimeError("INFERENCE_BACKEND must be 'mock' or 'hf'")
