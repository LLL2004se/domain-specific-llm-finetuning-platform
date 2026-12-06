
# Domain-Specific LLM Fine-Tuning & Inference Platform

A domain-specific AI platform for classifying technical support incidents using a fine-tuned Qwen2.5-0.5B-Instruct model with Parameter-Efficient Fine-Tuning (PEFT) and LoRA.

The platform includes a structured incident triage API, single-ticket and batch prediction endpoints, an interactive web dashboard, held-out model evaluation, and a replaceable inference backend.

## Live Demo

- **Frontend:** https://domain-specific-llm-finetuning-platform.onrender.com/app
- **API Documentation:** https://domain-specific-llm-finetuning-platform.onrender.com/docs
- **Health Check:** https://domain-specific-llm-finetuning-platform.onrender.com/health
- **Model Information:** https://domain-specific-llm-finetuning-platform.onrender.com/model-info

> **Deployment limitation:** The public Render deployment currently uses mock inference because the free deployment's memory allocation is insufficient for loading the complete PyTorch and Qwen model stack. The fine-tuned LoRA adapter is included in this repository and was evaluated separately. The live demo must not be interpreted as serving the fine-tuned model.

## Features

- Domain-specific fine-tuning of Qwen2.5-0.5B-Instruct.
- PEFT LoRA adapter training.
- Response-only supervised fine-tuning.
- Structured incident classification.
- Six technical incident categories.
- Four severity levels.
- Affected-component identification.
- Automated incident summaries.
- Single-ticket prediction API.
- Batch prediction API.
- Interactive browser-based dashboard.
- Replaceable mock and Hugging Face inference backends.
- Held-out evaluation and automated API tests.
- FastAPI and Swagger documentation.

## Architecture

```mermaid
flowchart TD
    A[Technical Support Ticket] --> B[Web Dashboard]
    B --> C[FastAPI Application]
    C --> D{Inference Backend}
    D -->|Mock| E[Mock Prediction Engine]
    D -->|Hugging Face| F[Qwen2.5 Base Model]
    F --> G[LoRA Adapter]
    E --> H[Structured Prediction]
    G --> H
    H --> I[Category]
    H --> J[Severity]
    H --> K[Affected Component]
    H --> L[Incident Summary]
    I --> M[API Response]
    J --> M
    K --> M
    L --> M
    M --> B
```

## Model Details

| Configuration | Value |
|---|---|
| Base model | Qwen/Qwen2.5-0.5B-Instruct |
| Fine-tuning method | PEFT / LoRA |
| Adapter version | triage-lora-v5.1 |
| Adapter directory | models/lora-adapter-v5_1 |
| LoRA rank | 8 |
| LoRA alpha | 16 |
| LoRA dropout | 0.05 |
| Training epochs | 3 |
| Training examples | 1,920 |
| Validation examples | 240 |
| Test examples | 240 |
| Total dataset | 2,400 |

### Classification categories

- backend
- frontend
- database
- network
- security
- infrastructure

### Severity levels

- low
- medium
- high
- critical

### Prediction structure

Each prediction contains:

- `category`
- `severity`
- `affected_component`
- `summary`

## Model Evaluation

The fine-tuned adapter was evaluated on a held-out test split containing 240 examples.

| Evaluation metric | Result |
|---|---:|
| JSON schema validity | 100.00% |
| Category accuracy | 100.00% |
| Severity accuracy | 96.67% |
| Affected component exact accuracy | 100.00% |

### Training progress

| Epoch | Training loss | Validation loss |
|---|---:|---:|
| 1 | 0.066655 | 0.063647 |
| 2 | 0.048170 | 0.049376 |
| 3 | 0.033379 | 0.036808 |

These results demonstrate performance on the generated held-out dataset. They do not establish production-level generalization. Further evaluation using diverse, independently authored real-world incidents is necessary.

Evaluation artifacts:

