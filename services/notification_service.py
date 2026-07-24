"""Localized in-app notification generation and persistence."""

from __future__ import annotations

from datetime import date
from typing import Any

from database.connection import database_connection
from localization import format_date, format_time, translate_value
from services.appointment_service import get_upcoming_appointments
from services.medicine_localization_service import localize_medicine_name
from services.medicine_service import get_today_medicines
from services.routine_service import get_today_routine

def _ensure_dismissed_table() -> None:
    """Create a table for notifications dismissed by the user."""

    with database_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS dismissed_notifications (
                unique_key TEXT PRIMARY KEY,
                dismissed_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.commit()

def _upsert(
    unique_key: str,
    kind: str,
    title: str,
    message: str,
    scheduled_for: str,
) -> None:
    """Create or update a notification unless it was dismissed."""

    _ensure_dismissed_table()

    with database_connection() as connection:
        dismissed = connection.execute(
            """
            SELECT unique_key
            FROM dismissed_notifications
            WHERE unique_key = ?
            LIMIT 1
            """,
            (unique_key,),
        ).fetchone()

        if dismissed is not None:
            return

        connection.execute(
            """
            INSERT INTO notifications (
                unique_key,
                kind,
                title,
                message,
                scheduled_for
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(unique_key) DO UPDATE SET
                kind = excluded.kind,
                title = excluded.title,
                message = excluded.message,
                scheduled_for = excluded.scheduled_for
            """,
            (
                unique_key,
                kind,
                title,
                message,
                scheduled_for,
            ),
        )

        connection.commit()


def _delete_by_key(unique_key: str) -> None:
    with database_connection() as connection:
        connection.execute("DELETE FROM notifications WHERE unique_key=?", (unique_key,))


def sync_today_notifications(
    language: str = "en",
) -> None:
    """Create current alerts and remove stale notifications."""

    language = (
        language
        if language in {"en", "ar"}
        else "en"
    )

    today = date.today().isoformat()

    with database_connection() as connection:
        # Remove notifications for medicines that were deleted.
        connection.execute(
            """
            DELETE FROM notifications
            WHERE kind = 'medicine'
              AND NOT EXISTS (
                  SELECT 1
                  FROM medicines
                  WHERE notifications.unique_key
                        LIKE 'medicine:%:' || medicines.id
              )
            """
        )

        # Remove notifications for routine tasks that were deleted.
        connection.execute(
            """
            DELETE FROM notifications
            WHERE kind = 'routine'
              AND NOT EXISTS (
                  SELECT 1
                  FROM routine_tasks
                  WHERE notifications.unique_key
                        LIKE 'task:%:' || routine_tasks.id
              )
            """
        )

        # Remove old appointments that already passed.
        connection.execute(
            """
            DELETE FROM notifications
            WHERE kind = 'appointment'
              AND scheduled_for IS NOT NULL
              AND substr(scheduled_for, 1, 10) < ?
            """,
            (
                today,
            ),
        )

        connection.commit()

    for medicine in get_today_medicines():
        key = f"medicine:{today}:{medicine['id']}"
        if str(medicine.get("status", "")).lower() == "taken":
            _delete_by_key(key)
            continue

        name = localize_medicine_name(medicine.get("name", "Medicine"), language)
        time_text = format_time(medicine.get("time", ""), language)
        if language == "ar":
            title = f"موعد الدواء: {name}"
            message = f"دواء {name} مجدول الساعة {time_text}. يرجى اتباع الوصفة الطبية."
        else:
            title = f"Medicine reminder: {name}"
            message = f"{name} is scheduled for {time_text}. Please follow the prescription."
        _upsert(key, "medicine", title, message, f"{today} {medicine.get('time', '')}")

    for task in get_today_routine():
        key = f"task:{today}:{task['id']}"
        if str(task.get("status", "")).lower() == "completed":
            _delete_by_key(key)
            continue

        name = translate_value(task.get("task", "Task"), language)
        time_text = format_time(task.get("time", ""), language)
        if language == "ar":
            title = f"تذكير بالمهمة: {name}"
            message = f"مهمة {name} مجدولة الساعة {time_text}."
        else:
            title = f"Routine reminder: {name}"
            message = f"{name} is scheduled for {time_text}."
        _upsert(key, "routine", title, message, f"{today} {task.get('time', '')}")

    for appointment in get_upcoming_appointments()[:3]:
        title_text = translate_value(appointment.get("title", "Appointment"), language)
        location = translate_value(appointment.get("location", ""), language)
        date_text = format_date(appointment.get("date", ""), language)
        time_text = format_time(appointment.get("time", ""), language)
        if language == "ar":
            title = f"موعد قادم: {title_text}"
            message = f"الموعد يوم {date_text} الساعة {time_text}"
            if location:
                message += f" في {location}"
            message += "."
        else:
            title = f"Upcoming appointment: {title_text}"
            message = f"Scheduled for {date_text} at {time_text}"
            if location:
                message += f" at {location}"
            message += "."
        _upsert(
            f"appointment:{appointment['id']}:{appointment.get('date')}",
            "appointment",
            title,
            message,
            f"{appointment.get('date')} {appointment.get('time')}",
        )


def _format_scheduled(value: object, language: str) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    date_part = text[:10]
    time_part = text[11:].strip() if len(text) > 10 else ""
    formatted_date = format_date(date_part, language)
    if not time_part:
        return formatted_date
    return f"{formatted_date} — {format_time(time_part, language)}"


def list_notifications(unread_only: bool = False, language: str = "en") -> list[dict[str, Any]]:
    query = "SELECT * FROM notifications"
    if unread_only:
        query += " WHERE is_read=0"
    query += " ORDER BY is_read, scheduled_for, created_at DESC"
    with database_connection() as connection:
        rows = connection.execute(query).fetchall()
    values: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["display_scheduled_for"] = _format_scheduled(item.get("scheduled_for"), language)
        values.append(item)
    return values


def mark_notification_read(notification_id: int) -> None:
    with database_connection() as connection:
        connection.execute("UPDATE notifications SET is_read=1 WHERE id=?", (notification_id,))


def mark_all_notifications_read() -> None:
    with database_connection() as connection:
        connection.execute("UPDATE notifications SET is_read=1")


def unread_count() -> int:
    with database_connection() as connection:
        row = connection.execute(
            "SELECT COUNT(*) AS count FROM notifications WHERE is_read=0"
        ).fetchone()
    return int(row["count"])
def delete_notification(
    notification_id: int,
) -> bool:
    """Permanently dismiss one notification."""

    _ensure_dismissed_table()

    with database_connection() as connection:
        notification = connection.execute(
            """
            SELECT unique_key
            FROM notifications
            WHERE id = ?
            """,
            (notification_id,),
        ).fetchone()

        if notification is None:
            return False

        unique_key = str(
            notification["unique_key"]
        )

        connection.execute(
            """
            INSERT OR IGNORE INTO dismissed_notifications (
                unique_key
            )
            VALUES (?)
            """,
            (unique_key,),
        )

        cursor = connection.execute(
            """
            DELETE FROM notifications
            WHERE id = ?
            """,
            (notification_id,),
        )

        connection.commit()

    return cursor.rowcount > 0