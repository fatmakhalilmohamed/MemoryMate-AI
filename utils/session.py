"""Streamlit session-state helpers."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

import streamlit as st

from utils.settings import get_settings


class Session:
    DEFAULTS: dict[str, Any] = {
        "messages": [],
        "uploaded_files": [],
        "last_summary": None,
        "last_summary_language": None,
        "navigation_pages": {},
        "language": None,
        "voice_transcript": "",
        "voice_transcript_language": None,
        "voice_last_response": None,
        "voice_last_language": None,
    }

    @classmethod
    def initialize(cls) -> None:
        for key, value in cls.DEFAULTS.items():
            if key not in st.session_state:
                st.session_state[key] = deepcopy(value)
        if st.session_state["language"] not in {"en", "ar"}:
            st.session_state["language"] = get_settings().default_language

    @staticmethod
    def get(key: str, default: Any = None) -> Any:
        return st.session_state.get(key, default)

    @staticmethod
    def set(key: str, value: Any) -> None:
        st.session_state[key] = value

    @staticmethod
    def language() -> str:
        value = st.session_state.get("language", "en")
        return value if value in {"en", "ar"} else "en"

    @staticmethod
    def clear_chat() -> None:
        st.session_state["messages"] = []

    @classmethod
    def clear_all(cls) -> None:
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        cls.initialize()