- `evaluation/v5_1_test_results.json`
- `evaluation/v5_1_metrics.json`

## Application Interface

The web dashboard is served by the FastAPI application at `/app`.

It supports:

1. Single-ticket analysis.
2. Batch analysis of up to 20 tickets.
3. Category and severity display.
4. Affected-component identification.
5. Prediction summaries.
6. Inference latency display.
7. Active-backend disclosure.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Service information |
| GET | `/health` | Health status |
| GET | `/model-info` | Backend and model information |
| POST | `/predict` | Single-ticket prediction |
| POST | `/predict/batch` | Batch prediction |
| GET | `/docs` | Swagger API documentation |
| GET | `/app` | Interactive frontend |

### Example request

```json
{
  "ticket_id": "DEMO-001",
  "text": "PostgreSQL database connection pool exhausted, causing payment requests to fail."
}
```

### Example response structure

```json
{
  "ticket_id": "DEMO-001",
  "prediction": {
    "category": "database",
    "severity": "high",
    "affected_component": "payment_service",
    "summary": "Database connections are exhausted and payment requests are failing."
  },
  "model_version": "triage-lora-v5.1",
  "latency_ms": 0.0
}
```

The response above illustrates the fine-tuned model's response structure. Its latency is illustrative and is not a benchmark result.

## Technology Stack

- Python
- PyTorch
- Hugging Face Transformers
- PEFT
- LoRA
- Qwen2.5-0.5B-Instruct
- FastAPI
- Pydantic
- Uvicorn
- HTML
- CSS
- JavaScript
- Pytest
- Kaggle GPU environment
- Render deployment
- Git and GitHub

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/LLL2004se/domain-specific-llm-finetuning-platform.git

cd domain-specific-llm-finetuning-platform
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows CMD:

```cmd
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the inference backend

For fine-tuned Hugging Face inference:

```env
INFERENCE_BACKEND=hf
BASE_MODEL_ID=Qwen/Qwen2.5-0.5B-Instruct
ADAPTER_PATH=models/lora-adapter-v5_1
MODEL_VERSION=triage-lora-v5.1
MAX_NEW_TOKENS=180
```

The Hugging Face backend requires compatible PyTorch, Transformers, PEFT, and model dependencies. A GPU is recommended.

For lightweight API and frontend testing, configure the mock backend:

```cmd
set INFERENCE_BACKEND=mock
```

### 5. Start the application

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 6. Open the application

- Dashboard: http://127.0.0.1:8000/app
- API documentation: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## Run Tests

```bash
python -m pytest -v tests/
```

The project API test suite was verified with 5 passing tests.

## Project Structure

```text
domain-specific-llm-finetuning-platform/
│
├── app/
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── static/
│   │   └── index.html
│   └── services/
│
├── data/
│   ├── processed/
│   └── v5_1/
│
├── models/
│   └── lora-adapter-v5_1/
│
├── evaluation/
│   ├── v5_1_test_results.json
│   └── v5_1_metrics.json
│
├── scripts/
├── tests/
├── docs/
│   └── MODEL_CARD.md
│
├── requirements.txt
├── Dockerfile
└── README.md
```

## Responsible Use and Limitations

- Model predictions may be incorrect.
- Generated evaluation data does not represent all real-world incident patterns.
- Human review is recommended before operational decisions.
- The public demo uses mock inference, not the fine-tuned Qwen model.
- Do not submit confidential production information, credentials, or personal data to the public demo.
- Review the base model license and usage conditions before redistribution or commercial deployment.

## Future Improvements

- Deploy the actual fine-tuned model on suitable inference infrastructure.
- Evaluate on independently authored real-world incident datasets.
- Add confidence calibration and uncertainty reporting.
- Add prediction monitoring and performance tracking.
- Add authentication and role-based access control.
- Introduce model versioning and deployment automation.

## Author

Lokesh Bhandari

GitHub: https://github.com/LLL2004se
