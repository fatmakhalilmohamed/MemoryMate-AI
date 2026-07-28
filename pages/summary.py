"""Daily structured AI summary page."""

from __future__ import annotations

import csv
from io import StringIO

import streamlit as st

from localization import t
from services.analytics_service import get_dashboard_metrics
from services.medicine_service import get_today_medicines
from services.routine_service import get_today_routine
from services.summary_service import generate_summary
from utils.session import Session
from utils.ui import render_structured_response


def _build_daily_csv(language: str) -> bytes:
    """Create a CSV file containing today's medicines and routine tasks."""

    medicines = get_today_medicines()
    tasks = get_today_routine()

    output = StringIO()
    writer = csv.writer(output)

    if language == "ar":
        writer.writerow(
            [
                "نوع العنصر",
                "الاسم",
                "الوقت",
                "الحالة",
                "الجرعة",
                "التعليمات",
            ]
        )

        for medicine in medicines:
            writer.writerow(
                [
                    "دواء",
                    medicine.get("name", ""),
                    medicine.get("time", ""),
                    medicine.get("status", "Pending"),
                    medicine.get("dosage", ""),
                    medicine.get("instructions", ""),
                ]
            )

        for task in tasks:
            writer.writerow(
                [
                    "مهمة",
                    task.get("task", ""),
                    task.get("time", ""),
                    task.get("status", "Pending"),
                    "",
                    "",
                ]
            )

    else:
        writer.writerow(
            [
                "Item Type",
                "Name",
                "Time",
                "Status",
                "Dosage",
                "Instructions",
            ]
        )

        for medicine in medicines:
            writer.writerow(
                [
                    "Medicine",
                    medicine.get("name", ""),
                    medicine.get("time", ""),
                    medicine.get("status", "Pending"),
                    medicine.get("dosage", ""),
                    medicine.get("instructions", ""),
                ]
            )

        for task in tasks:
            writer.writerow(
                [
                    "Routine Task",
                    task.get("task", ""),
                    task.get("time", ""),
                    task.get("status", "Pending"),
                    "",
                    "",
                ]
            )

    # utf-8-sig helps Arabic appear correctly when opened in Excel.
    return output.getvalue().encode("utf-8-sig")


def show_summary() -> None:
    language = Session.language()

    st.title(
        f"📊 {t('summary', language)}"
    )

    st.caption(
        (
            "Generate a grounded summary from today's "
            "SQLite medicine and routine status."
        )
        if language == "en"
        else (
            "أنشئ ملخصًا يعتمد على حالة الأدوية "
            "والمهام المسجلة اليوم داخل SQLite."
        )
    )

    metrics = get_dashboard_metrics()

    cols = st.columns(4)

    cols[0].metric(
        t("completed", language),
        metrics["tasks_completed"],
    )

    cols[1].metric(
        t("pending", language),
        metrics["tasks_pending"],
    )

    cols[2].metric(
        t("taken", language),
        metrics["medicines_taken"],
    )

    cols[3].metric(
        t("compliance", language),
        f"{metrics['compliance']}%",
    )

    if st.button(
        t("generate_summary", language),
        type="primary",
    ):
        with st.spinner(
            t("thinking", language)
        ):
            try:
                st.session_state[
                    "last_summary"
                ] = generate_summary(
                    language
                )

                st.session_state[
                    "last_summary_language"
                ] = language

            except Exception as error:
                st.error(
                    str(error)
                )

    response = st.session_state.get(
        "last_summary"
    )

    response_language = st.session_state.get(
        "last_summary_language"
    )

    if (
        response is not None
        and response_language == language
    ):
        render_structured_response(
            response,
            language,
        )

    elif response is not None:
        st.info(
            (
                "Generate a new summary after "
                "changing the language."
            )
            if language == "en"
            else (
                "أنشئ ملخصًا جديدًا "
                "بعد تغيير اللغة."
            )
        )

    st.divider()

    st.subheader(
        (
            "📥 Export daily status"
            if language == "en"
            else "📥 تصدير حالة اليوم"
        )
    )

    st.caption(
        (
            "Download today's medicines and routine "
            "tasks as a CSV file."
        )
        if language == "en"
        else (
            "حمّلي بيانات أدوية ومهام اليوم "
            "في ملف CSV."
        )
    )

    csv_data = _build_daily_csv(
        language
    )

    st.download_button(
        label=(
            "⬇️ Export daily status as CSV"
            if language == "en"
            else "⬇️ تصدير حالة اليوم كملف CSV"
        ),
        data=csv_data,
        file_name="memorymate_daily_status.csv",
        mime="text/csv",
        use_container_width=True,
    )