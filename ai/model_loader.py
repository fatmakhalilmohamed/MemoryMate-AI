"""Lazy, cached Hugging Face model loader.

The loader uses the locally fine-tuned MemoryMate model when its path
is available in the .env file. Otherwise, it falls back to the original
Hugging Face base model configured in ModelConfig.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import streamlit as st
import torch
from dotenv import load_dotenv
from transformers import (
    AutoModelForSeq2SeqLM,
    AutoTokenizer,
    PreTrainedModel,
    PreTrainedTokenizerBase,
)

from ai.model_config import (
    ModelConfig,
    load_model_config,
)


load_dotenv()


class ModelLoadError(RuntimeError):
    """Raised when the language model cannot be loaded."""


@dataclass(frozen=True)
class ModelBundle:
    """Container holding the loaded tokenizer, model, and device."""

    tokenizer: PreTrainedTokenizerBase
    model: PreTrainedModel
    device: torch.device
    dtype: torch.dtype
    model_source: str
    configuration: ModelConfig


def _device(
    config: ModelConfig,
) -> torch.device:
    """Select CUDA or CPU according to the project configuration."""

    if config.device_preference == "cpu":
        return torch.device(
            "cpu"
        )

    if config.device_preference == "cuda":
        if not torch.cuda.is_available():
            raise ModelLoadError(
                "CUDA was requested, but PyTorch "
                "cannot access a CUDA device."
            )

        return torch.device(
            "cuda"
        )

    return torch.device(
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )


def _common(
    config: ModelConfig,
    *,
    local_only: bool,
) -> dict[str, Any]:
    """Return shared Hugging Face loading arguments."""

    return {
        "cache_dir": str(
            config.huggingface_cache_path
        ),
        "local_files_only": local_only,
        "trust_remote_code": (
            config.trust_remote_code
        ),
    }


def _fine_tuned_model_path() -> Path | None:
    """Return the full fine-tuned model path from .env."""

    raw_path = os.getenv(
        "MEMORYMATE_MODEL_PATH",
        "",
    ).strip()

    if not raw_path:
        return None

    path = Path(
        raw_path
    ).expanduser()

    if not path.is_absolute():
        path = Path.cwd() / path

    return path.resolve()


def _has_full_model_files(
    path: Path,
) -> bool:
    """Check whether a folder contains a full Transformers model."""

    if not path.is_dir():
        return False

    config_file = path / "config.json"

    model_files = (
        path / "model.safetensors",
        path / "pytorch_model.bin",
        path / "model.safetensors.index.json",
        path / "pytorch_model.bin.index.json",
    )

    tokenizer_files = (
        path / "tokenizer.json",
        path / "tokenizer_config.json",
        path / "spiece.model",
    )

    has_model = any(
        file_path.is_file()
        for file_path in model_files
    )

    has_tokenizer = any(
        file_path.is_file()
        for file_path in tokenizer_files
    )

    return (
        config_file.is_file()
        and has_model
        and has_tokenizer
    )


def _find_model_folder(
    configured_path: Path,
) -> Path | None:
    """Find the actual model folder, including one nested level."""

    if _has_full_model_files(
        configured_path
    ):
        return configured_path

    if not configured_path.is_dir():
        return None

    for child in configured_path.iterdir():
        if (
            child.is_dir()
            and _has_full_model_files(
                child
            )
        ):
            return child

    return None


def _load_full_model(
    source: str,
    config: ModelConfig,
    dtype: torch.dtype,
    *,
    local_only: bool,
) -> tuple[
    PreTrainedTokenizerBase,
    PreTrainedModel,
]:
    """Load a complete Seq2Seq model and tokenizer."""

    common_arguments = _common(
        config,
        local_only=local_only,
    )

    try:
        tokenizer = (
            AutoTokenizer.from_pretrained(
                source,
                use_fast=True,
                **common_arguments,
            )
        )

        model = (
            AutoModelForSeq2SeqLM.from_pretrained(
                source,
                torch_dtype=dtype,
                low_cpu_mem_usage=True,
                **common_arguments,
            )
        )

    except Exception as error:
        raise ModelLoadError(
            f"Could not load the model from: "
            f"{source}"
        ) from error

    return (
        tokenizer,
        model,
    )


def build_model_bundle(
    config: ModelConfig,
) -> ModelBundle:
    """Load the fine-tuned local model or fall back to Hugging Face."""

    device = _device(
        config
    )

    dtype = (
        torch.float16
        if device.type == "cuda"
        else torch.float32
    )

    configured_local_path = (
        _fine_tuned_model_path()
    )

    model_folder: Path | None = None

    if configured_local_path is not None:
        model_folder = _find_model_folder(
            configured_local_path
        )

    if model_folder is not None:
        source = str(
            model_folder
        )

        tokenizer, model = _load_full_model(
            source,
            config,
            dtype,
            local_only=True,
        )

    else:
        source = config.base_model_id

        tokenizer, model = _load_full_model(
            source,
            config,
            dtype,
            local_only=config.local_files_only,
        )

    try:
        model.to(
            device
        )

        model.eval()

    except Exception as error:
        raise ModelLoadError(
            f"Could not move the model to "
            f"{device}."
        ) from error

    return ModelBundle(
        tokenizer=tokenizer,
        model=model,
        device=device,
        dtype=dtype,
        model_source=source,
        configuration=config,
    )


@st.cache_resource(
    show_spinner=False,
)
def get_model_bundle() -> ModelBundle:
    """Return one cached model instance for the Streamlit session."""

    return build_model_bundle(
        load_model_config()
    )


def clear_model_cache() -> None:
    """Clear the cached model and release available GPU memory."""

    get_model_bundle.clear()

    if torch.cuda.is_available():
        torch.cuda.empty_cache()