"""Load the configured model and run one direct smoke test."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import torch
from ai.model_loader import get_model_bundle

bundle = get_model_bundle()
prompt = "Answer in one short calm sentence: Why is it important to take medicine on time?"
inputs = bundle.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
inputs = {key: value.to(bundle.device) for key, value in inputs.items()}
with torch.inference_mode():
    tokens = bundle.model.generate(**inputs, max_new_tokens=80, do_sample=False)
answer = bundle.tokenizer.decode(tokens[0], skip_special_tokens=True)
print("Model source:", bundle.model_source)
print("Device:", bundle.device)
print("Dtype:", bundle.dtype)
print("Answer:", answer)
print("MODEL TEST PASSED")
