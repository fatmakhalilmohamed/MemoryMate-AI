"""Test the non-UI services used by the final Streamlit application."""

from __future__ import annotations

import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TEMP_DATABASE = Path(tempfile.gettempdir()) / "memorymate_streamlit_final_test.db"
TEMP_DATABASE.unlink(missing_ok=True)
os.environ["DATABASE_PATH"] = str(TEMP_DATABASE)

from database import initialize_database
from localization import format_date, format_time, translate_value
from services.analytics_service import get_dashboard_metrics
from services.daily_reset_service import ensure_daily_reset
from services.medicine_service import get_today_medicines, mark_as_pending, mark_as_taken
from services.notification_service import list_notifications, sync_today_notifications
from services.routine_service import get_today_routine, mark_task_completed, mark_task_pending


def main() -> None:
    initialize_database()

    medicines = get_today_medicines()
    routine = get_today_routine()
    assert medicines, "No medicines were seeded."
    assert routine, "No routine tasks were seeded."

    medicine_id = int(medicines[0]["id"])
    task_id = int(routine[0]["id"])

    assert mark_as_taken(medicine_id)
    assert mark_as_pending(medicine_id)
    assert mark_task_completed(task_id)
    assert mark_task_pending(task_id)

    ensure_daily_reset(date.today())
    assert ensure_daily_reset(date.today() + timedelta(days=1))
    assert all(item["status"] == "Pending" for item in get_today_medicines())
    assert all(item["status"] == "Pending" for item in get_today_routine())

    sync_today_notifications("ar")
    notifications = list_notifications(language="ar")
    assert notifications, "Notifications were not generated."

    metrics = get_dashboard_metrics()
    assert metrics["medicines_total"] == len(medicines)
    assert metrics["tasks_total"] == len(routine)

    assert translate_value("Take Morning Walk", "ar") == "المشي الصباحي"
    assert format_time("08:00 PM", "ar").endswith("م")
    assert "2026" in format_date("2026-07-25", "ar")

    print("STREAMLIT SERVICE TEST PASSED")
    print(f"Medicines: {metrics['medicines_total']}")
    print(f"Routine tasks: {metrics['tasks_total']}")
    print(f"Notifications: {len(notifications)}")


if __name__ == "__main__":
    try:
        main()
    finally:
        TEMP_DATABASE.unlink(missing_ok=True)
