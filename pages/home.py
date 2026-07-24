"""Bilingual home dashboard."""

from __future__ import annotations

import streamlit as st

from localization import format_date, format_time, t, translate_value
from services.analytics_service import get_dashboard_metrics
from services.appointment_service import get_next_appointment
from services.medicine_localization_service import localize_medicine_name
from services.medicine_service import get_today_medicines
from services.patient_service import load_patient
from services.routine_service import get_today_routine
from utils.session import Session


def _translated_list(values: object, language: str) -> str:
    if not isinstance(values, list) or not values:
        return "-"
    return "، ".join(translate_value(value, language) for value in values)


def show_home() -> None:
    language = Session.language()
    patient = load_patient()
    medicines = get_today_medicines()
    routine = get_today_routine()
    appointment = get_next_appointment()
    metrics = get_dashboard_metrics()

    patient_name = translate_value(patient.get("name", "Patient"), language)
    doctor_name = translate_value(patient.get("doctor", "-"), language)

    st.title(f"🧠 {t('app_name', language)}")
    st.caption(t("tagline", language))
    st.header(t("welcome", language, name=patient_name))
    st.info(t("today_is", language, date=format_date(None, language)))

    metric_cols = st.columns(4)
    metric_cols[0].metric(t("taken", language), metrics["medicines_taken"])
    metric_cols[1].metric(t("completed", language), metrics["tasks_completed"])
    metric_cols[2].metric(
        t("pending", language),
        metrics["medicines_pending"] + metrics["tasks_pending"],
    )
    metric_cols[3].metric(t("compliance", language), f"{metrics['compliance']}%")

    profile_col, appointment_col = st.columns(2, gap="large")
    with profile_col:
        st.subheader(f"👤 {t('patient_profile', language)}")
        st.write(f"**{t('name', language)}:** {patient_name}")
        st.write(f"**{t('age', language)}:** {patient.get('age', '-')}")
        st.write(f"**{t('gender', language)}:** {translate_value(patient.get('gender', '-'), language)}")
        st.write(f"**{t('doctor', language)}:** {doctor_name}")
        st.write(f"**{t('emergency_contact', language)}:** {patient.get('emergency_contact', '-')}")
        st.write(f"**{t('blood_type', language)}:** {patient.get('blood_type', '-')}")
        st.write(
            f"**{t('medical_conditions', language)}:** "
            f"{_translated_list(patient.get('medical_conditions'), language)}"
        )
        st.write(
            f"**{t('allergies', language)}:** "
            f"{_translated_list(patient.get('allergies'), language)}"
        )

    with appointment_col:
        st.subheader(f"📅 {t('next_appointment', language)}")
        if appointment:
            title = translate_value(appointment.get("title", ""), language)
            location = translate_value(appointment.get("location", ""), language)
            message = (
                f"**{title}**\n\n"
                f"📅 {format_date(appointment.get('date'), language)}\n\n"
                f"🕐 {format_time(appointment.get('time'), language)}\n\n"
                f"📍 {location}"
            )
            st.success(message)
        else:
            st.info(t("no_upcoming_appointment", language))

    medicine_col, routine_col = st.columns(2, gap="large")
    with medicine_col:
        st.subheader(f"💊 {t('todays_medicines', language)}")
        if not medicines:
            st.info(t("no_medicines", language))
        for medicine in medicines:
            taken = str(medicine.get("status", "")).lower() == "taken"
            icon = "✅" if taken else "⏰"
            name = localize_medicine_name(medicine.get("name", ""), language)
            time_text = format_time(medicine.get("time", ""), language)
            status = t("taken", language) if taken else t("pending", language)
            st.write(f"{icon} **{name}** — {time_text} · {status}")

    with routine_col:
        st.subheader(f"📌 {t('todays_tasks', language)}")
        if not routine:
            st.info(t("no_tasks", language))
        for task in routine:
            completed = str(task.get("status", "")).lower() == "completed"
            icon = "✅" if completed else "📌"
            name = translate_value(task.get("task", ""), language)
            time_text = format_time(task.get("time", ""), language)
            status = t("completed", language) if completed else t("pending", language)
            st.write(f"{icon} **{name}** — {time_text} · {status}")

    st.caption(t("daily_reset_note", language))
