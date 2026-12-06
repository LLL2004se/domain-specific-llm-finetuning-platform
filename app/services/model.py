import json
import re
import torch

from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

from app.config import BASE_MODEL_ID, ADAPTER_PATH, MAX_NEW_TOKENS
from app.schemas import TriageRecord
from scripts.train_lora import SYSTEM


class HuggingFaceTriageModel:
    def __init__(self, adapter_path: str | None = None):
        adapter_path = adapter_path or ADAPTER_PATH

        # Load the tokenizer saved with the fine-tuned adapter.
        self.tokenizer = AutoTokenizer.from_pretrained(adapter_path)

        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        dtype = torch.float16 if torch.cuda.is_available() else torch.float32

        base = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL_ID,
            torch_dtype=dtype,
            device_map="auto" if torch.cuda.is_available() else None
        )

        # Always attach the trained adapter.
        self.model = PeftModel.from_pretrained(base, adapter_path)
        self.model.eval()

    def predict(self, text: str) -> TriageRecord:
        messages = [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": text}
        ]

        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt"
        )

        device = next(self.model.parameters()).device
        inputs = {key: value.to(device) for key, value in inputs.items()}

        with torch.inference_mode():
            output = self.model.generate(
                **inputs,
                max_new_tokens=MAX_NEW_TOKENS,
                do_sample=False,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )

        generated = output[0][inputs["input_ids"].shape[1]:]
        decoded = self.tokenizer.decode(
            generated,
            skip_special_tokens=True
        ).strip()

        match = re.search(r"\{.*\}", decoded, re.DOTALL)
        if not match:
            raise ValueError(f"Model did not return a JSON object: {decoded}")

        payload = json.loads(match.group(0))
        return TriageRecord.model_validate(payload)
