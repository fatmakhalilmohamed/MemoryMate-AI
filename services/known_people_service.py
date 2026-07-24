"""Known-people database operations for the face-recognition demo."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from database.connection import database_connection


def add_known_person(name: str, relationship: str, image_path: str, embedding_path: str) -> int:
    with database_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO known_people (name, relationship, image_path, embedding_path) VALUES (?, ?, ?, ?)",
            (name.strip(), relationship.strip(), image_path, embedding_path),
        )
    return int(cursor.lastrowid)


def list_known_people() -> list[dict[str, Any]]:
    with database_connection() as connection:
        rows = connection.execute("SELECT * FROM known_people ORDER BY name").fetchall()
    return [dict(row) for row in rows]
def update_known_person(
    person_id: int,
    name: str,
    relationship: str,
) -> bool:
    """Update a registered person's name and relationship."""

    cleaned_name = name.strip()
    cleaned_relationship = relationship.strip()

    if not cleaned_name or not cleaned_relationship:
        return False

    with database_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE known_people
            SET name = ?, relationship = ?
            WHERE id = ?
            """,
            (
                cleaned_name,
                cleaned_relationship,
                person_id,
            ),
        )

    return cursor.rowcount > 0


def delete_known_person(person_id: int) -> bool:
    with database_connection() as connection:
        row = connection.execute(
            "SELECT image_path, embedding_path FROM known_people WHERE id=?",
            (person_id,),
        ).fetchone()
        if row is None:
            return False
        connection.execute("DELETE FROM known_people WHERE id=?", (person_id,))

    for raw_path in (row["image_path"], row["embedding_path"]):
        try:
            Path(str(raw_path)).unlink(missing_ok=True)
        except OSError:
            pass
    return True
