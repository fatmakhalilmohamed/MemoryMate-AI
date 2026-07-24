"""Cached Sentence Transformer embeddings for FAISS."""

from __future__ import annotations

import streamlit as st
from langchain_huggingface import HuggingFaceEmbeddings

from utils.settings import get_settings


@st.cache_resource(show_spinner=False)
def get_embeddings() -> HuggingFaceEmbeddings:
    settings = get_settings()
    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": settings.embedding_device},
        encode_kwargs={"normalize_embeddings": True},
    )
