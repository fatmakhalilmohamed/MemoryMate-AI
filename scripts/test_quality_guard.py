"""Test the semantic guard without downloading a model."""

from output_parsers.memorymate_response import MemoryMateResponse, ResponsePriority
from output_parsers.quality_guard import apply_quality_guard

raw = MemoryMateResponse(
    medicine="Memantine",
    next_task="Memantine",
    summary="Memantine",
    priority=ResponsePriority.HIGH,
    recommendations=["Memantine"],
)
context = "Medicine: Memantine | Time: 08:00 PM | Status: Pending | Dosage: 10 mg"
fixed = apply_quality_guard(raw, question="What medicine should I take next?", patient_context=context, retrieved_context="", language="en")
print(fixed.model_dump_json(indent=2))
assert "08:00 PM" in fixed.summary
assert fixed.priority == ResponsePriority.MEDIUM
print("QUALITY GUARD TEST PASSED")
