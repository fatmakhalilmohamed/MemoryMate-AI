"""Verify the database-backed non-AI foundation."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from database import initialize_database
from services.appointment_service import get_next_appointment
from services.medicine_service import get_today_medicines
from services.patient_service import load_patient
from services.routine_service import get_today_routine

initialize_database()
patient = load_patient()
medicines = get_today_medicines()
routine = get_today_routine()
assert patient.get("name"), "Patient was not loaded"
assert medicines, "Medicines were not loaded"
assert routine, "Routine was not loaded"
print("MemoryMate foundation checks passed.")
print(f"Patient: {patient['name']}")
print(f"Medicines: {len(medicines)}")
print(f"Routine tasks: {len(routine)}")
print(f"Next appointment: {get_next_appointment()}")
