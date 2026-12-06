# System Architecture — Domain-Specific LLM Fine-Tuning & Inference Platform

## 1. Overview

The Domain-Specific LLM Fine-Tuning & Inference Platform is an AI-powered incident triage system designed to classify technical support tickets into structured categories and severity levels.

The platform uses Qwen2.5-0.5B-Instruct as its base language model and Parameter-Efficient Fine-Tuning (PEFT) with Low-Rank Adaptation (LoRA) to specialize the model for technical incident classification.

The application exposes prediction capabilities through a FastAPI backend and provides a browser-based dashboard for single-ticket and batch analysis.

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[User / Support Engineer] --> B[Web Dashboard]
    B --> C[FastAPI Application]

    C --> D[Request Validation]
    D --> E[Prediction Service]

    E --> F{Inference Backend}

    F -->|Mock| G[Mock Inference Engine]
    F -->|Hugging Face| H[Qwen2.5-0.5B-Instruct]

    H --> I[LoRA Adapter]
    I --> J[Fine-Tuned Model Inference]

    G --> K[Structured Prediction]
    J --> K

    K --> L[Pydantic Response Validation]
    L --> M[JSON API Response]
    M --> B
```

**Deployment distinction:** The public Render deployment currently uses mock inference. The Hugging Face backend loads the base model and LoRA adapter when configured in an environment with sufficient resources.

## 3. Major Components

### 3.1 Frontend Layer

Technology:
- HTML
- CSS
- JavaScript

Responsibilities:
- Accept technical incident descriptions.
- Collect ticket identifiers.
- Submit single-ticket requests.
- Submit batch requests.
- Display category and severity.
- Display affected components and summaries.
- Display model version and inference latency.
- Identify the active inference backend.

The frontend is served by FastAPI at `/app`.

### 3.2 API Layer

Technology:
- FastAPI
- Pydantic
- Uvicorn

Responsibilities:
- Receive prediction requests.
- Validate incoming payloads.
- Route requests to the prediction service.
- Support single and batch inference.
- Return structured JSON responses.
- Expose health and model-information endpoints.

### 3.3 Inference Layer

The platform supports interchangeable inference backends.

**Mock backend**

Used for lightweight demonstrations and API integration testing. It returns predefined or rule-based predictions without loading the fine-tuned language model.

**Hugging Face backend**

Loads:
1. Qwen2.5-0.5B-Instruct base model.
2. Fine-tuned LoRA adapter.
3. Tokenizer and model configuration.
4. Generation and structured-output processing.

The adapter is stored in:

`models/lora-adapter-v5_1/`

### 3.4 Fine-Tuning Layer

Technology:
- PyTorch
- Hugging Face Transformers
- PEFT
- LoRA

Training configuration:

| Parameter | Value |
|---|---|
| Base model | Qwen2.5-0.5B-Instruct |
| Fine-tuning method | LoRA |
| Rank | 8 |
| Alpha | 16 |
| Dropout | 0.05 |
| Epochs | 3 |
| Training records | 1,920 |
| Validation records | 240 |
| Test records | 240 |

The training pipeline specializes the model to generate structured technical incident classifications.

### 3.5 Evaluation Layer

The fine-tuned model was evaluated on 240 held-out examples.

| Metric | Result |
|---|---:|
| JSON schema validity | 100% |
| Category accuracy | 100% |
| Severity accuracy | 96.67% |
| Affected component exact accuracy | 100% |

These results apply to the generated held-out evaluation dataset and should not be interpreted as guaranteed real-world performance.

## 4. Prediction Workflow

1. A user enters a technical incident in the dashboard.
2. The frontend sends a request to the FastAPI application.
3. Pydantic validates the request structure.
4. The prediction service selects the configured inference backend.
5. The backend generates a structured prediction.
6. The response is validated and returned as JSON.
7. The frontend displays the prediction.

## 5. API Design

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service information |
| GET | `/health` | Health status |
| GET | `/model-info` | Active backend information |
| POST | `/predict` | Single incident prediction |
| POST | `/predict/batch` | Batch incident prediction |
| GET | `/docs` | Interactive API documentation |
| GET | `/app` | Web dashboard |

### Example prediction payload

```json
{
  "ticket_id": "INC-001",
  "text": "PostgreSQL connection pool exhausted and payment requests are failing."
}
```

### Prediction output fields

- `category`
- `severity`
- `affected_component`
- `summary`

## 6. Deployment Architecture

The application is deployed on Render.

```mermaid
flowchart TD
    A[Internet User] --> B[Render Web Service]
    B --> C[FastAPI Application]
    C --> D[Static Frontend]
    C --> E[Prediction API]
    E --> F[Mock Inference Backend]
```

The current free deployment uses mock inference because its memory allocation is insufficient for the full PyTorch and Qwen inference stack.

The Hugging Face inference backend and LoRA adapter are available in the repository for deployment on suitable compute infrastructure.

## 7. Reliability and Testing

The project includes:
- API endpoint tests.
- Request and response validation.
- Single-ticket inference testing.
- Batch inference testing.
- Health endpoint verification.
- Model information endpoint verification.
- Held-out model evaluation.

The API test suite was verified with five passing tests.

## 8. Limitations

- The public demo does not currently serve the fine-tuned model.
- Evaluation uses a generated dataset.
- Real-world generalization requires additional independent testing.
- Production deployment requires suitable model-serving resources.
- Predictions should be reviewed before being used for operational decisions.

## 9. Future Architecture Improvements

- Dedicated GPU inference deployment.
- Model-serving optimization and quantization.
- Confidence calibration.
- Monitoring and observability.
- Authentication and role-based access control.
- Model registry and version management.
- Independently sourced incident evaluation datasets.

## 10. Repository

GitHub: https://github.com/LLL2004se/domain-specific-llm-finetuning-platform

Live Dashboard: https://domain-specific-llm-finetuning-platform.onrender.com/app

API Documentation: https://domain-specific-llm-finetuning-platform.onrender.com/docs