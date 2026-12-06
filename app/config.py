import os
from dotenv import load_dotenv

load_dotenv()

INFERENCE_BACKEND = os.getenv("INFERENCE_BACKEND", "hf").lower()
BASE_MODEL_ID = os.getenv("BASE_MODEL_ID", "Qwen/Qwen2.5-0.5B-Instruct")
ADAPTER_PATH = os.getenv("ADAPTER_PATH", "models/lora-adapter-v5_1")
MODEL_VERSION = os.getenv("MODEL_VERSION", "triage-lora-v5.1")
MAX_NEW_TOKENS = int(os.getenv("MAX_NEW_TOKENS", "180"))
