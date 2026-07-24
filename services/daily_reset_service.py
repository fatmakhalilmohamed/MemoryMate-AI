"""Automatic once-per-day reset for medicine and routine status."""

from __future__ import annotations

from datetime import date

from database.connection import database_connection


def _set_state(key: str, value: str) -> None:
    with database_connection() as connection:
        connection.execute(
            """INSERT INTO app_state (key, value, updated_at)
               VALUES (?, ?, CURRENT_TIMESTAMP)
               ON CONFLICT(key) DO UPDATE SET
                   value=excluded.value,
                   updated_at=CURRENT_TIMESTAMP""",
            (key, value),
        )


def _get_state(key: str) -> str | None:
    with database_connection() as connection:
        row = connection.execute("SELECT value FROM app_state WHERE key=?", (key,)).fetchone()
    return str(row["value"]) if row is not None else None


def force_reset_today(reference_date: date | None = None) -> None:
    """Reset daily status and remove stale daily alerts."""

    today = (reference_date or date.today()).isoformat()
    with database_connection() as connection:
        connection.execute("UPDATE medicines SET status='Pending', taken_at=NULL")
        connection.execute("UPDATE routine_tasks SET status='Pending', completed_at=NULL")
        connection.execute("DELETE FROM notifications WHERE kind IN ('medicine', 'routine')")
    _set_state("last_daily_reset", today)


def ensure_daily_reset(reference_date: date | None = None) -> bool:
    """Reset once when the calendar day changes.

    Returns True only when a reset happened during this call.
    """

    today = (reference_date or date.today()).isoformat()
    last_reset = _get_state("last_daily_reset")

    if last_reset is None:
        force_reset_today(reference_date)
        return True

    if last_reset == today:
        return False

    force_reset_today(reference_date)
    return True
