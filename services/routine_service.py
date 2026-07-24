"""Database-backed daily routine service."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from database.connection import database_connection


def _time_key(
    item: dict[str, Any],
):
    """Return a sortable time value for a routine task."""

    try:
        return datetime.strptime(
            str(
                item.get(
                    "time",
                    "",
                )
            ),
            "%I:%M %p",
        ).time()

    except ValueError:
        return datetime.max.time()


def get_today_routine() -> list[dict[str, Any]]:
    """Return all routine tasks sorted by time."""

    with database_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM routine_tasks
            ORDER BY id
            """
        ).fetchall()

    return sorted(
        (
            dict(row)
            for row in rows
        ),
        key=_time_key,
    )


def load_routine() -> list[dict[str, Any]]:
    """Return the current routine tasks."""

    return get_today_routine()


def mark_task_completed(
    task: int | str,
) -> bool:
    """Mark a task as completed."""

    completed_at = datetime.now().isoformat(
        timespec="seconds"
    )

    with database_connection() as connection:
        if isinstance(
            task,
            int,
        ):
            cursor = connection.execute(
                """
                UPDATE routine_tasks
                SET status = 'Completed',
                    completed_at = ?
                WHERE id = ?
                """,
                (
                    completed_at,
                    task,
                ),
            )

        else:
            cursor = connection.execute(
                """
                UPDATE routine_tasks
                SET status = 'Completed',
                    completed_at = ?
                WHERE lower(task) = lower(?)
                """,
                (
                    completed_at,
                    task.strip(),
                ),
            )

        connection.commit()

    return cursor.rowcount > 0


def mark_task_pending(
    task: int | str,
) -> bool:
    """Return a task to pending status."""

    with database_connection() as connection:
        if isinstance(
            task,
            int,
        ):
            cursor = connection.execute(
                """
                UPDATE routine_tasks
                SET status = 'Pending',
                    completed_at = NULL
                WHERE id = ?
                """,
                (task,),
            )

        else:
            cursor = connection.execute(
                """
                UPDATE routine_tasks
                SET status = 'Pending',
                    completed_at = NULL
                WHERE lower(task) = lower(?)
                """,
                (
                    task.strip(),
                ),
            )

        connection.commit()

    return cursor.rowcount > 0


def get_completed_tasks() -> list[dict[str, Any]]:
    """Return completed routine tasks."""

    return [
        task
        for task in get_today_routine()
        if str(
            task.get(
                "status",
                "",
            )
        ).lower()
        == "completed"
    ]


def get_pending_tasks() -> list[dict[str, Any]]:
    """Return routine tasks that are not completed."""

    return [
        task
        for task in get_today_routine()
        if str(
            task.get(
                "status",
                "",
            )
        ).lower()
        != "completed"
    ]


def reset_routine_statuses() -> None:
    """Reset all routine tasks to pending."""

    with database_connection() as connection:
        connection.execute(
            """
            UPDATE routine_tasks
            SET status = 'Pending',
                completed_at = NULL
            """
        )

        connection.commit()

def delete_routine_task(
    task_id: int,
) -> bool:
    """Delete one routine task and all related notifications."""

    with database_connection() as connection:
        connection.execute(
            """
            DELETE FROM notifications
            WHERE unique_key LIKE ?
            """,
            (
                f"task:%:{task_id}",
            ),
        )

        cursor = connection.execute(
            """
            DELETE FROM routine_tasks
            WHERE id = ?
            """,
            (
                task_id,
            ),
        )

        connection.commit()

    return cursor.rowcount > 0