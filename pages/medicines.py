"""Bilingual medicine schedule with undo, delete, and localization."""

from __future__ import annotations

import streamlit as st

from localization import format_time, t
from services.medicine_localization_service import (
    localize_medicine_record,
)
from services.medicine_service import (
    delete_medicine,
    get_today_medicines,
    mark_as_pending,
    mark_as_taken,
)
from utils.session import Session


def show_medicines() -> None:
    """Display medicines with take, undo, and delete actions."""

    language = Session.language()

    st.title(
        f"💊 {t('medicines', language)}"
    )

    st.caption(
        (
            "Always follow the prescription and your doctor's "
            "instructions. Do not change a dose without medical advice."
        )
        if language == "en"
        else (
            "اتبع الوصفة وتعليمات الطبيب دائمًا، "
            "ولا تغيّر الجرعة دون استشارة الطبيب."
        )
    )

    st.info(
        t(
            "daily_reset_note",
            language,
        )
    )

    medicines = get_today_medicines()

    if not medicines:
        st.info(
            t(
                "no_medicines",
                language,
            )
        )
        return

    for medicine in medicines:
        medicine_id = int(
            medicine["id"]
        )

        display_medicine = localize_medicine_record(
            medicine,
            language,
        )

        taken = (
            str(
                medicine.get(
                    "status",
                    "",
                )
            ).lower()
            == "taken"
        )

        name = str(
            display_medicine.get(
                "name",
                "",
            )
        ).strip()

        time_text = format_time(
            medicine.get(
                "time",
                "",
            ),
            language,
        )

        dosage = str(
            display_medicine.get(
                "dosage",
                "",
            )
        ).strip()

        instructions = str(
            display_medicine.get(
                "instructions",
                "",
            )
        ).strip()

        details_column, actions_column = st.columns(
            [4, 1.4],
            vertical_alignment="center",
        )

        # -----------------------------------------------------
        # Medicine information
        # -----------------------------------------------------
        with details_column:
            status_text = (
                t("taken", language)
                if taken
                else t("pending", language)
            )

            message = (
                f"**{name}**\n\n"
                f"🕐 {t('time', language)}: {time_text}\n\n"
                f"{t('status', language)}: {status_text}"
            )

            if dosage:
                dose_label = (
                    "Dose"
                    if language == "en"
                    else "الجرعة"
                )

                message += (
                    f"\n\n"
                    f"{dose_label}: {dosage}"
                )

            if instructions:
                instructions_label = (
                    "Instructions"
                    if language == "en"
                    else "التعليمات"
                )

                message += (
                    f"\n\n"
                    f"{instructions_label}: "
                    f"{instructions}"
                )

            if taken:
                st.success(
                    message
                )
            else:
                st.warning(
                    message
                )

        # -----------------------------------------------------
        # Medicine actions
        # -----------------------------------------------------
        with actions_column:
            if taken:
                undo_clicked = st.button(
                    f"↩️ {t('undo', language)}",
                    key=(
                        f"medicine_undo_"
                        f"{medicine_id}"
                    ),
                    use_container_width=True,
                )

                if undo_clicked:
                    mark_as_pending(
                        medicine_id
                    )

                    st.toast(
                        (
                            "Medicine returned to pending."
                            if language == "en"
                            else "تم إلغاء تسجيل الدواء."
                        )
                    )

                    st.rerun()

            else:
                take_clicked = st.button(
                    t(
                        "mark_taken",
                        language,
                    ),
                    key=(
                        f"medicine_take_"
                        f"{medicine_id}"
                    ),
                    type="primary",
                    use_container_width=True,
                )

                if take_clicked:
                    mark_as_taken(
                        medicine_id
                    )

                    st.toast(
                        (
                            "Medicine marked as taken."
                            if language == "en"
                            else "تم تسجيل أخذ الدواء."
                        )
                    )

                    st.rerun()

            st.divider()

            confirm_delete = st.checkbox(
                (
                    "Confirm delete"
                    if language == "en"
                    else "تأكيد الحذف"
                ),
                key=(
                    f"confirm_delete_medicine_"
                    f"{medicine_id}"
                ),
            )

            delete_clicked = st.button(
                (
                    "🗑️ Delete medicine"
                    if language == "en"
                    else "🗑️ حذف الدواء"
                ),
                key=(
                    f"delete_medicine_"
                    f"{medicine_id}"
                ),
                use_container_width=True,
                disabled=not confirm_delete,
            )

            if delete_clicked:
                deleted = delete_medicine(
                    medicine_id
                )

                if deleted:
                    st.toast(
                        (
                            "Medicine deleted permanently."
                            if language == "en"
                            else "تم حذف الدواء نهائيًا."
                        )
                    )

                    st.rerun()

                else:
                    st.error(
                        (
                            "The medicine could not be deleted."
                            if language == "en"
                            else "تعذر حذف الدواء."
                        )
                    )

        st.divider()