
# Model Card: Technical Support Ticket Triage V5.1

## 1. Model Overview

**Model name:** Technical Support Ticket Triage V5.1

**Base model:** `Qwen/Qwen2.5-0.5B-Instruct`

**Fine-tuning method:** Parameter-Efficient Fine-Tuning (PEFT) using Low-Rank Adaptation (LoRA)

**Adapter version:** `triage-lora-v5.1`

This model is a domain-adapted language model designed to classify technical support incidents and generate structured triage information.

It transforms unstructured incident descriptions into structured predictions containing an incident category, severity level, affected component, and concise summary.

## 2. Intended Use

The model is designed for:

- Technical support ticket categorization.
- Initial incident severity suggestions.
- Affected-component identification.
- Structured incident summarization.
- Demonstrations of domain-specific LLM fine-tuning.
- Research and experimentation with parameter-efficient adaptation.

It is intended to assist support engineers, not replace human incident management decisions.

## 3. Model Outputs

The model generates a structured JSON object containing:

| Field | Description |
|---|---|
| `category` | Predicted technical incident category |
| `severity` | Predicted incident severity |
| `affected_component` | Component associated with the incident |
| `summary` | Concise description of the incident |

### Supported categories

- backend
- frontend
- database
- network
- security
- infrastructure

### Supported severity levels

- low
- medium
- high
- critical

## 4. Base Model and Architecture

| Property | Value |
|---|---|
| Base model | Qwen2.5-0.5B-Instruct |
| Model provider | Qwen |
| Fine-tuning approach | Supervised Fine-Tuning |
| Adaptation technique | LoRA |
| PEFT library | Hugging Face PEFT |
| LoRA rank | 8 |
| LoRA alpha | 16 |
| LoRA dropout | 0.05 |
| Training epochs | 3 |
| Learning rate | 2e-4 |
| Loss masking | Response-only |

The adapter modifies selected model projections through low-rank trainable matrices while keeping the original base model weights frozen during adapter training.

## 5. Dataset

The V5.1 dataset contains 2,400 generated examples.

| Dataset split | Examples |
|---|---:|
| Training | 1,920 |
| Validation | 240 |
| Held-out test | 240 |
| **Total** | **2,400** |

The dataset covers six technical categories and four severity levels.

The examples represent synthetic technical incidents and structured target responses.

The held-out test split is separated from the training and validation splits.

**Important:** Because the dataset is generated, it may contain recurring language patterns and assumptions. Independent real-world evaluation is necessary before production use.

## 6. Training Configuration

The model was fine-tuned using a GPU-enabled Kaggle environment.

| Parameter | Configuration |
|---|---|
| GPU | NVIDIA Tesla T4 |
| Base model | Qwen/Qwen2.5-0.5B-Instruct |
| Epochs | 3 |
| Batch configuration | Configured through training arguments |
| Learning rate | 2e-4 |
| LoRA rank | 8 |
| LoRA alpha | 16 |
| LoRA dropout | 0.05 |
| Training objective | Response-only supervised loss |

### Training loss

| Epoch | Training loss | Validation loss |
|---|---:|---:|
| 1 | 0.066655 | 0.063647 |
| 2 | 0.048170 | 0.049376 |
| 3 | 0.033379 | 0.036808 |

Both training and validation losses decreased during training.

## 7. Held-Out Evaluation

The fine-tuned adapter was evaluated using 240 held-out test examples.

| Metric | Result |
|---|---:|
| JSON schema validity | 100.00% |
| Category accuracy | 100.00% |
| Severity accuracy | 96.67% |
| Affected component exact accuracy | 100.00% |

### Interpretation

- **JSON schema validity:** All evaluated outputs satisfied the expected output structure.
- **Category accuracy:** All evaluated category predictions matched the test labels.
- **Severity accuracy:** 232 of 240 predictions matched the expected severity labels.
- **Affected component exact accuracy:** All evaluated component predictions exactly matched the expected labels.

These results describe performance on the generated held-out dataset. They should not be interpreted as evidence of equivalent accuracy on real-world incidents.

### Evaluation artifacts

- `evaluation/v5_1_test_results.json`
- `evaluation/v5_1_metrics.json`

## 8. Intended Deployment

The project includes a FastAPI application supporting:

- Single-ticket prediction.
- Batch prediction.
- Health checks.
- Model information.
- Interactive web dashboard.
- Hugging Face and mock inference backends.

### Public demo limitation

The public Render deployment currently uses mock inference.

The free deployment environment does not have sufficient memory to load the complete PyTorch and Qwen inference stack.

The LoRA adapter is included in the repository and was evaluated separately. The public demo must not be represented as serving predictions from the fine-tuned model.

A suitable GPU or sufficiently provisioned inference environment is required to deploy the actual adapter-backed model.

## 9. Limitations

- The training and evaluation examples are generated.
- Performance on independently authored real-world tickets is not established.
- Unseen incident types may produce inaccurate predictions.
- Severity depends on business context, operational impact and urgency.
- The model may generate incorrect or incomplete summaries.
- Structured output validity does not guarantee factual correctness.
- The public demo uses mock inference rather than the fine-tuned model.

## 10. Ethical and Operational Considerations

- Keep a human reviewer involved in incident prioritization.
- Do not use model predictions as the sole basis for critical operational decisions.
- Avoid submitting credentials, secrets or confidential customer information.
- Validate generated outputs before downstream automation.
- Monitor performance on representative, human-reviewed incidents.
- Evaluate potential classification errors across incident categories and severity levels.
- Follow the base model's licensing and usage conditions.

## 11. Future Improvements

- Evaluation on independently authored real-world incident datasets.
- Confidence calibration and uncertainty estimation.
- Quantization and inference optimization.
- GPU-backed model deployment.
- Model versioning and monitoring.
- Human feedback integration.
- Robustness testing against ambiguous and incomplete incident descriptions.

## 12. Model Lineage

| Property | Value |
|---|---|
| Base model | `Qwen/Qwen2.5-0.5B-Instruct` |
| Adapter version | `triage-lora-v5.1` |
| Adapter path | `models/lora-adapter-v5_1` |
| Fine-tuning framework | Hugging Face Transformers |
| Parameter-efficient tuning | PEFT / LoRA |
| Dataset version | V5.1 |
