"""Patient-memory + optional RAG + fast status-aware chat workflow."""

from __future__ import annotations

import re

from chains.structured_response_chain import (
    invoke_structured_response,
    is_direct_memory_question,
)
from database.connection import database_connection
from localization import format_time, translate_value
from output_parsers.memorymate_response import (
    MemoryMateResponse,
    ResponsePriority,
)
from rag.service import retrieve_context
from services.context_service import build_patient_context
from services.medicine_service import get_today_medicines
from services.routine_service import get_today_routine


MEDICINE_STATUS_MARKERS = (
    "did i take",
    "have i taken",
    "did i already take",
    "have i already taken",
    "was it taken",
    "is it taken",
    "taken today",
    "هل أخذت",
    "هل اخذت",
    "هل أخدت",
    "هل اخدت",
    "أنا أخذت",
    "انا اخذت",
    "أنا أخدت",
    "انا اخدت",
    "تم أخذ",
    "تم اخذ",
)

TASK_STATUS_MARKERS = (
    "did i complete",
    "have i completed",
    "did i finish",
    "have i finished",
    "did i do",
    "is it complete",
    "was it completed",
    "هل أكملت",
    "هل اكملت",
    "هل أنهيت",
    "هل انهيت",
    "هل خلصت",
    "هل عملت",
)


def _save(
    role: str,
    content: str,
    language: str,
    structured_json: str | None = None,
) -> None:
    """Save one chat message in SQLite."""

    with database_connection() as connection:
        connection.execute(
            """
            INSERT INTO chat_history (
                role,
                content,
                structured_json,
                language
            )
            VALUES (?, ?, ?, ?)
            """,
            (role, content, structured_json, language),
        )


def _normalize(text: object) -> str:
    """Normalize English or Arabic text for safe matching."""

    normalized = str(text or "").strip().lower()
    normalized = re.sub(r"[^\w\u0600-\u06FF]+", " ", normalized)
    return " ".join(normalized.split())


def _contains_marker(question: str, markers: tuple[str, ...]) -> bool:
    """Return True when a status-question phrase is present."""

    normalized_question = _normalize(question)
    return any(_normalize(marker) in normalized_question for marker in markers)


def _find_mentioned_item(
    question: str,
    items: list[dict],
    name_field: str,
) -> dict | None:
    """Find a medicine or task explicitly named in the question."""

    normalized_question = _normalize(question)

    for item in items:
        english_name = str(item.get(name_field, "")).strip()
        arabic_name = translate_value(english_name, "ar")

        possible_names = {
            _normalize(english_name),
            _normalize(arabic_name),
        }

        for possible_name in possible_names:
            if possible_name and possible_name in normalized_question:
                return item

    return None


