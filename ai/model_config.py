"""Validated configuration for the local Hugging Face model."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / "config.env", override=False)


def _bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value in {"true", "1", "yes", "on"}:
        return True
    if value in {"false", "0", "no", "off"}:
        return False
    raise ValueError(f"Invalid boolean value for {name}: {raw!r}")


def _int(name: str, default: int, minimum: int = 1) -> int:
    try:
        value = int(os.getenv(name, str(default)).strip())
    except ValueError as error:
        raise ValueError(f"{name} must be an integer") from error
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return value


def _float(name: str, default: float, minimum: float = 0.0) -> float:
    try:
        value = float(os.getenv(name, str(default)).strip())
    except ValueError as error:
        raise ValueError(f"{name} must be a number") from error
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return value


def _path(name: str, default: str) -> Path:
    raw = Path(os.getenv(name, default).strip()).expanduser()
    return raw.resolve() if raw.is_absolute() else (PROJECT_ROOT / raw).resolve()


@dataclass(frozen=True, slots=True)
class ModelConfig:
    base_model_id: str
    use_fine_tuned_model: bool
    fine_tuned_model_path: Path
    device_preference: str
    max_new_tokens: int
    temperature: float
    do_sample: bool
    local_files_only: bool
    trust_remote_code: bool
    huggingface_cache_path: Path

    @property
    def fine_tuned_model_exists(self) -> bool:
        return (self.fine_tuned_model_path / "adapter_config.json").is_file()

    @property
    def should_load_fine_tuned_model(self) -> bool:
        return self.use_fine_tuned_model and self.fine_tuned_model_exists



def load_model_config() -> ModelConfig:
    base_model = os.getenv("BASE_MODEL_ID", "google/flan-t5-base").strip()
    if not base_model:
        raise ValueError("BASE_MODEL_ID cannot be empty")
    device = os.getenv("MODEL_DEVICE", "auto").strip().lower()
    if device not in {"auto", "cuda", "cpu"}:
        raise ValueError("MODEL_DEVICE must be auto, cuda, or cpu")
    cache = _path("HF_CACHE_PATH", ".cache/huggingface")
    cache.mkdir(parents=True, exist_ok=True)
    return ModelConfig(
        base_model_id=base_model,
        use_fine_tuned_model=_bool("USE_FINE_TUNED_MODEL", False),
        fine_tuned_model_path=_path("FINE_TUNED_MODEL_PATH", "models/memorymate-finetuned"),
        device_preference=device,
        max_new_tokens=_int("MODEL_MAX_NEW_TOKENS", 128),
        temperature=_float("MODEL_TEMPERATURE", 0.1),
        do_sample=_bool("MODEL_DO_SAMPLE", False),
        local_files_only=_bool("MODEL_LOCAL_FILES_ONLY", False),
        trust_remote_code=_bool("MODEL_TRUST_REMOTE_CODE", False),
        huggingface_cache_path=cache,
    )
