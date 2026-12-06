
import argparse
import json
from pathlib import Path

import torch
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    Trainer,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model, TaskType

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"

SYSTEM = """
You are an expert technical support incident triage system.

Convert the incident ticket into exactly one JSON object with these keys:
category, severity, affected_component, summary.

CATEGORY CLASSIFICATION RULES:

1. backend:
Application or service logic failures, API errors, unhandled exceptions,
invalid application requests, and service configuration failures.

2. frontend:
Browser errors, user interface failures, rendering problems,
client-side JavaScript errors, and broken user interactions.

3. database:
Database query failures, transaction errors, connection pool exhaustion,
persistence problems, and database performance issues.

4. network:
DNS failures, routing problems, TLS handshake failures,
inter-service connectivity problems, and network latency.

5. security:
Unauthorized access, exposed credentials, access policy violations,
authentication security problems, and token validation vulnerabilities.

6. infrastructure:
Container failures, Kubernetes problems, pod restarts, resource exhaustion,
disk capacity problems, and deployment infrastructure failures.

IMPORTANT:
- Determine category from actual symptoms and investigation evidence.
- Do not assume category from the component name alone.
- A component may be involved in different incident categories.
- Distinguish application errors from network failures.
- Use the strongest available evidence.

SEVERITY:
- low: small number of users affected with a workaround.
- medium: intermittent issue with retry available.
- high: multiple users affected and main workflow degraded.
- critical: production workflow unavailable.

OUTPUT RULES:
- Return JSON only.
- Use only evidence present in the ticket.
- Do not invent facts.
- Preserve the affected component exactly.
- Produce a concise, evidence-based summary.
"""

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def tokenize_example(row, tokenizer, max_length):
    answer = {
        "category": row["category"],
        "severity": row["severity"],
        "affected_component": row["affected_component"],
        "summary": row["summary"],
    }

    prompt_messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": row["text"]},
    ]

    full_messages = prompt_messages + [
        {
            "role": "assistant",
            "content": json.dumps(answer, ensure_ascii=False),
        }
    ]

    prompt_ids = tokenizer.apply_chat_template(
        prompt_messages,
        tokenize=True,
        add_generation_prompt=True,
        return_dict=True,
    )["input_ids"]

    full_ids = tokenizer.apply_chat_template(
        full_messages,
        tokenize=True,
        add_generation_prompt=False,
        return_dict=True,
    )["input_ids"]

    if full_ids[:len(prompt_ids)] != prompt_ids:
        raise ValueError("Prompt tokens are not a prefix of full conversation.")

    if len(prompt_ids) >= max_length:
        raise ValueError(
            f"Prompt too long ({len(prompt_ids)} tokens). Increase max_length."
        )

    full_ids = full_ids[:max_length]
    labels = [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]

    if not any(label != -100 for label in labels):
        raise ValueError("Example contains no response tokens.")

    return {
        "input_ids": full_ids,
        "attention_mask": [1] * len(full_ids),
        "labels": labels,
    }

class ResponseOnlyCollator:
    def __init__(self, tokenizer):
        self.pad_token_id = tokenizer.pad_token_id

    def __call__(self, features):
        max_len = max(len(x["input_ids"]) for x in features)
        input_ids, attention_mask, labels = [], [], []

        for item in features:
            pad_len = max_len - len(item["input_ids"])
            input_ids.append(
                item["input_ids"] + [self.pad_token_id] * pad_len
            )
            attention_mask.append(
                item["attention_mask"] + [0] * pad_len
            )
            labels.append(item["labels"] + [-100] * pad_len)

        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attention_mask, dtype=torch.long),
            "labels": torch.tensor(labels, dtype=torch.long),
        }

def prepare_dataset(rows, tokenizer, max_length, name):
    dataset = Dataset.from_list(rows)

    dataset = dataset.map(
        lambda row: tokenize_example(row, tokenizer, max_length),
        remove_columns=dataset.column_names,
        desc=f"Tokenizing {name}",
    )

    response_tokens = [
        sum(label != -100 for label in row["labels"])
        for row in dataset
    ]

    if any(count == 0 for count in response_tokens):
        raise ValueError(f"{name} contains examples with no response tokens.")

    print(f"\n{name}:")
    print("Examples:", len(dataset))
    print(
        "Average response tokens:",
        round(sum(response_tokens) / len(response_tokens), 2)
    )
    print("Minimum response tokens:", min(response_tokens))
    print(
        "Maximum sequence length:",
        max(len(row["input_ids"]) for row in dataset)
    )

    return dataset

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", default="data/processed/train.jsonl")
    parser.add_argument("--valid", default="data/processed/dev.jsonl")
    parser.add_argument(
        "--output",
        default="/kaggle/working/project5-artifacts/lora-adapter-v5_1"
    )
    parser.add_argument("--epochs", type=float, default=3)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--grad-accum", type=int, default=8)
    parser.add_argument("--max-length", type=int, default=512)
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()

    if not torch.cuda.is_available():
        raise SystemExit("CUDA GPU required.")

    print("GPU:", torch.cuda.get_device_name(0))
    print("CUDA:", torch.version.cuda)
    print("Model:", MODEL_ID)

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    train_rows = load_jsonl(args.train)
    valid_rows = load_jsonl(args.valid)

    print("\nRaw dataset sizes:")
    print("Train:", len(train_rows))
    print("Validation:", len(valid_rows))

    train_ds = prepare_dataset(
        train_rows, tokenizer, args.max_length, "Training"
    )
    valid_ds = prepare_dataset(
        valid_rows, tokenizer, args.max_length, "Validation"
    )

    collator = ResponseOnlyCollator(tokenizer)
    sample_batch = collator([train_ds[0], train_ds[1]])

    print("\nPreflight batch:")
    for key, value in sample_batch.items():
        print(key, tuple(value.shape))

    assert sample_batch["input_ids"].shape == sample_batch["labels"].shape
    assert (sample_batch["labels"] != -100).any()

    print("\nPreflight successful.")

    if args.preflight_only:
        print("Preflight-only mode. Model not loaded and training not started.")
        return

    print("\nLoading base model...")

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        dtype=torch.float16,
        device_map="auto",
    )

    model.config.use_cache = False

    config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        target_modules=[
            "q_proj", "k_proj", "v_proj", "o_proj",
            "gate_proj", "up_proj", "down_proj",
        ],
        bias="none",
    )

    model = get_peft_model(model, config)
    model.print_trainable_parameters()

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    training_args = TrainingArguments(
        output_dir=str(output_path) + "-checkpoints",
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=2e-4,
        logging_steps=10,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        fp16=True,
        report_to="none",
        gradient_checkpointing=True,
        save_total_limit=2,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=valid_ds,
        data_collator=collator,
    )

    trainer.train()
    trainer.save_model(str(output_path))
    tokenizer.save_pretrained(str(output_path))

    print("\nLoRA adapter saved successfully:", output_path)

if __name__ == "__main__":
    main()
