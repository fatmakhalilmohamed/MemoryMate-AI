"""LangChain wrapper for the cached local FLAN-T5 model."""

from __future__ import annotations

import streamlit as st
from langchain_huggingface import HuggingFacePipeline
from transformers import pipeline

from ai.model_loader import get_model_bundle


@st.cache_resource(show_spinner=False)
def get_langchain_llm() -> HuggingFacePipeline:
    bundle = get_model_bundle()
    config = bundle.configuration
    generation = {
        "max_new_tokens": config.max_new_tokens,
        "do_sample": config.do_sample,
    }
    if config.do_sample:
        generation["temperature"] = config.temperature
    local_pipeline = pipeline(
        "text2text-generation",
        model=bundle.model,
        tokenizer=bundle.tokenizer,
        **generation,
    )
    return HuggingFacePipeline(pipeline=local_pipeline)


def clear_langchain_llm_cache() -> None:
    get_langchain_llm.clear()
