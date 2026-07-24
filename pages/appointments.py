"""Bilingual appointments management page."""

from __future__ import annotations

import streamlit as st

from localization import (
    format_date,
    format_time,
    t,
    translate_value,
)
from services.appointment_service import (
    delete_appointment,
    load_appointments,
)
from utils.session import Session


def show_appointments() -> None:
    """Display and delete saved appointments."""

    language = Session.language()

    page_title = (
        "Appointments"
        if language == "en"
        else "المواعيد"
    )

    st.title(
        f"📅 {page_title}"
    )

    st.caption(
        (
            "View and manage the appointments saved "
            "in the MemoryMate database."
        )
        if language == "en"
        else (
            "عرض وإدارة المواعيد المحفوظة "
            "في قاعدة بيانات MemoryMate."
        )
    )

    appointments = load_appointments()

    if not appointments:
        st.info(
            (
                "No appointments are saved."
                if language == "en"
                else "لا توجد مواعيد محفوظة."
            )
        )

        return

    for appointment in appointments:
        appointment_id = int(
            appointment["id"]
        )

        title = translate_value(
            appointment.get(
                "title",
                "Appointment",
            ),
            language,
        )

        date_text = format_date(
            appointment.get(
                "date",
                "",
            ),
            language,
        )

        time_text = format_time(
            appointment.get(
                "time",
                "",
            ),
            language,
        )

        location = translate_value(
            appointment.get(
                "location",
                "",
            ),
            language,
        )

        status = translate_value(
            appointment.get(
                "status",
                "Scheduled",
            ),
            language,
        )

        with st.container(
            border=True,
        ):
            details_column, actions_column = st.columns(
                [4, 1.5],
                vertical_alignment="center",
            )

            with details_column:
                st.subheader(
                    f"📅 {title}"
                )

                st.write(
                    (
                        f"**Date:** {date_text}"
                        if language == "en"
                        else f"**التاريخ:** {date_text}"
                    )
                )

                st.write(
                    (
                        f"**Time:** {time_text}"
                        if language == "en"
                        else f"**الوقت:** {time_text}"
                    )
                )

                if location:
                    st.write(
                        (
                            f"**Location:** {location}"
                            if language == "en"
                            else f"**المكان:** {location}"
                        )
                    )

                st.write(
                    (
                        f"**Status:** {status}"
                        if language == "en"
                        else f"**الحالة:** {status}"
                    )
                )

            with actions_column:
                confirm_delete = st.checkbox(
                    (
                        "Confirm delete"
                        if language == "en"
                        else "تأكيد الحذف"
                    ),
                    key=(
                        f"confirm_delete_appointment_"
                        f"{appointment_id}"
                    ),
                )

                delete_clicked = st.button(
                    (
                        "🗑️ Delete appointment"
                        if language == "en"
                        else "🗑️ حذف الموعد"
                    ),
                    key=(
                        f"delete_appointment_"
                        f"{appointment_id}"
                    ),
                    use_container_width=True,
                    disabled=not confirm_delete,
                )

                if delete_clicked:
                    deleted = delete_appointment(
                        appointment_id
                    )

                    if deleted:
                        st.toast(
                            (
                                "Appointment deleted."
                                if language == "en"
                                else "تم حذف الموعد."
                            )
                        )

                        st.rerun()

                    else:
                        st.error(
                            (
                                "The appointment could not be deleted."
                                if language == "en"
                                else "تعذر حذف الموعد."
                            )
                        )