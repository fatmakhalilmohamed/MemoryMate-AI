"""Analytics calculated from the local SQLite database."""

from __future__ import annotations

from typing import Any

from database.connection import database_connection


def get_dashboard_metrics() -> dict[str, Any]:
    with database_connection() as connection:
        medicines_total = connection.execute("SELECT COUNT(*) AS c FROM medicines").fetchone()["c"]
        medicines_taken = connection.execute("SELECT COUNT(*) AS c FROM medicines WHERE lower(status)='taken'").fetchone()["c"]
        tasks_total = connection.execute("SELECT COUNT(*) AS c FROM routine_tasks").fetchone()["c"]
        tasks_completed = connection.execute("SELECT COUNT(*) AS c FROM routine_tasks WHERE lower(status)='completed'").fetchone()["c"]
        documents = connection.execute("SELECT COUNT(*) AS c FROM documents").fetchone()["c"]
        questions = connection.execute("SELECT COUNT(*) AS c FROM chat_history WHERE role='user'").fetchone()["c"]
    total_actions = medicines_total + tasks_total
    done_actions = medicines_taken + tasks_completed
    compliance = round((done_actions / total_actions) * 100, 1) if total_actions else 0.0
    return {
        "medicines_total": medicines_total,
        "medicines_taken": medicines_taken,
        "medicines_pending": medicines_total - medicines_taken,
        "tasks_total": tasks_total,
        "tasks_completed": tasks_completed,
        "tasks_pending": tasks_total - tasks_completed,
        "documents": documents,
        "questions": questions,
        "compliance": compliance,
    }


def get_status_chart_data() -> list[dict[str, Any]]:
    metrics = get_dashboard_metrics()
    return [
        {"category": "Medicines taken", "value": metrics["medicines_taken"]},
        {"category": "Medicines pending", "value": metrics["medicines_pending"]},
        {"category": "Tasks completed", "value": metrics["tasks_completed"]},
        {"category": "Tasks pending", "value": metrics["tasks_pending"]},
    ]
