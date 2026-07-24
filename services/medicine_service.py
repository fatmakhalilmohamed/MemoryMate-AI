"""Database-backed medicine schedule service."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Iterable

from database.connection import database_connection


def _time_key(item: dict[str, Any]):
    value = str(item.get("time", ""))
    for format_string in ("%I:%M %p", "%H:%M"):
        try:
            return datetime.strptime(value, format_string).time()
        except ValueError:
            continue
    return datetime.max.time()


def _normal_name(value: object) -> str:
    return re.sub(
        r"[^a-z0-9\u0600-\u06ff]+",
        "",
        str(value or "").casefold(),
    )


def normalize_medicine_time(value: object) -> str:
    """Normalize common 12-hour and 24-hour time formats for storage."""

    text = re.sub(r"\s+", " ", str(value or "").strip().upper())
    for format_string in ("%I:%M %p", "%I:%M%p", "%H:%M"):
        try:
            parsed = datetime.strptime(text, format_string)
            return parsed.strftime("%I:%M %p")
        except ValueError:
            continue
    raise ValueError(f"Invalid medicine time: {value}")


def get_today_medicines() -> list[dict[str, Any]]:
    with database_connection() as connection:
        rows = connection.execute("SELECT * FROM medicines ORDER BY id").fetchall()
    return sorted((dict(row) for row in rows), key=_time_key)


def load_medicines() -> list[dict[str, Any]]:
    return get_today_medicines()


def medicine_exists(name: object, time: object) -> bool:
    """Return True when the same medicine name and time already exist."""

    normalized_name = _normal_name(name)
    normalized_time = normalize_medicine_time(time)

    for medicine in get_today_medicines():
        if (
            _normal_name(medicine.get("name")) == normalized_name
            and normalize_medicine_time(medicine.get("time")) == normalized_time
        ):
            return True
    return False


def add_medicine(
    name: object,
    time: object,
    dosage: object = "",
    instructions: object = "",
) -> dict[str, Any]:
    """Add one confirmed medicine as Pending, unless it is a duplicate."""

    clean_name = re.sub(r"\s+", " ", str(name or "").strip())
    clean_time = normalize_medicine_time(time)
    clean_dosage = re.sub(r"\s+", " ", str(dosage or "").strip())
    clean_instructions = re.sub(r"\s+", " ", str(instructions or "").strip())

    if not clean_name:
        return {"added": False, "reason": "missing_name", "name": clean_name, "time": clean_time}

    if medicine_exists(clean_name, clean_time):
        return {"added": False, "reason": "duplicate", "name": clean_name, "time": clean_time}

    with database_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO medicines (
                patient_id,
                name,
                time,
                dosage,
                instructions,
                status,
                taken_at
            )
            VALUES (1, ?, ?, ?, ?, 'Pending', NULL)
            """,
            (clean_name, clean_time, clean_dosage, clean_instructions),
        )

    return {
        "added": True,
        "reason": "added",
        "id": int(cursor.lastrowid),
        "name": clean_name,
        "time": clean_time,
    }


def add_confirmed_medicines(candidates: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Add selected preview rows and summarize added, duplicate, and invalid rows."""

    results: list[dict[str, Any]] = []
    for candidate in candidates:
        try:
            result = add_medicine(
                name=candidate.get("name", ""),
                time=candidate.get("time", ""),
                dosage=candidate.get("dosage", ""),
                instructions=candidate.get("instructions", ""),
            )
        except ValueError:
            result = {
                "added": False,
                "reason": "invalid_time",
                "name": str(candidate.get("name", "")),
                "time": str(candidate.get("time", "")),
            }
        results.append(result)

    return {
        "added": sum(1 for result in results if result.get("added")),
        "duplicates": sum(1 for result in results if result.get("reason") == "duplicate"),
        "invalid": sum(
            1
            for result in results
            if result.get("reason") in {"invalid_time", "missing_name"}
        ),
        "results": results,
    }


def mark_as_taken(medicine: int | str) -> bool:
    with database_connection() as connection:
        if isinstance(medicine, int):
            cursor = connection.execute(
                "UPDATE medicines SET status='Taken', taken_at=? WHERE id=?",
                (datetime.now().isoformat(timespec="seconds"), medicine),
            )
        else:
            cursor = connection.execute(
                "UPDATE medicines SET status='Taken', taken_at=? WHERE lower(name)=lower(?)",
                (datetime.now().isoformat(timespec="seconds"), medicine.strip()),
            )
    return cursor.rowcount > 0


def mark_as_pending(medicine: int | str) -> bool:
    with database_connection() as connection:
        if isinstance(medicine, int):
            cursor = connection.execute(
                "UPDATE medicines SET status='Pending', taken_at=NULL WHERE id=?",
                (medicine,),
            )
        else:
            cursor = connection.execute(
                "UPDATE medicines SET status='Pending', taken_at=NULL WHERE lower(name)=lower(?)",
                (medicine.strip(),),
            )
    return cursor.rowcount > 0


def reset_medicine_statuses() -> None:
    with database_connection() as connection:
        connection.execute("UPDATE medicines SET status='Pending', taken_at=NULL")

        def delete_medicine(
                medicine_id: int,
        ) -> bool:
            """Delete one medicine from SQLite."""

            with database_connection() as connection:
                cursor = connection.execute(
                    """
                    DELETE
                    FROM medicines
                    WHERE id = ?
                    """,
                    (medicine_id,),
                )

            return cursor.rowcount > 0

def delete_medicine(
    medicine_id: int,
) -> bool:
    """Delete one medicine and all related notifications."""

    with database_connection() as connection:
        connection.execute(
            """
            DELETE FROM notifications
            WHERE unique_key LIKE ?
            """,
            (
                f"medicine:%:{medicine_id}",
            ),
        )

        cursor = connection.execute(
            """
            DELETE FROM medicines
            WHERE id = ?
            """,
            (
                medicine_id,
            ),
        )

        connection.commit()

    return cursor.rowcount > 0