def _medicine_status_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Answer medicine yes/no status questions directly from SQLite."""

    if not _contains_marker(question, MEDICINE_STATUS_MARKERS):
        return None

    medicines = get_today_medicines()
    medicine = _find_mentioned_item(
        question,
        medicines,
        "name",
    )

    if medicine is None:
        taken_names = [
            translate_value(item.get("name", ""), language)
            for item in medicines
            if str(item.get("status", "")).lower() == "taken"
        ]
        pending_names = [
            translate_value(item.get("name", ""), language)
            for item in medicines
            if str(item.get("status", "")).lower() != "taken"
        ]

        if language == "ar":
            medicine_text = (
                f"تم أخذه: {', '.join(taken_names) or 'لا يوجد'}. "
                f"معلّق: {', '.join(pending_names) or 'لا يوجد'}."
            )
            summary = "اذكر اسم الدواء لأعطيك إجابة نعم أو لا دقيقة."
            next_task = "اختر اسم الدواء من قائمة أدوية اليوم."
            recommendations = [
                "لا تكرر أي جرعة لمجرد عدم التأكد.",
                "اسأل مقدم الرعاية عند الشك.",
            ]
        else:
            medicine_text = (
                f"Taken: {', '.join(taken_names) or 'none'}. "
                f"Pending: {', '.join(pending_names) or 'none'}."
            )
            summary = "Please name the medicine for an exact yes-or-no answer."
            next_task = "Choose the medicine name from today's medicine list."
            recommendations = [
                "Do not repeat a dose just because you are unsure.",
                "Ask a caregiver when in doubt.",
            ]

        return MemoryMateResponse(
            medicine=medicine_text,
            next_task=next_task,
            summary=summary,
            priority=ResponsePriority.MEDIUM,
            recommendations=recommendations,
        )

    name = translate_value(
        medicine.get("name", "Medicine"),
        language,
    )
    scheduled_time = format_time(
        medicine.get("time", ""),
        language,
    )
    was_taken = (
        str(medicine.get("status", "")).lower()
        == "taken"
    )

    if language == "ar":
        if was_taken:
            medicine_text = (
                f"نعم — دواء {name} مُسجل في التطبيق "
                "أنه تم أخذه اليوم."
            )
            summary = medicine_text
            next_task = (
                f"لا تأخذ جرعة إضافية من {name} الآن "
                "إلا حسب الوصفة أو توجيه مقدم الرعاية."
            )
            priority = ResponsePriority.LOW
            recommendations = [
                "لا تكرر الجرعة دون تأكيد.",
                "اسأل مقدم الرعاية إذا لم تكن متأكدًا أنه تم أخذه فعليًا.",
            ]
        else:
            medicine_text = (
                f"لا — دواء {name} ما زال مُسجلًا "
                "كمعلّق في التطبيق اليوم."
            )
            summary = medicine_text
            next_task = (
                f"موعد {name} هو {scheduled_time}. "
                "خذه فقط حسب الوصفة."
            )
            priority = ResponsePriority.MEDIUM
            recommendations = [
                "اتبع الموعد والجرعة المكتوبين في الوصفة.",
                "أكد أخذ الدواء داخل التطبيق بعد تناوله فقط.",
                "اسأل مقدم الرعاية إذا لم تكن متأكدًا.",
            ]
    else:
        if was_taken:
            medicine_text = (
                f"Yes — {name} is marked as taken "
                "in the app today."
            )
            summary = medicine_text
            next_task = (
                f"Do not take another dose of {name} now "
                "unless the prescription or caregiver confirms it."
            )
            priority = ResponsePriority.LOW
            recommendations = [
                "Do not repeat the dose without confirmation.",
                "Ask a caregiver if you are unsure it was actually taken.",
            ]
        else:
            medicine_text = (
                f"No — {name} is still marked as pending "
                "in the app today."
            )
            summary = medicine_text
            next_task = (
                f"{name} is scheduled for {scheduled_time}. "
                "Take it only as prescribed."
            )
            priority = ResponsePriority.MEDIUM
            recommendations = [
                "Follow the prescribed time and dose.",
                "Mark the medicine as taken only after taking it.",
                "Ask a caregiver if you are unsure.",
            ]

    return MemoryMateResponse(
        medicine=medicine_text,
        next_task=next_task,
        summary=summary,
        priority=priority,
        recommendations=recommendations,
    )


def _task_status_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Answer routine-task yes/no status questions directly from SQLite."""

    if not _contains_marker(question, TASK_STATUS_MARKERS):
        return None

    tasks = get_today_routine()
    task = _find_mentioned_item(
        question,
        tasks,
        "task",
    )

    if task is None:
        return None

    name = translate_value(
        task.get("task", "Task"),
        language,
    )
    task_time = format_time(
        task.get("time", ""),
        language,
    )
    was_completed = (
        str(task.get("status", "")).lower()
        == "completed"
    )

    if language == "ar":
        if was_completed:
            summary = f"نعم — مهمة {name} مُسجلة كمكتملة اليوم."
            next_task = f"مهمة {name} مكتملة بالفعل."
            recommendations = [
                "انتقل إلى المهمة التالية في الروتين.",
            ]
            priority = ResponsePriority.LOW
        else:
            summary = f"لا — مهمة {name} ما زالت معلّقة اليوم."
            next_task = f"نفّذ مهمة {name} في الساعة {task_time}."
            recommendations = [
                "نفّذ المهمة خطوة بخطوة.",
                "أكد الإنجاز داخل التطبيق بعد الانتهاء.",
            ]
            priority = ResponsePriority.MEDIUM

        medicine_text = "لا ينطبق"
    else:
        if was_completed:
            summary = f"Yes — {name} is marked as completed today."
            next_task = f"{name} is already complete."
            recommendations = [
                "Continue with the next routine task.",
            ]
            priority = ResponsePriority.LOW
        else:
            summary = f"No — {name} is still pending today."
            next_task = f"Complete {name} at {task_time}."
            recommendations = [
                "Complete the task one step at a time.",
                "Mark it complete only after finishing it.",
            ]
            priority = ResponsePriority.MEDIUM

        medicine_text = "Not applicable"

    return MemoryMateResponse(
        medicine=medicine_text,
        next_task=next_task,
        summary=summary,
        priority=priority,
        recommendations=recommendations,
    )


