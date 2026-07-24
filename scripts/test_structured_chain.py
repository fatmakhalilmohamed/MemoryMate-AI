"""Test the full field-based structured LCEL chain."""

from chains.structured_response_chain import invoke_structured_response

context = """
Patient name: Ahmed Hassan
Medicine: Donepezil | Time: 08:00 AM | Status: Taken | Dosage: 5 mg
Medicine: Memantine | Time: 08:00 PM | Status: Pending | Dosage: 10 mg
Task: Breakfast | Time: 09:00 AM | Status: Completed
Task: Exercise | Time: 05:00 PM | Status: Pending
"""
response = invoke_structured_response(
    question="What medicine should I take next?",
    patient_context=context,
    retrieved_context="Memantine is scheduled at 08:00 PM.",
    language="en",
)
print(response.model_dump_json(indent=2))
print("STRUCTURED CHAIN TEST PASSED")
