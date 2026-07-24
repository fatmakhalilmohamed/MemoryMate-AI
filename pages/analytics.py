"""Bilingual adherence and usage analytics."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from localization import t
from services.analytics_service import get_dashboard_metrics, get_status_chart_data
from utils.session import Session


ARABIC_CATEGORIES = {
    "Medicines taken": "الأدوية التي تم أخذها",
    "Medicines pending": "الأدوية المعلقة",
    "Tasks completed": "المهام المكتملة",
    "Tasks pending": "المهام المعلقة",
}


def show_analytics() -> None:
    language = Session.language()
    st.title(f"📈 {t('analytics', language)}")
    st.caption(
        "Daily adherence and application usage calculated from SQLite."
        if language == "en"
        else "الالتزام اليومي واستخدام التطبيق محسوبان من بيانات SQLite."
    )

    metrics = get_dashboard_metrics()
    cols = st.columns(4)
    cols[0].metric(t("compliance", language), f"{metrics['compliance']}%")
    cols[1].metric(t("documents", language), metrics["documents"])
    cols[2].metric(t("ai_questions", language), metrics["questions"])
    cols[3].metric(
        t("pending_actions", language),
        metrics["tasks_pending"] + metrics["medicines_pending"],
    )

    raw = pd.DataFrame(get_status_chart_data())
    if language == "ar":
        raw["category"] = raw["category"].replace(ARABIC_CATEGORIES)
        raw = raw.rename(columns={"category": "الفئة", "value": "العدد"})
        category_column, value_column = "الفئة", "العدد"
    else:
        raw = raw.rename(columns={"category": "Category", "value": "Count"})
        category_column, value_column = "Category", "Count"

    st.subheader(f"📊 {t('daily_status', language)}")
    st.bar_chart(raw.set_index(category_column), use_container_width=True)

    st.subheader(f"📋 {t('status_details', language)}")
    st.dataframe(
        raw,
        hide_index=True,
        use_container_width=True,
        column_config={
            category_column: st.column_config.TextColumn(category_column),
            value_column: st.column_config.NumberColumn(value_column, format="%d"),
        },
    )
