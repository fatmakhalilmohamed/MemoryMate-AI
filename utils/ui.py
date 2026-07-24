"""Shared Streamlit rendering helpers."""

from __future__ import annotations

import streamlit as st

from localization import t
from output_parsers.memorymate_response import MemoryMateResponse


def render_structured_response(response: MemoryMateResponse, language: str) -> None:
    priority_labels = {
        "en": {"low": "Low", "medium": "Medium", "high": "High", "urgent": "Urgent"},
        "ar": {"low": "منخفضة", "medium": "متوسطة", "high": "مرتفعة", "urgent": "عاجلة"},
    }

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.subheader(f"💊 {t('medicine_information', language)}")
        st.info(response.medicine)
        st.subheader(f"📌 {t('next_task', language)}")
        st.success(response.next_task)

    with col2:
        st.subheader(f"🧠 {t('answer_summary', language)}")
        st.write(response.summary)
        st.subheader(f"⚑ {t('priority', language)}")
        label = priority_labels[language][response.priority.value]
        if response.priority.value == "urgent":
            st.error(label)
        elif response.priority.value == "high":
            st.warning(label)
        else:
            st.info(label)

    st.subheader(f"✅ {t('recommendations', language)}")
    for item in response.recommendations:
        st.markdown(f"- {item}")

    with st.expander(t("structured_json", language)):
        st.json(response.model_dump(mode="json"))
