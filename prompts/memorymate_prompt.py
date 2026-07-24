"""All field prompts for the bilingual structured response workflow."""

from __future__ import annotations

from langchain_core.prompts import PromptTemplate

COMMON = """
You are MemoryMate, a calm memory-support assistant.
Answer in {language_name}.
Use only the supplied facts. Never invent medicines, times, appointments, diagnoses, or dose changes.

Patient facts:
{patient_context}

Document facts:
{retrieved_context}

Patient question:
{question}
""".strip()

MEDICINE = COMMON + """

Give only one short sentence with the relevant medicine and time.
If medicine is unrelated, answer: Not applicable
Answer:
"""
NEXT_TASK = COMMON + """

Give only one short sentence describing the next safe action.
If no task is available, answer: No task identified
Answer:
"""
SUMMARY = COMMON + """

Give one short, calm and direct answer. Do not add a heading.
Answer:
"""
PRIORITY = COMMON + """

Return exactly one English word: low, medium, high, or urgent.
Use urgent only when the facts explicitly describe an emergency.
Priority:
"""
RECOMMENDATIONS = COMMON + """

Give one to three short safe recommendations, one per line.
Do not diagnose and do not change prescribed medicine.
Recommendations:
"""

VARIABLES = ["patient_context", "retrieved_context", "question", "language_name"]


def _prompt(template: str) -> PromptTemplate:
    return PromptTemplate(template=template, input_variables=VARIABLES)


def create_medicine_prompt() -> PromptTemplate:
    return _prompt(MEDICINE)


def create_next_task_prompt() -> PromptTemplate:
    return _prompt(NEXT_TASK)


def create_summary_prompt() -> PromptTemplate:
    return _prompt(SUMMARY)


def create_priority_prompt() -> PromptTemplate:
    return _prompt(PRIORITY)


def create_recommendations_prompt() -> PromptTemplate:
    return _prompt(RECOMMENDATIONS)
