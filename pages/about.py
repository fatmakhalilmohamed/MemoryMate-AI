"""Project information page."""

from __future__ import annotations

import streamlit as st

from localization import t
from utils.session import Session


def show_about() -> None:
    language = Session.language()
    st.title(f"ℹ️ {t('about', language)}")

    if language == "ar":
        st.write(
            "ميموري ميت هو مشروع تعليمي ثنائي اللغة لدعم الذاكرة اليومية. "
            "يجمع بين Streamlit وSQLite وLangChain وHugging Face وRAG باستخدام FAISS، "
            "بالإضافة إلى التنبيهات والتحليلات ومحاكاة المحادثة الصوتية والتعرف التعليمي على الوجوه."
        )
        st.warning(
            "المشروع لا يشخّص الأمراض ولا يغيّر الأدوية أو الجرعات، ولا يستبدل الطبيب أو مقدم الرعاية أو خدمات الطوارئ."
        )
        st.subheader("المكونات الرئيسية")
        st.markdown(
            "- واجهة Streamlit باللغتين العربية والإنجليزية\n"
            "- ذاكرة المريض وقاعدة بيانات SQLite\n"
            "- PDF RAG باستخدام Sentence Transformers وFAISS\n"
            "- LangChain LCEL ومخرجات Pydantic منظمة\n"
            "- LoRA Fine-Tuning على Kaggle\n"
            "- تحليلات وتنبيهات ومحاكاة صوتية والتعرف على الوجوه"
        )
    else:
        st.write(
            "MemoryMate AI Lite is a bilingual educational assistant for daily memory support. "
            "It combines Streamlit, SQLite, LangChain, Hugging Face, and FAISS RAG with notifications, "
            "analytics, voice simulation, and an educational face-similarity feature."
        )
        st.warning(
            "The project does not diagnose disease, change medication or doses, or replace a doctor, caregiver, or emergency service."
        )
        st.subheader("Main components")
        st.markdown(
            "- Bilingual Streamlit interface\n"
            "- SQLite patient memory\n"
            "- PDF RAG with Sentence Transformers and FAISS\n"
            "- LangChain LCEL and Pydantic structured output\n"
            "- LoRA fine-tuning on Kaggle\n"
            "- Analytics, notifications, voice simulation, and face similarity"
        )
