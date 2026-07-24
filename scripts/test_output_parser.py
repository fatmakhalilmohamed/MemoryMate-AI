"""Test the Pydantic structured parser without a model."""

from output_parsers.memorymate_response import create_memorymate_output_parser

text = '''{
  "medicine": "Donepezil is scheduled at 08:00 AM.",
  "next_task": "Take Donepezil at 08:00 AM.",
  "summary": "Your next medicine is Donepezil.",
  "priority": "medium",
  "recommendations": ["Mark it as taken afterward."]
}
'''
response = create_memorymate_output_parser().parse(text)
print(response.model_dump_json(indent=2))
print("OUTPUT PARSER TEST PASSED")
