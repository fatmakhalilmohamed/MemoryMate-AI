"""Bilingual in-app notifications page with optional sound alerts."""

from __future__ import annotations

import streamlit as st

from localization import t
from services.notification_service import (
    delete_notification,
    list_notifications,
    mark_all_notifications_read,
    mark_notification_read,
    sync_today_notifications,
    unread_count,
)
from utils.notification_sound import (
    disable_notification_sound,
    enable_notification_sound,
    is_notification_sound_enabled,
    play_notification_sound,
)
from utils.session import Session


NOTIFICATION_ICONS = {
    "medicine": "💊",
    "routine": "📌",
    "appointment": "📅",
}


def _render_sound_controls(
    language: str,
) -> None:
    """Display enable, disable, and test controls for alert sound."""

    enabled = is_notification_sound_enabled()

    st.subheader(
        (
            "🔊 Notification sound"
            if language == "en"
            else "🔊 صوت التنبيهات"
        )
    )

    st.caption(
        (
            "Keep the MemoryMate browser tab open. "
            "The sound plays once when an unread reminder "
            "reaches its scheduled time."
        )
        if language == "en"
        else (
            "اتركي تبويب MemoryMate مفتوحًا. "
            "سيصدر الصوت مرة واحدة عندما يحين "
            "وقت تنبيه غير مقروء."
        )
    )

    status_column, action_column, test_column = st.columns(
        [2, 1, 1],
        vertical_alignment="center",
    )

    with status_column:
        if enabled:
            st.success(
                (
                    "Sound is enabled for this browser session."
                    if language == "en"
                    else "الصوت مفعّل في جلسة المتصفح الحالية."
                )
            )

        else:
            st.info(
                (
                    "Sound is currently disabled."
                    if language == "en"
                    else "الصوت غير مفعّل حاليًا."
                )
            )

    with action_column:
        if enabled:
            disable_clicked = st.button(
                (
                    "Disable sound"
                    if language == "en"
                    else "إيقاف الصوت"
                ),
                key="disable_notification_sound",
                use_container_width=True,
            )

            if disable_clicked:
                disable_notification_sound()
                st.rerun()

        else:
            enable_clicked = st.button(
                (
                    "Enable sound"
                    if language == "en"
                    else "تفعيل الصوت"
                ),
                key="enable_notification_sound",
                type="primary",
                use_container_width=True,
            )

            if enable_clicked:
                enable_notification_sound()
                play_notification_sound(
                    force=True
                )

                st.toast(
                    (
                        "Notification sound enabled."
                        if language == "en"
                        else "تم تفعيل صوت التنبيهات."
                    )
                )

                st.rerun()

    with test_column:
        test_clicked = st.button(
            (
                "Test sound"
                if language == "en"
                else "تجربة الصوت"
            ),
            key="test_notification_sound",
            disabled=not enabled,
            use_container_width=True,
        )

        if test_clicked:
            if not play_notification_sound(
                force=True
            ):
                st.error(
                    (
                        "The notification sound file "
                        "could not be loaded."
                    )
                    if language == "en"
                    else "تعذر تحميل ملف صوت التنبيه."
                )


def show_notifications() -> None:
    """Display notifications with read and delete actions."""

    language = Session.language()

    sync_today_notifications(
        language
    )

    st.title(
        f"🔔 {t('notifications', language)}"
    )

    st.caption(
        (
            "Medicine, routine, and appointment reminders."
            if language == "en"
            else (
                "تنبيهات الأدوية والمهام "
                "والمواعيد القادمة."
            )
        )
    )

    _render_sound_controls(
        language
    )

    st.divider()

    metric_column, action_column = st.columns(
        [2, 1],
        vertical_alignment="bottom",
    )

    metric_column.metric(
        (
            "Unread notifications"
            if language == "en"
            else "التنبيهات غير المقروءة"
        ),
        unread_count(),
    )

    with action_column:
        mark_all_clicked = st.button(
            t(
                "mark_all_read",
                language,
            ),
            use_container_width=True,
        )

        if mark_all_clicked:
            mark_all_notifications_read()
            st.rerun()

    unread_only = st.toggle(
        (
            "Show unread only"
            if language == "en"
            else "عرض غير المقروء فقط"
        ),
        value=False,
        key="notifications_unread_only",
    )

    notifications = list_notifications(
        unread_only=unread_only,
        language=language,
    )

    if not notifications:
        st.info(
            t(
                "no_notifications",
                language,
            )
        )
        return

    for notification in notifications:
        notification_id = int(
            notification["id"]
        )

        icon = NOTIFICATION_ICONS.get(
            str(
                notification.get(
                    "kind",
                    "",
                )
            ).lower(),
            "🔔",
        )

        is_read = bool(
            notification.get(
                "is_read"
            )
        )

        with st.container(
            border=True,
        ):
            st.subheader(
                f"{icon} "
                f"{notification.get('title', '')}"
            )

            st.write(
                notification.get(
                    "message",
                    "",
                )
            )

            if notification.get(
                "display_scheduled_for"
            ):
                st.caption(
                    f"🕐 {t('time', language)}: "
                    f"{notification['display_scheduled_for']}"
                )

            read_column, delete_column = st.columns(
                [1, 1],
                vertical_alignment="center",
            )

            with read_column:
                if is_read:
                    st.caption(
                        (
                            "✅ Read"
                            if language == "en"
                            else "✅ مقروء"
                        )
                    )

                else:
                    read_clicked = st.button(
                        t(
                            "mark_read",
                            language,
                        ),
                        key=(
                            f"read_notification_"
                            f"{notification_id}"
                        ),
                        use_container_width=True,
                    )

                    if read_clicked:
                        mark_notification_read(
                            notification_id
                        )

                        st.rerun()

            with delete_column:
                confirm_delete = st.checkbox(
                    (
                        "Confirm delete"
                        if language == "en"
                        else "تأكيد الحذف"
                    ),
                    key=(
                        f"confirm_delete_notification_"
                        f"{notification_id}"
                    ),
                )

                delete_clicked = st.button(
                    (
                        "🗑️ Delete notification"
                        if language == "en"
                        else "🗑️ حذف التنبيه"
                    ),
                    key=(
                        f"delete_notification_"
                        f"{notification_id}"
                    ),
                    use_container_width=True,
                    disabled=not confirm_delete,
                )

                if delete_clicked:
                    deleted = delete_notification(
                        notification_id
                    )

                    if deleted:
                        st.toast(
                            (
                                "Notification deleted."
                                if language == "en"
                                else "تم حذف التنبيه."
                            )
                        )

                        st.rerun()

                    else:
                        st.error(
                            (
                                "The notification could not be deleted."
                                if language == "en"
                                else "تعذر حذف التنبيه."
                            )
                        )