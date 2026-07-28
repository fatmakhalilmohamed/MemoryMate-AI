"""Bilingual adherence and usage analytics."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from localization import t
from services.analytics_service import (
    get_dashboard_metrics,
    get_status_chart_data,
)
from utils.session import Session


ARABIC_CATEGORIES = {
    "Medicines taken": "الأدوية التي تم أخذها",
    "Medicines pending": "الأدوية المعلقة",
    "Tasks completed": "المهام المكتملة",
    "Tasks pending": "المهام المعلقة",
}


def _build_analytics_csv(
    language: str,
    metrics: dict,
    status_data: pd.DataFrame,
) -> bytes:
    """Create a CSV file containing analytics metrics and status details."""

    rows: list[dict[str, object]] = []

    if language == "ar":
        rows.extend(
            [
                {
                    "القسم": "المؤشرات العامة",
                    "الفئة": "نسبة الالتزام",
                    "القيمة": f"{metrics['compliance']}%",
                },
                {
                    "القسم": "المؤشرات العامة",
                    "الفئة": "عدد المستندات",
                    "القيمة": metrics["documents"],
                },
                {
                    "القسم": "المؤشرات العامة",
                    "الفئة": "عدد أسئلة الذكاء الاصطناعي",
                    "القيمة": metrics["questions"],
                },
                {
                    "القسم": "المؤشرات العامة",
                    "الفئة": "الإجراءات المعلقة",
                    "القيمة": (
                        metrics["tasks_pending"]
                        + metrics["medicines_pending"]
                    ),
                },
            ]
        )

        for _, row in status_data.iterrows():
            rows.append(
                {
                    "القسم": "حالة اليوم",
                    "الفئة": row["الفئة"],
                    "القيمة": row["العدد"],
                }
            )

    else:
        rows.extend(
            [
                {
                    "Section": "Dashboard metrics",
                    "Category": "Compliance",
                    "Value": f"{metrics['compliance']}%",
                },
                {
                    "Section": "Dashboard metrics",
                    "Category": "Documents",
                    "Value": metrics["documents"],
                },
                {
                    "Section": "Dashboard metrics",
                    "Category": "AI questions",
                    "Value": metrics["questions"],
                },
                {
                    "Section": "Dashboard metrics",
                    "Category": "Pending actions",
                    "Value": (
                        metrics["tasks_pending"]
                        + metrics["medicines_pending"]
                    ),
                },
            ]
        )

        for _, row in status_data.iterrows():
            rows.append(
                {
                    "Section": "Daily status",
                    "Category": row["Category"],
                    "Value": row["Count"],
                }
            )

    export_dataframe = pd.DataFrame(rows)

    # utf-8-sig helps Arabic appear correctly in Excel.
    return export_dataframe.to_csv(
        index=False,
    ).encode(
        "utf-8-sig"
    )


def show_analytics() -> None:
    language = Session.language()

    st.title(
        f"📈 {t('analytics', language)}"
    )

    st.caption(
        (
            "Daily adherence and application usage "
            "calculated from SQLite."
        )
        if language == "en"
        else (
            "الالتزام اليومي واستخدام التطبيق "
            "محسوبان من بيانات SQLite."
        )
    )

    metrics = get_dashboard_metrics()

    cols = st.columns(4)

    cols[0].metric(
        t("compliance", language),
        f"{metrics['compliance']}%",
    )

    cols[1].metric(
        t("documents", language),
        metrics["documents"],
    )

    cols[2].metric(
        t("ai_questions", language),
        metrics["questions"],
    )

    cols[3].metric(
        t("pending_actions", language),
        (
            metrics["tasks_pending"]
            + metrics["medicines_pending"]
        ),
    )

    raw = pd.DataFrame(
        get_status_chart_data()
    )

    if language == "ar":
        raw["category"] = raw["category"].replace(
            ARABIC_CATEGORIES
        )

        raw = raw.rename(
            columns={
                "category": "الفئة",
                "value": "العدد",
            }
        )

        category_column = "الفئة"
        value_column = "العدد"

    else:
        raw = raw.rename(
            columns={
                "category": "Category",
                "value": "Count",
            }
        )

        category_column = "Category"
        value_column = "Count"

    st.subheader(
        f"📊 {t('daily_status', language)}"
    )

    st.bar_chart(
        raw.set_index(
            category_column
        ),
        use_container_width=True,
    )

    st.subheader(
        f"📋 {t('status_details', language)}"
    )

    st.dataframe(
        raw,
        hide_index=True,
        use_container_width=True,
        column_config={
            category_column: (
                st.column_config.TextColumn(
                    category_column
                )
            ),
            value_column: (
                st.column_config.NumberColumn(
                    value_column,
                    format="%d",
                )
            ),
        },
    )

    st.divider()

    st.subheader(
        (
            "📥 Export analytics"
            if language == "en"
            else "📥 تصدير التحليلات"
        )
    )

    st.caption(
        (
            "Download the dashboard metrics and "
            "daily status details as a CSV file."
        )
        if language == "en"
        else (
            "حمّلي مؤشرات لوحة التحكم "
            "وتفاصيل حالة اليوم في ملف CSV."
        )
    )

    csv_data = _build_analytics_csv(
        language=language,
        metrics=metrics,
        status_data=raw,
    )

    file_date = date.today().isoformat()

    st.download_button(
        label=(
            "⬇️ Export analytics as CSV"
            if language == "en"
            else "⬇️ تصدير التحليلات كملف CSV"
        ),
        data=csv_data,
        file_name=(
            f"memorymate_analytics_{file_date}.csv"
        ),
        mime="text/csv",
        use_container_width=True,
    )