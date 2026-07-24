"""Database records for uploaded and indexed documents."""

from __future__ import annotations

from typing import Any

from database.connection import database_connection


def record_document(
    filename: str,
    stored_path: str,
    chunk_count: int,
    status: str = "indexed",
) -> int:
    """Create or update one indexed-document record."""

    with database_connection() as connection:
        connection.execute(
            """
            INSERT INTO documents (
                filename,
                stored_path,
                chunk_count,
                status
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(stored_path) DO UPDATE SET
                filename = excluded.filename,
                chunk_count = excluded.chunk_count,
                status = excluded.status,
                uploaded_at = CURRENT_TIMESTAMP
            """,
            (
                filename,
                stored_path,
                chunk_count,
                status,
            ),
        )

        row = connection.execute(
            "SELECT id FROM documents WHERE stored_path = ?",
            (stored_path,),
        ).fetchone()

    return int(row["id"])


def get_document(document_id: int) -> dict[str, Any] | None:
    """Return one indexed document by its database ID."""

    with database_connection() as connection:
        row = connection.execute(
            "SELECT * FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

    return dict(row) if row is not None else None


def list_documents() -> list[dict[str, Any]]:
    """Return indexed documents, newest first."""

    with database_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM documents ORDER BY uploaded_at DESC"
        ).fetchall()

    return [dict(row) for row in rows]


def delete_document_record(document_id: int) -> bool:
    """Delete one document row and report whether it existed."""

    with database_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM documents WHERE id = ?",
            (document_id,),
        )

    return cursor.rowcount > 0
