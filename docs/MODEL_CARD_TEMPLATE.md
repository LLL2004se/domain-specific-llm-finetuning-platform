# Model Card: Technical Support Ticket Triage

## Model identity
- Base model: Qwen/Qwen2.5-0.5B-Instruct
- Adapter: [fill in actual adapter revision]
- Training date: [fill in]
- Dataset version: [fill in]

## Intended use
Structured triage of technical support tickets for human review.

## Out-of-scope use
Autonomous incident remediation, security incident adjudication, or decisions without human review.

## Training data
- Source: synthetic / permitted public data (document exact source)
- Train/dev/test counts: [fill in]
- De-identification: [describe]

## Evaluation
Report measured category and severity macro-F1, component exact match, schema validity, latency and peak memory. Do not fill in unmeasured values.

## Limitations and risks
Synthetic-to-real domain gap, ambiguous tickets, label noise, unsupported components, and hallucinated summaries.

## Human oversight
A human operator must review critical/security classifications and any low-confidence or malformed prediction.
