# Model Card: Technical Support Ticket Triage V5.1

## Overview

This model is a LoRA fine-tuned adaptation of
`Qwen/Qwen2.5-0.5B-Instruct` for structured technical-support ticket triage.

## Intended use

- Demonstrations of domain-specific LLM fine-tuning
- Technical ticket categorization
- Initial severity suggestions
- Affected-component extraction
- Drafting concise ticket summaries

It is not intended to autonomously make high-impact operational decisions.

## Outputs

The model returns a JSON object with:
- `category`
- `severity`
- `affected_component`
- `summary`

## Training

- Training split: 1,920 generated examples
- Validation split: 240 generated examples
- Test split: 240 generated examples
- Epochs: 3
- Optimizer learning rate: 2e-4
- LoRA rank: 8
- LoRA alpha: 16
- LoRA dropout: 0.05
- Response-only loss masking: enabled

## Held-out evaluation

| Metric | Result |
|---|---:|
| JSON schema validity | 100.00% |
| Category accuracy | 100.00% |
| Severity accuracy | 96.67% |
| Affected component exact accuracy | 100.00% |

The held-out test results are stored in
`evaluation/v5_1_test_results.json`.

## Limitations

The evaluation dataset is generated and held out from training. It may share
patterns and assumptions with the training data. These results do not establish
generalization to real-world support tickets, unseen organizations, or
production incident distributions.

Severity is context-dependent. Human review is recommended, especially for
critical incidents. The model can produce incorrect, incomplete, or
overconfident predictions.

## Operational considerations

- Validate model outputs before downstream use.
- Keep a human in the loop for incident prioritization.
- Do not submit secrets or sensitive customer information.
- Monitor performance on representative, human-reviewed tickets.
- Evaluate latency and resource use in the target deployment environment.

## Model lineage

Base model: `Qwen/Qwen2.5-0.5B-Instruct`
Adapter version: `triage-lora-v5.1`
Fine-tuning method: PEFT LoRA
