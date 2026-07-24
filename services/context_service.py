"""Build compact, predictable patient-memory text for prompts and RAG."""

from __future__ import annotations

from services.appointment_service import get_upcoming_appointments
from services.medicine_service import get_today_medicines
from services.patient_service import load_patient
from services.routine_service import get_today_routine


def build_patient_context(language: str = "en") -> str:
    patient = load_patient()
    conditions = ", ".join(str(value) for value in patient.get("medical_conditions", [])) or "Not specified"
    allergies = ", ".join(str(value) for value in patient.get("allergies", [])) or "None recorded"

    lines = [
        f"Patient name: {patient.get('name', 'Patient')}",
        f"Age: {patient.get('age', 'Unknown')}",
        f"Doctor: {patient.get('doctor', 'Not specified')}",
        f"Emergency contact: {patient.get('emergency_contact', 'Not specified')}",
        f"Medical conditions: {conditions}",
        f"Allergies: {allergies}",
    ]

    for medicine in get_today_medicines():
        lines.append(
            f"Medicine: {medicine.get('name', '')} | Time: {medicine.get('time', '')} | "
            f"Status: {medicine.get('status', 'Pending')} | Dosage: {medicine.get('dosage', '')}"
        )

    for task in get_today_routine():
        lines.append(
            f"Task: {task.get('task', '')} | Time: {task.get('time', '')} | "
            f"Status: {task.get('status', 'Pending')}"
        )

    for appointment in get_upcoming_appointments()[:3]:
        lines.append(
            f"Appointment: {appointment.get('title', '')} | Date: {appointment.get('date', '')} | "
            f"Time: {appointment.get('time', '')} | Location: {appointment.get('location', '')}"
        )

    return "\n".join(lines)
