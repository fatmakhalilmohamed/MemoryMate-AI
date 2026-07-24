"""Database-backed patient profile service."""

from __future__ import annotations

import json
from typing import Any

from database.connection import database_connection


def load_patient() -> dict[str, Any]:
    with database_connection() as connection:
        row = connection.execute("SELECT * FROM patients WHERE id = 1").fetchone()
    if row is None:
        return {}
    patient = dict(row)
    patient["medical_conditions"] = json.loads(patient.pop("medical_conditions_json", "[]"))
    patient["allergies"] = json.loads(patient.pop("allergies_json", "[]"))
    return patient


def update_patient(patient_data: dict[str, Any]) -> None:
    with database_connection() as connection:
        connection.execute(
            """UPDATE patients SET name=?, age=?, gender=?, doctor=?, emergency_contact=?,
               blood_type=?, medical_conditions_json=?, allergies_json=?, updated_at=CURRENT_TIMESTAMP
               WHERE id=1""",
            (
                str(patient_data.get("name", "Patient")),
                patient_data.get("age"),
                str(patient_data.get("gender", "")),
                str(patient_data.get("doctor", "")),
                str(patient_data.get("emergency_contact", "")),
                str(patient_data.get("blood_type", "")),
                json.dumps(patient_data.get("medical_conditions", []), ensure_ascii=False),
                json.dumps(patient_data.get("allergies", []), ensure_ascii=False),
            ),
        )


def get_patient_name() -> str:
    return str(load_patient().get("name", "Patient"))


def get_doctor() -> str:
    return str(load_patient().get("doctor", "Not specified"))


def get_emergency_contact() -> str:
    return str(load_patient().get("emergency_contact", "Not specified"))
