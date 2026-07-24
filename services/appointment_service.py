"""Database-backed appointment service."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from database.connection import database_connection


def load_appointments() -> list[dict[str, Any]]:
    """Return every appointment ordered by date and time."""

    with database_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM appointments
            ORDER BY date, time, id
            """
        ).fetchall()

    return [
        dict(row)
        for row in rows
    ]


def get_upcoming_appointments(
    today: date | None = None,
) -> list[dict[str, Any]]:
    """Return appointments that have not passed or been cancelled."""

    reference = today or date.today()
    result: list[dict[str, Any]] = []

    for item in load_appointments():
        try:
            item_date = datetime.strptime(
                str(
                    item["date"]
                ),
                "%Y-%m-%d",
            ).date()

        except (
            KeyError,
            TypeError,
            ValueError,
        ):
            continue

        status = str(
            item.get(
                "status",
                "",
            )
        ).strip().casefold()

        if (
            item_date >= reference
            and status != "cancelled"
        ):
            result.append(
                item
            )

    return result


def get_next_appointment(
    today: date | None = None,
) -> dict[str, Any] | None:
    """Return the nearest upcoming appointment."""

    values = get_upcoming_appointments(
        today
    )

    return (
        values[0]
        if values
        else None
    )


def add_appointment(
    title: str,
    appointment_date: str,
    appointment_time: str,
    location: str,
    status: str = "Scheduled",
) -> dict[str, Any]:
    """Add an appointment unless an identical one already exists."""

    clean_title = str(
        title
    ).strip()

    clean_date = str(
        appointment_date
    ).strip()

    clean_time = str(
        appointment_time
    ).strip()

    clean_location = str(
        location
    ).strip()

    if not clean_title:
        raise ValueError(
            "Appointment title is required."
        )

    try:
        datetime.strptime(
            clean_date,
            "%Y-%m-%d",
        )

    except ValueError as error:
        raise ValueError(
            "Appointment date must use YYYY-MM-DD."
        ) from error

    try:
        normalized_time = datetime.strptime(
            clean_time,
            "%I:%M %p",
        ).strftime(
            "%I:%M %p"
        )

    except ValueError as error:
        raise ValueError(
            "Appointment time must look like 10:30 AM."
        ) from error

    with database_connection() as connection:
        duplicate = connection.execute(
            """
            SELECT id
            FROM appointments
            WHERE lower(title) = lower(?)
              AND date = ?
              AND time = ?
            LIMIT 1
            """,
            (
                clean_title,
                clean_date,
                normalized_time,
            ),
        ).fetchone()

        if duplicate is not None:
            return {
                "added": False,
                "duplicate": True,
                "id": int(
                    duplicate["id"]
                ),
            }

        cursor = connection.execute(
            """
            INSERT INTO appointments (
                title,
                date,
                time,
                location,
                status
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                clean_title,
                clean_date,
                normalized_time,
                clean_location,
                status,
            ),
        )

        connection.commit()

        return {
            "added": True,
            "duplicate": False,
            "id": int(
                cursor.lastrowid
            ),
        }

    def delete_appointment(
            appointment_id: int,
    ) -> bool:
        """Delete an appointment and its related notifications."""

        with database_connection() as connection:
            connection.execute(
                """
                DELETE
                FROM notifications
                WHERE unique_key LIKE ?
                """,
                (
                    f"appointment:{appointment_id}:%",
                ),
            )

            cursor = connection.execute(
                """
                DELETE
                FROM appointments
                WHERE id = ?
                """,
                (
                    appointment_id,
                ),
            )

            connection.commit()

        return cursor.rowcount > 0

def delete_appointment(
    appointment_id: int,
) -> bool:
    """Delete an appointment and its related notifications."""

    with database_connection() as connection:
        # Delete the notification created for this appointment.
        connection.execute(
            """
            DELETE FROM notifications
            WHERE unique_key LIKE ?
            """,
            (
                f"appointment:{appointment_id}:%",
            ),
        )

        # Remove any dismissed-notification record related
        # to this appointment, if that table exists.
        dismissed_table = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'dismissed_notifications'
            """
        ).fetchone()

        if dismissed_table is not None:
            connection.execute(
                """
                DELETE FROM dismissed_notifications
                WHERE unique_key LIKE ?
                """,
                (
                    f"appointment:{appointment_id}:%",
                ),
            )

        cursor = connection.execute(
            """
            DELETE FROM appointments
            WHERE id = ?
            """,
            (
                appointment_id,
            ),
        )

        connection.commit()

    return cursor.rowcount > 0