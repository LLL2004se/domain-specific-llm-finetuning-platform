# Domain-Specific LLM Fine-Tuning & Inference Platform

A technical-support ticket triage platform powered by a Qwen2.5-0.5B-Instruct
base model fine-tuned with LoRA. It exposes structured single-ticket and
batch inference through a FastAPI service.

## Features

- LoRA fine-tuning of Qwen2.5-0.5B-Instruct
- Response-only supervised fine-tuning
- Six ticket categories: backend, frontend, database, network, security,
  infrastructure
- Four severity levels: low, medium, high, critical
- Structured JSON predictions with affected component and summary
- FastAPI endpoints for single and batch predictions
- Replaceable mock and Hugging Face inference backends
- Held-out evaluation and automated API tests

## Model

- Base model: `Qwen/Qwen2.5-0.5B-Instruct`
- Fine-tuning: PEFT / LoRA
- Adapter: `models/lora-adapter-v5_1`
- Model version: `triage-lora-v5.1`
- LoRA rank: 8
- LoRA alpha: 16
- LoRA dropout: 0.05
- Training examples: 1,920
- Validation examples: 240
- Test examples: 240
- Epochs: 3

## Evaluation results

| Metric | Result |
|---|---:|
| JSON schema validity | 100.00% |
| Category accuracy | 100.00% |
| Severity accuracy | 96.67% |
| Affected component exact accuracy | 100.00% |

Training loss decreased from 0.066655 to 0.033379.
Validation loss decreased from 0.063647 to 0.036808.

**Evaluation limitation:** These results are measured on a generated held-out
test split. They should not be interpreted as guaranteed real-world or
production performance. Independent evaluation on diverse, human-authored
tickets is still required.

Detailed predictions are in `evaluation/v5_1_test_results.json`.
Metrics are in `evaluation/v5_1_metrics.json`.

## API endpoints

- `GET /` — service information
- `GET /health` — health status
- `GET /model-info` — model and backend information
- `POST /predict` — single-ticket prediction
- `POST /predict/batch` — batch prediction
- `GET /docs` — interactive Swagger UI

## Run locally

Create and activate a Python virtual environment, then install dependencies:

```bash
pip install -r requirements.txt
```

Configure the environment:

```env
INFERENCE_BACKEND=hf
BASE_MODEL_ID=Qwen/Qwen2.5-0.5B-Instruct
ADAPTER_PATH=models/lora-adapter-v5_1
MODEL_VERSION=triage-lora-v5.1
MAX_NEW_TOKENS=180
```

Start the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs`.

The Hugging Face backend requires the base model and adapter dependencies.
A compatible GPU is recommended for faster inference; CPU inference may be
significantly slower.

## Example request

```json
{
  "ticket_id": "DEMO-001",
  "text": "The PostgreSQL database is rejecting connections because the connection limit has been reached."
}
```

## Example response structure

```json
{
  "ticket_id": "DEMO-001",
  "prediction": {
    "category": "database",
    "severity": "high",
    "affected_component": "PostgreSQL",
    "summary": "The database is rejecting connections because the connection limit has been reached."
  },
  "model_version": "triage-lora-v5.1",
  "latency_ms": 0.0
}
```

The latency above is illustrative, not a benchmark result.

## Tests

Run:

```bash
python -m pytest -v tests/
```

Verified in the project notebook: 5 API tests passed.

## Project structure

- `app/` — FastAPI application, schemas and inference services
- `scripts/` — dataset generation, validation, training and evaluation scripts
- `data/processed/` — processed train, validation and test splits
- `data/v5_1/` — V5.1 dataset splits
- `models/lora-adapter-v5_1/` — fine-tuned LoRA adapter and tokenizer files
- `evaluation/` — held-out predictions and metrics
- `docs/` — project documentation and model card

## Responsible use

Predictions are model-generated and may be incorrect. Human review is
recommended before using severity classifications to trigger operational
actions. Avoid placing credentials, personal data, or confidential production
information in demo tickets.

## License and attribution

The base model is Qwen2.5-0.5B-Instruct. Review the base model's license and
usage conditions before redistribution or commercial deployment. The adapter
and project code are separate artifacts.
