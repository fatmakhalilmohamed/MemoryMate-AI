"""Daily AI summary built through the structured LangChain workflow."""

from __future__ import annotations

from chains.structured_response_chain import invoke_structured_response
from database.connection import database_connection
from output_parsers.memorymate_response import MemoryMateResponse
from services.context_service import build_patient_context


def generate_summary(language: str = "en") -> MemoryMateResponse:
    question = (
        "أنشئ ملخصًا قصيرًا لليوم يوضح الأدوية والمهام المكتملة والمعلقة والخطوة التالية."
        if language == "ar"
        else "Create a short daily summary of completed and pending medicines and tasks, including the next step."
    )
    response = invoke_structured_response(
        question=question,
        patient_context=build_patient_context(language),
        retrieved_context="",
        language=language,
    )
    with database_connection() as connection:
        connection.execute(
            "INSERT INTO daily_summaries (summary_json, language) VALUES (?, ?)",
            (response.model_dump_json(), language),
        )
    return response
