"""Bilingual daily routine with undo and delete support."""

from __future__ import annotations

import streamlit as st

from localization import format_time, t, translate_value
from services.routine_service import (
    delete_routine_task,
    get_today_routine,
    mark_task_completed,
    mark_task_pending,
)
from utils.session import Session


def show_routine() -> None:
    """Display daily routine tasks with complete, undo, and delete actions."""

    language = Session.language()

    st.title(
        f"📅 {t('routine', language)}"
    )

    st.info(
        t(
            "daily_reset_note",
            language,
        )
    )

    routine = get_today_routine()

    if not routine:
        st.info(
            t(
                "no_tasks",
                language,
            )
        )
        return

    for task in routine:
        task_id = int(
            task["id"]
        )

        completed = (
            str(
                task.get(
                    "status",
                    "",
                )
            ).lower()
            == "completed"
        )

        name = translate_value(
            task.get(
                "task",
                "",
            ),
            language,
        )

        time_text = format_time(
            task.get(
                "time",
                "",
            ),
            language,
        )

        details_column, actions_column = st.columns(
            [4, 1.4],
            vertical_alignment="center",
        )

        # -----------------------------------------------------
        # Task information
        # -----------------------------------------------------
        with details_column:
            status_text = (
                t("completed", language)
                if completed
                else t("pending", language)
            )

            message = (
                f"**{name}**\n\n"
                f"🕐 {t('time', language)}: {time_text}\n\n"
                f"{t('status', language)}: {status_text}"
            )

            if completed:
                st.success(
                    message
                )
            else:
                st.info(
                    message
                )

        # -----------------------------------------------------
        # Task actions
        # -----------------------------------------------------
        with actions_column:
            if completed:
                undo_clicked = st.button(
                    f"↩️ {t('undo', language)}",
                    key=(
                        f"task_undo_"
                        f"{task_id}"
                    ),
                    use_container_width=True,
                )

                if undo_clicked:
                    mark_task_pending(
                        task_id
                    )

                    st.toast(
                        (
                            "Task returned to pending."
                            if language == "en"
                            else "تم إلغاء إكمال المهمة."
                        )
                    )

                    st.rerun()

            else:
                complete_clicked = st.button(
                    t(
                        "mark_complete",
                        language,
                    ),
                    key=(
                        f"task_complete_"
                        f"{task_id}"
                    ),
                    type="primary",
                    use_container_width=True,
                )

                if complete_clicked:
                    mark_task_completed(
                        task_id
                    )

                    st.toast(
                        (
                            "Task marked as completed."
                            if language == "en"
                            else "تم تسجيل إكمال المهمة."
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
                    f"confirm_delete_task_"
                    f"{task_id}"
                ),
            )

            delete_clicked = st.button(
                (
                    "🗑️ Delete task"
                    if language == "en"
                    else "🗑️ حذف المهمة"
                ),
                key=(
                    f"delete_task_"
                    f"{task_id}"
                ),
                use_container_width=True,
                disabled=not confirm_delete,
            )

            if delete_clicked:
                deleted = delete_routine_task(
                    task_id
                )

                if deleted:
                    st.toast(
                        (
                            "Task deleted permanently."
                            if language == "en"
                            else "تم حذف المهمة نهائيًا."
                        )
                    )

                    st.rerun()

                else:
                    st.error(
                        (
                            "The task could not be deleted."
                            if language == "en"
                            else "تعذر حذف المهمة."
                        )
                    )

        st.divider()