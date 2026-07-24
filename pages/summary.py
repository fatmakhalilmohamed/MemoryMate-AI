"""Daily structured AI summary page."""

from __future__ import annotations

import streamlit as st

from localization import t
from services.analytics_service import get_dashboard_metrics
from services.summary_service import generate_summary
from utils.session import Session
from utils.ui import render_structured_response


def show_summary() -> None:
    language = Session.language()
    st.title(f"📊 {t('summary', language)}")
    st.caption(
        "Generate a grounded summary from today's SQLite medicine and routine status."
        if language == "en"
        else "أنشئ ملخصًا يعتمد على حالة الأدوية والمهام المسجلة اليوم داخل SQLite."
    )

    metrics = get_dashboard_metrics()
    cols = st.columns(4)
    cols[0].metric(t("completed", language), metrics["tasks_completed"])
    cols[1].metric(t("pending", language), metrics["tasks_pending"])
    cols[2].metric(t("taken", language), metrics["medicines_taken"])
    cols[3].metric(t("compliance", language), f"{metrics['compliance']}%")

    if st.button(t("generate_summary", language), type="primary"):
        with st.spinner(t("thinking", language)):
            try:
                st.session_state["last_summary"] = generate_summary(language)
                st.session_state["last_summary_language"] = language
            except Exception as error:
                st.error(str(error))

    response = st.session_state.get("last_summary")
    response_language = st.session_state.get("last_summary_language")
    if response is not None and response_language == language:
        render_structured_response(response, language)
    elif response is not None:
        st.info(
            "Generate a new summary after changing the language."
            if language == "en"
            else "أنشئ ملخصًا جديدًا بعد تغيير اللغة."
        )
