"""Create the database and seed it from the original JSON demo data."""

from __future__ import annotations

import json
from typing import Any

from database.connection import database_connection
from database.schema import SCHEMA_SQL
from utils.file_handler import FileHandler
from utils.settings import get_settings


def _load_list(path) -> list[dict[str, Any]]:
    value = FileHandler.load_json(path, default=[])
    return value if isinstance(value, list) else []


def initialize_database() -> None:
    settings = get_settings()
    with database_connection() as connection:
        connection.executescript(SCHEMA_SQL)
        existing = connection.execute("SELECT COUNT(*) AS count FROM patients").fetchone()["count"]
        if existing:
            return

        patient = FileHandler.load_json(settings.patient_data, default={})
        if not isinstance(patient, dict):
            patient = {}
        connection.execute(
            """INSERT INTO patients (
                id, name, age, gender, doctor, emergency_contact, blood_type,
                medical_conditions_json, allergies_json
            ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                str(patient.get("name", "Ahmed Hassan")),
                patient.get("age"),
                str(patient.get("gender", "")),
                str(patient.get("doctor", "")),
                str(patient.get("emergency_contact", "")),
                str(patient.get("blood_type", "")),
                json.dumps(patient.get("medical_conditions", []), ensure_ascii=False),
                json.dumps(patient.get("allergies", []), ensure_ascii=False),
            ),
        )
        for medicine in _load_list(settings.medicine_data):
            connection.execute(
                "INSERT INTO medicines (name, time, dosage, instructions, status) VALUES (?, ?, ?, ?, ?)",
                (
                    str(medicine.get("name", "Unnamed medicine")),
                    str(medicine.get("time", "")),
                    str(medicine.get("dosage", "")),
                    str(medicine.get("instructions", "")),
                    str(medicine.get("status", "Pending")),
                ),
            )
        for task in _load_list(settings.routine_data):
            connection.execute(
                "INSERT INTO routine_tasks (task, time, status) VALUES (?, ?, ?)",
                (str(task.get("task", "Unnamed task")), str(task.get("time", "")), str(task.get("status", "Pending"))),
            )
        for appointment in _load_list(settings.appointment_data):
            connection.execute(
                "INSERT INTO appointments (title, date, time, location, status) VALUES (?, ?, ?, ?, ?)",
                (
                    str(appointment.get("title", "Appointment")),
                    str(appointment.get("date", "")),
                    str(appointment.get("time", "")),
                    str(appointment.get("location", "")),
                    str(appointment.get("status", "Upcoming")),
                ),
            )
