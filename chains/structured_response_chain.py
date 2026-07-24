"""Fast LCEL structured response workflow for MemoryMate AI Lite.

Common patient-memory questions are answered deterministically from SQLite
context. Other questions use one local LLM generation instead of five
sequential generations, then pass through the same output parsers, Pydantic
schema, and semantic quality guard.
"""

from __future__ import annotations

import json
from typing import Any

from langchain_core.exceptions import OutputParserException
from langchain_core.runnables import RunnableLambda

from ai.langchain_llm import get_langchain_llm
from output_parsers.field_parsers import CleanTextOutputParser
from output_parsers.memorymate_response import (
    MemoryMateResponse,
    create_memorymate_output_parser,
)
from output_parsers.quality_guard import apply_quality_guard
from prompts.memorymate_prompt import create_summary_prompt


class StructuredResponseError(RuntimeError):
    """Raised when the structured response workflow cannot finish."""


DIRECT_MEMORY_KEYWORDS = (
    # Medicine
    "medicine",
    "medication",
    "pill",
    "next dose",
    "دواء",
    "الدواء",
    "علاج",
    "حباية",
    # Routine task
    "what should i do",
    "do now",
    "next task",
    "routine",
    "ماذا أفعل",
    "اعمل ايه",
    "أعمل إيه",
    "مهمة",
    "روتين",
    # Appointment
    "appointment",
    "doctor visit",
    "check-up",
    "موعد",
    "ميعاد",
    # Patient facts handled by the quality guard
    "allergy",
    "allergic",
    "حساسية",
    "who is my doctor",
    "doctor name",
    "اسم الطبيب",
    "طبيبي",
    "daily summary",
    "summary of today",
    "ملخص اليوم",
    "لخص اليوم",
)


def is_direct_memory_question(question: str) -> bool:
    """Return True when SQLite patient memory can answer immediately."""

    normalized = " ".join(question.strip().lower().split())
    return any(keyword in normalized for keyword in DIRECT_MEMORY_KEYWORDS)


def build_structured_field_chains() -> dict[str, Any]:
    """Build the single-generation LCEL chain.

    The old workflow generated five fields separately. This optimized
    workflow asks the model for only one concise summary and lets the
    deterministic quality guard construct the remaining safe fields.
    """

    llm = get_langchain_llm()

    summary_chain = (
        create_summary_prompt()
        | llm
        | CleanTextOutputParser(
            fallback="I could not find a clear answer in the available information.",
            max_length=320,
        )
    )

    return {"summary": summary_chain}


def _parse_seed_response(summary: str) -> MemoryMateResponse:
    """Validate a temporary structured response with PydanticOutputParser."""

    response_json = json.dumps(
        {
            "medicine": "Not applicable",
            "next_task": "No task identified",
            "summary": summary.strip() or "Answer",
            "priority": "low",
            "recommendations": ["Recommendations"],
        },
        ensure_ascii=False,
    )

    try:
        return create_memorymate_output_parser().parse(response_json)
    except OutputParserException as error:
        raise StructuredResponseError(
            "The generated response failed final Pydantic validation."
        ) from error


def run_structured_field_workflow(
    chain_input: dict[str, str],
) -> MemoryMateResponse:
    """Produce one validated and quality-guarded response."""

    question = chain_input["question"]

    # Suggested and routine patient-memory questions do not need to wait
    # for the local language model. The quality guard answers them using
    # verified SQLite context.
    if is_direct_memory_question(question):
        parsed = _parse_seed_response("Answer")
    else:
        try:
            summary = build_structured_field_chains()["summary"].invoke(
                chain_input
            )
        except Exception as error:
            raise StructuredResponseError(
                "The MemoryMate language-model generation failed."
            ) from error

        parsed = _parse_seed_response(summary)

    return apply_quality_guard(
        parsed,
        question=question,
        patient_context=chain_input["patient_context"],
        retrieved_context=chain_input["retrieved_context"],
        language=chain_input.get("language", "en"),
    )


def build_structured_response_chain() -> RunnableLambda:
    """Build the complete optimized structured runnable."""

    return RunnableLambda(run_structured_field_workflow)


def invoke_structured_response(
    *,
    question: str,
    patient_context: str,
    retrieved_context: str,
    language: str = "en",
) -> MemoryMateResponse:
    """Run one question through the optimized structured workflow."""

    cleaned_question = question.strip()

    if not cleaned_question:
        raise ValueError("The patient question cannot be empty.")

    language = language if language in {"en", "ar"} else "en"

    chain_input = {
        "question": cleaned_question,
        "patient_context": (
            patient_context.strip()
            or "No patient facts are currently available."
        ),
        "retrieved_context": (
            retrieved_context.strip()
            or "No document facts are currently available."
        ),
        "language": language,
        "language_name": "Arabic" if language == "ar" else "English",
    }

    try:
        return build_structured_response_chain().invoke(chain_input)
    except StructuredResponseError:
        raise
    except Exception as error:
        raise StructuredResponseError(
            "The MemoryMate structured chain failed."
        ) from error