def _direct_status_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Return a direct yes/no response when the database has the answer."""

    medicine_response = _medicine_status_response(
        question,
        language,
    )

    if medicine_response is not None:
        return medicine_response

    return _task_status_response(
        question,
        language,
    )


def _retrieval_query(question: str, language: str) -> str:
    """Add compact English keywords to common Arabic RAG questions."""

    if language != "ar":
        return question

    keywords: list[str] = []

    if any(
        word in question
        for word in ("دواء", "الدواء", "علاج", "حباية")
    ):
        keywords.append("medicine medication schedule dose time")

    if any(
        word in question
        for word in ("موعد", "الدكتور", "الطبيب")
    ):
        keywords.append("appointment doctor date time location")

    if any(word in question for word in ("حساسية", "حساس")):
        keywords.append("allergy allergies")

    if any(
        word in question
        for word in ("مقدم الرعاية", "ابنتي", "ابني")
    ):
        keywords.append("caregiver daughter son")

    if any(
        word in question
        for word in ("مهمة", "روتين", "أفعل", "أعمل")
    ):
        keywords.append("task routine next action")

    return f"{question} {' '.join(keywords)}".strip()


def ask_question(
    question: str,
    language: str = "en",
) -> MemoryMateResponse:
    """Answer one question and save the conversation."""

    cleaned_question = question.strip()

    if not cleaned_question:
        raise ValueError(
            "Please enter a question."
            if language == "en"
            else "اكتب سؤالًا أولًا."
        )

    language = language if language in {"en", "ar"} else "en"

    _save("user", cleaned_question, language)

    # Yes/no medicine and routine status questions are answered directly
    # from SQLite. This is both faster and more reliable than asking the LLM.
    status_response = _direct_status_response(
        cleaned_question,
        language,
    )

    if status_response is not None:
        _save(
            "assistant",
            status_response.summary,
            language,
            status_response.model_dump_json(),
        )
        return status_response

    patient_context = build_patient_context(language)

    if is_direct_memory_question(cleaned_question):
        retrieved_context = ""
    else:
        retrieved_context = retrieve_context(
            _retrieval_query(cleaned_question, language)
        )

    response = invoke_structured_response(
        question=cleaned_question,
        patient_context=patient_context,
        retrieved_context=retrieved_context,
        language=language,
    )

    _save(
        "assistant",
        response.summary,
        language,
        response.model_dump_json(),
    )

    return response


def get_chat_history(limit: int = 50) -> list[dict]:
    """Return saved chat history in chronological order."""

    with database_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM chat_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in reversed(rows)]


def clear_chat_history() -> None:
    """Delete all stored chat messages."""

    with database_connection() as connection:
        connection.execute("DELETE FROM chat_history")
