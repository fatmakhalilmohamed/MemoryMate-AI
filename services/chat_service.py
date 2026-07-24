"""Fast bilingual chat with general yes/no understanding.

Yes/no questions are handled in this order:
1. Verified SQLite data: medicines, routine, appointments, patient profile.
2. Uploaded PDF context through FAISS RAG.
3. One compact LangChain generation constrained to YES / NO / UNKNOWN.

The assistant never guesses when the available records do not support an answer.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date, timedelta
from difflib import SequenceMatcher
from typing import Any

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from ai.langchain_llm import get_langchain_llm
from chains.structured_response_chain import (
    invoke_structured_response,
    is_direct_memory_question,
)
from database.connection import database_connection
from localization import format_date, format_time, translate_value
from output_parsers.memorymate_response import (
    MemoryMateResponse,
    ResponsePriority,
)
from rag.service import retrieve_context
from services.appointment_service import get_upcoming_appointments
from services.context_service import build_patient_context
from services.medicine_service import get_today_medicines
from services.patient_service import load_patient
from services.routine_service import get_today_routine


ENGLISH_YES_NO_STARTERS = (
    "did ",
    "do ",
    "does ",
    "have ",
    "has ",
    "is ",
    "are ",
    "am ",
    "was ",
    "were ",
    "can ",
    "could ",
    "should ",
    "would ",
    "will ",
    "may ",
    "must ",
    "didnt ",
    "didn't ",
    "isnt ",
    "isn't ",
    "arent ",
    "aren't ",
    "havent ",
    "haven't ",
)

ARABIC_YES_NO_STARTERS = (
    "هل ",
    "انا ",
    "هو ",
    "هي ",
    "احنا ",
    "انا عملت ",
    "انا خدت ",
    "انا اخدت ",
    "انا خلصت ",
    "انا اكملت ",
    "عندي ",
    "معايا ",
    "مفروض ",
)

MEDICINE_ACTION_WORDS = (
    "take",
    "taken",
    "took",
    "had",
    "dose",
    "pending",
    "due",
    "اخذت",
    "اخدت",
    "خدت",
    "تناولت",
    "الدواء",
    "دواء",
    "معلق",
    "ميعاده",
    "موعده",
)

TASK_ACTION_WORDS = (
    "complete",
    "completed",
    "finish",
    "finished",
    "done",
    "did i do",
    "pending",
    "اكملت",
    "خلصت",
    "انهيت",
    "عملت",
    "المهمه",
    "مهمه",
    "الروتين",
    "روتين",
    "معلق",
)

MEDICINE_NAME_ALIASES: dict[str, tuple[str, ...]] = {
    "donepezil": (
        "donepezil",
        "aricept",
        "دونيبيزيل",
        "دونيبيزل",
    ),
    "vitamin d": (
        "vitamin d",
        "vitamin d3",
        "vit d",
        "vit d3",
        "vitamind",
        "فيتامين د",
        "فيتامين دي",
        "فيتامين د3",
    ),
    "aspirin": (
        "aspirin",
        "اسبرين",
        "أسبرين",
    ),
    "memantine": (
        "memantine",
        "ميمانتين",
    ),
}

YES_NO_PROMPT = PromptTemplate.from_template(
    """
You are a verification assistant for MemoryMate.
Use ONLY the supplied patient facts and document facts.
Do not use outside knowledge and do not guess.

Patient facts:
{patient_context}

Document facts:
{retrieved_context}

Question:
{question}

Return exactly one line in this format:
YES | short reason supported by the facts
NO | short reason supported by the facts
UNKNOWN | the facts are not enough

Rules:
- YES means the available facts support the statement.
- NO means the available facts contradict the statement.
- UNKNOWN means neither answer is supported.
- Keep the reason under 25 words.
""".strip()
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
    """Normalize English/Arabic text and ignore letter case and punctuation."""

    normalized = unicodedata.normalize("NFKC", str(text or "")).casefold()
    normalized = re.sub(
        r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]",
        "",
        normalized,
    )
    normalized = normalized.translate(
        str.maketrans(
            {
                "أ": "ا",
                "إ": "ا",
                "آ": "ا",
                "ٱ": "ا",
                "ى": "ي",
                "ؤ": "و",
                "ئ": "ي",
                "ة": "ه",
            }
        )
    )
    normalized = re.sub(r"[^a-z0-9+\u0600-\u06FF]+", " ", normalized)
    return " ".join(normalized.split())


def _contains_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text))


def _response_language(question: str, selected_language: str) -> str:
    """Answer Arabic questions in Arabic even when the UI is English."""

    if _contains_arabic(question):
        return "ar"
    return selected_language if selected_language in {"en", "ar"} else "en"


def is_yes_no_question(question: str) -> bool:
    """Detect English and Arabic yes/no forms without case sensitivity."""

    normalized = _normalize(question)
    if not normalized:
        return False

    if any(normalized.startswith(_normalize(value)) for value in ENGLISH_YES_NO_STARTERS):
        return True

    if any(normalized.startswith(_normalize(value)) for value in ARABIC_YES_NO_STARTERS):
        return True

    # Colloquial Arabic often omits هل: "خدت الدوا؟" / "خلصت الفطار؟"
    colloquial_markers = (
        "خدت",
        "اخدت",
        "عملت",
        "خلصت",
        "اكملت",
        "انهيت",
        "اتاخد",
        "اتعمل",
    )
    return any(marker in normalized for marker in colloquial_markers)


def _word_present(question: str, words: tuple[str, ...]) -> bool:
    normalized = _normalize(question)
    return any(_normalize(word) in normalized for word in words)


def _fuzzy_score(question: str, alias: str) -> float:
    normalized_question = _normalize(question)
    normalized_alias = _normalize(alias)

    if not normalized_alias:
        return 0.0
    if normalized_alias in normalized_question:
        return 1.0

    q_tokens = normalized_question.split()
    a_tokens = normalized_alias.split()
    best = 0.0

    for size in range(max(1, len(a_tokens) - 1), min(len(q_tokens), len(a_tokens) + 1) + 1):
        for start in range(0, len(q_tokens) - size + 1):
            candidate = " ".join(q_tokens[start : start + size])
            best = max(best, SequenceMatcher(None, normalized_alias, candidate).ratio())

    return best


def _item_aliases(item: dict[str, Any], name_field: str) -> set[str]:
    english_name = str(item.get(name_field, "")).strip()
    arabic_name = translate_value(english_name, "ar")
    aliases = {english_name, arabic_name}

    normalized_english = _normalize(english_name)
    for canonical, known_aliases in MEDICINE_NAME_ALIASES.items():
        normalized_canonical = _normalize(canonical)
        if (
            normalized_english == normalized_canonical
            or normalized_english in normalized_canonical
            or normalized_canonical in normalized_english
        ):
            aliases.update(known_aliases)

    return {alias for alias in aliases if str(alias).strip()}


def _find_mentioned_item(
    question: str,
    items: list[dict[str, Any]],
    name_field: str,
) -> dict[str, Any] | None:
    best_item: dict[str, Any] | None = None
    best_score = 0.0

    for item in items:
        aliases = _item_aliases(item, name_field)
        score = max((_fuzzy_score(question, alias) for alias in aliases), default=0.0)
        if score > best_score:
            best_score = score
            best_item = item

    return best_item if best_score >= 0.82 else None


def _make_response(
    *,
    summary: str,
    language: str,
    medicine: str | None = None,
    next_task: str | None = None,
    priority: ResponsePriority = ResponsePriority.LOW,
    recommendations: list[str] | None = None,
) -> MemoryMateResponse:
    """Build a schema-valid direct answer."""

    if language == "ar":
        default_medicine = "لا ينطبق"
        default_task = "لا يوجد إجراء إضافي مطلوب."
        default_recommendations = ["اعتمد على البيانات المسجلة في التطبيق."]
    else:
        default_medicine = "Not applicable"
        default_task = "No additional action is required."
        default_recommendations = ["Use the information recorded in the app."]

    return MemoryMateResponse(
        medicine=medicine or default_medicine,
        next_task=next_task or default_task,
        summary=summary,
        priority=priority,
        recommendations=recommendations or default_recommendations,
    )


def _yes_no_word(value: bool, language: str) -> str:
    if language == "ar":
        return "نعم" if value else "لا"
    return "Yes" if value else "No"


def _medicine_yes_no(question: str, language: str) -> MemoryMateResponse | None:
    """Answer medicine yes/no questions from the recorded SQLite status.

    A mentioned medicine is resolved directly. Questions about whether the
    medicine exists in the plan are separated from questions about whether it
    was taken today.
    """

    medicines = get_today_medicines()
    medicine = _find_mentioned_item(question, medicines, "name")

    if medicine is None:
        return None

    normalized = _normalize(question)

    # Do not turn medical-advice questions into a taken/pending answer.
    advice_markers = (
        "safe",
        "dangerous",
        "side effect",
        "interaction",
        "stop taking",
        "change dose",
        "increase dose",
        "decrease dose",
        "امن",
        "آمن",
        "خطر",
        "اعراض جانبيه",
        "أعراض جانبية",
        "اوقف الدواء",
        "أوقف الدواء",
        "اغير الجرعه",
        "أغير الجرعة",
    )
    if any(_normalize(marker) in normalized for marker in advice_markers):
        return None

    name = translate_value(medicine.get("name", "Medicine"), language)
    scheduled_time = format_time(medicine.get("time", ""), language)
    is_taken = str(medicine.get("status", "")).lower() == "taken"

    existence_markers = (
        "one of my medicines",
        "in my medicine list",
        "on my medicine list",
        "prescribed",
        "do i have",
        "من ادويتي",
        "من أدويتي",
        "في قايمه الادويه",
        "في قائمة الأدوية",
        "موصوف",
    )
    asks_existence = any(
        _normalize(marker) in normalized
        for marker in existence_markers
    )
    asks_pending = any(
        _normalize(marker) in normalized
        for marker in (
            "pending",
            "due",
            "still need to take",
            "not taken yet",
            "معلق",
            "لسه",
            "لم اخذه",
            "لم أخذه",
            "ميعاده",
            "موعده",
        )
    )

    if asks_existence:
        answer_value = True
    elif asks_pending:
        answer_value = not is_taken
    else:
        # Default meaning for a personal memory question such as
        # "Did I take Aspirin?" is today's recorded taken status.
        answer_value = is_taken

    answer_word = _yes_no_word(answer_value, language)

    if language == "ar":
        if asks_existence:
            reason = f"دواء {name} موجود في قائمة أدوية اليوم وموعده {scheduled_time}."
        elif asks_pending:
            reason = (
                f"دواء {name} ما زال معلقًا وموعده {scheduled_time}."
                if answer_value
                else f"دواء {name} مسجل أنه تم أخذه اليوم."
            )
        else:
            reason = (
                f"دواء {name} مسجل أنه تم أخذه اليوم."
                if answer_value
                else f"دواء {name} ما زال معلقًا وموعده {scheduled_time}."
            )
        next_task = (
            "لا تكرر الجرعة دون تأكيد."
            if is_taken
            else f"خذ {name} في {scheduled_time} حسب الوصفة فقط."
        )
        recommendations = ["اسأل مقدم الرعاية عند الشك في حالة الجرعة."]
    else:
        if asks_existence:
            reason = f"{name} is in today's medicine list and is scheduled for {scheduled_time}."
        elif asks_pending:
            reason = (
                f"{name} is still pending and is scheduled for {scheduled_time}."
                if answer_value
                else f"{name} is recorded as taken today."
            )
        else:
            reason = (
                f"{name} is recorded as taken today."
                if answer_value
                else f"{name} is still pending and is scheduled for {scheduled_time}."
            )
        next_task = (
            "Do not repeat the dose without confirmation."
            if is_taken
            else f"Take {name} at {scheduled_time} only as prescribed."
        )
        recommendations = ["Ask a caregiver when the dose status is uncertain."]

    summary = f"{answer_word} — {reason}"
    return _make_response(
        summary=summary,
        language=language,
        medicine=summary,
        next_task=next_task,
        priority=ResponsePriority.LOW if is_taken else ResponsePriority.MEDIUM,
        recommendations=recommendations,
    )


def _task_yes_no(question: str, language: str) -> MemoryMateResponse | None:
    """Answer routine yes/no questions from the exact SQLite task status.

    Once a known task is mentioned, the answer must come from its stored
    Completed/Pending value. The LLM is never allowed to guess this status.
    """

    tasks = get_today_routine()
    task = _find_mentioned_item(question, tasks, "task")

    if task is None:
        return None

    name = translate_value(task.get("task", "Task"), language)
    task_time = format_time(task.get("time", ""), language)
    is_completed = str(task.get("status", "")).lower() == "completed"
    normalized = _normalize(question)

    existence_markers = (
        "in my routine",
        "on my routine",
        "in my schedule",
        "on my schedule",
        "scheduled",
        "one of my tasks",
        "do i have this task",
        "موجوده في الروتين",
        "موجودة في الروتين",
        "في الروتين",
        "في جدولي",
        "من مهامي",
        "مجدوله",
        "مجدولة",
    )
    pending_markers = (
        "pending",
        "still need to",
        "not done yet",
        "not finished yet",
        "معلق",
        "لسه",
        "لم اكمل",
        "لم أكمل",
        "مخلصتش",
    )

    asks_existence = any(
        _normalize(marker) in normalized
        for marker in existence_markers
    )
    asks_pending = any(
        _normalize(marker) in normalized
        for marker in pending_markers
    )

    if asks_existence:
        answer_value = True
    elif asks_pending:
        answer_value = not is_completed
    else:
        # Questions such as "Did I read the newspaper?", "Do I read
        # newspaper?", and "Did I have breakfast?" are personal memory
        # checks, so they use today's recorded completion state.
        answer_value = is_completed

    answer_word = _yes_no_word(answer_value, language)

    if language == "ar":
        if asks_existence:
            status_text = "مكتملة" if is_completed else "معلقة"
            reason = (
                f"مهمة {name} موجودة في روتين اليوم وموعدها "
                f"{task_time}، وحالتها {status_text}."
            )
        elif asks_pending:
            reason = (
                f"مهمة {name} ما زالت معلقة وموعدها {task_time}."
                if answer_value
                else f"مهمة {name} مسجلة كمكتملة اليوم."
            )
        else:
            reason = (
                f"مهمة {name} مسجلة كمكتملة اليوم."
                if answer_value
                else f"مهمة {name} لم تُسجل كمكتملة بعد وما زالت معلقة."
            )
        next_task = (
            "انتقل إلى المهمة التالية."
            if is_completed
            else f"أكمل مهمة {name} ثم سجلها كمكتملة."
        )
        recommendations = ["حدّث حالة المهمة بعد الانتهاء منها."]
    else:
        if asks_existence:
            status_text = "completed" if is_completed else "pending"
            reason = (
                f"{name} is in today's routine at {task_time}, "
                f"and its recorded status is {status_text}."
            )
        elif asks_pending:
            reason = (
                f"{name} is still pending and is scheduled for {task_time}."
                if answer_value
                else f"{name} is recorded as completed today."
            )
        else:
            reason = (
                f"{name} is recorded as completed today."
                if answer_value
                else f"{name} has not been recorded as completed yet and is still pending."
            )
        next_task = (
            "Continue with the next task."
            if is_completed
            else f"Complete {name}, then mark it as completed."
        )
        recommendations = ["Update the task status after finishing it."]

    summary = f"{answer_word} — {reason}"
    return _make_response(
        summary=summary,
        language=language,
        next_task=next_task,
        priority=ResponsePriority.LOW if is_completed else ResponsePriority.MEDIUM,
        recommendations=recommendations,
    )


def _appointment_yes_no(question: str, language: str) -> MemoryMateResponse | None:
    normalized = _normalize(question)
    appointment_words = ("appointment", "check up", "doctor visit", "موعد", "ميعاد", "كشف")
    if not any(_normalize(word) in normalized for word in appointment_words):
        return None

    appointments = get_upcoming_appointments()
    target_date: date | None = None

    if any(value in normalized for value in ("today", "النهارده", "اليوم")):
        target_date = date.today()
    elif any(value in normalized for value in ("tomorrow", "بكره", "غدا")):
        target_date = date.today() + timedelta(days=1)

    mentioned = _find_mentioned_item(question, appointments, "title")
    relevant = appointments
    if target_date is not None:
        relevant = [item for item in appointments if str(item.get("date", "")) == target_date.isoformat()]
    if mentioned is not None:
        relevant = [item for item in relevant if int(item.get("id", -1)) == int(mentioned.get("id", -2))]

    has_match = bool(relevant)
    answer_word = _yes_no_word(has_match, language)

    if has_match:
        appointment = relevant[0]
        title = translate_value(appointment.get("title", "Appointment"), language)
        location = translate_value(appointment.get("location", ""), language)
        date_text = format_date(appointment.get("date"), language)
        time_text = format_time(appointment.get("time", ""), language)
        if language == "ar":
            reason = f"لديك {title} يوم {date_text} الساعة {time_text} في {location}."
            next_task = "احتفظ بتفاصيل الموعد في مكان واضح."
            recommendations = ["اطلب مساعدة مقدم الرعاية عند الحاجة."]
        else:
            reason = f"You have {title} on {date_text} at {time_text} at {location}."
            next_task = "Keep the appointment details somewhere visible."
            recommendations = ["Ask a caregiver for help when needed."]
    else:
        if language == "ar":
            reason = "لا يوجد موعد مطابق مسجل في المواعيد القادمة."
            next_task = "راجع صفحة المواعيد عند إضافة موعد جديد."
            recommendations = ["تحقق من مقدم الرعاية إذا كنت تتوقع موعدًا غير مسجل."]
        else:
            reason = "No matching appointment is recorded among the upcoming appointments."
            next_task = "Check the appointment page when a new appointment is added."
            recommendations = ["Ask a caregiver if you expect an unrecorded appointment."]

    summary = f"{answer_word} — {reason}"
    return _make_response(
        summary=summary,
        language=language,
        next_task=next_task,
        priority=ResponsePriority.LOW,
        recommendations=recommendations,
    )


def _extract_after_patterns(question: str, patterns: tuple[str, ...]) -> str:
    normalized = _normalize(question)
    for pattern in patterns:
        match = re.search(pattern, normalized)
        if match:
            return match.group(1).strip()
    return ""


def _profile_yes_no(question: str, language: str) -> MemoryMateResponse | None:
    patient = load_patient()
    normalized = _normalize(question)

    # Age
    if any(word in normalized for word in ("age", "years old", "عمري", "سني")) or re.match(r"^(am i|هل انا)\s+\d+", normalized):
        number_match = re.search(r"\b(\d{1,3})\b", normalized)
        if number_match:
            expected = int(number_match.group(1))
            actual = int(patient.get("age") or 0)
            value = expected == actual
            reason = (
                f"العمر المسجل هو {actual} سنة."
                if language == "ar"
                else f"The recorded age is {actual}."
            )
            return _make_response(summary=f"{_yes_no_word(value, language)} — {reason}", language=language)

    # Blood type
    blood_type_markers = (
        "blood type",
        "bloodtype",
        "blood group",
        "bloodgroup",
        "فصيله الدم",
        "فصيلة الدم",
        "فصيله دمي",
        "فصيلة دمي",
    )

    if any(
            _normalize(marker) in normalized
            for marker in blood_type_markers
    ):
        recorded_blood_type = str(
            patient.get("blood_type", "")
        ).strip()

        normalized_recorded = (
            recorded_blood_type
            .casefold()
            .replace(" ", "")
        )

        # Understand A+, A-, B+, B-, AB+, AB-, O+, and O-.
        blood_match = re.search(
            r"(?<![a-z])(ab|a|b|o)\s*([+-])",
            normalized,
            flags=re.IGNORECASE,
        )

        if blood_match:
            asked_blood_type = (
                f"{blood_match.group(1)}"
                f"{blood_match.group(2)}"
            ).casefold()

            value = (
                    asked_blood_type
                    == normalized_recorded
            )

            if language == "ar":
                reason = (
                    f"فصيلة دمك المسجلة هي "
                    f"{recorded_blood_type}."
                )
            else:
                reason = (
                    f"Your recorded blood type is "
                    f"{recorded_blood_type}."
                )

            return _make_response(
                summary=(
                    f"{_yes_no_word(value, language)}"
                    f" — {reason}"
                ),
                language=language,
            )
    # Gender
    gender_aliases = {
        "male": ("male", "man", "ذكر", "راجل"),
        "female": ("female", "woman", "انثي", "انثى", "ست"),
    }
    for canonical, aliases in gender_aliases.items():
        if any(_normalize(alias) in normalized for alias in aliases):
            recorded = _normalize(patient.get("gender", ""))
            value = canonical in recorded
            reason = (
                f"النوع المسجل هو {translate_value(patient.get('gender', '-'), 'ar')}."
                if language == "ar"
                else f"The recorded gender is {patient.get('gender', '-')} ."
            )
            return _make_response(summary=f"{_yes_no_word(value, language)} — {reason}", language=language)

    # Allergy
    if any(word in normalized for word in ("allergic", "allergy", "حساسيه", "حساس")):
        candidate = _extract_after_patterns(
            question,
            (
                r"allergic to\s+(.+)$",
                r"allergy to\s+(.+)$",
                r"حساس(?:يه)? من\s+(.+)$",
                r"عندي حساسيه من\s+(.+)$",
            ),
        )
        allergies = [str(value) for value in patient.get("allergies", [])]
        if candidate:
            value = any(_fuzzy_score(candidate, allergy) >= 0.80 for allergy in allergies)
            listed = ", ".join(translate_value(item, language) for item in allergies) or (
                "لا توجد حساسية مسجلة" if language == "ar" else "none recorded"
            )
            reason = (
                f"الحساسية المسجلة: {listed}."
                if language == "ar"
                else f"The recorded allergies are: {listed}."
            )
            return _make_response(summary=f"{_yes_no_word(value, language)} — {reason}", language=language)

    # Medical condition
    condition_words = ("do i have", "have i got", "هل عندي", "هل لدي", "مصاب ب")
    if any(_normalize(word) in normalized for word in condition_words):
        conditions = [str(value) for value in patient.get("medical_conditions", [])]
        for condition in conditions:
            if _fuzzy_score(question, condition) >= 0.82:
                reason = (
                    f"{translate_value(condition, 'ar')} مسجل ضمن الحالات الطبية."
                    if language == "ar"
                    else f"{condition} is listed in the medical conditions."
                )
                return _make_response(summary=f"{_yes_no_word(True, language)} — {reason}", language=language)

    # Doctor
    if any(word in normalized for word in ("my doctor", "doctor", "طبيبي", "الدكتور", "الطبيب")):
        doctor = str(patient.get("doctor", "")).strip()
        if doctor and _fuzzy_score(question, doctor) >= 0.82:
            reason = (
                f"الطبيب المسجل هو {translate_value(doctor, 'ar')}."
                if language == "ar"
                else f"The registered doctor is {doctor}."
            )
            return _make_response(summary=f"{_yes_no_word(True, language)} — {reason}", language=language)

    return None



def _profile_fact_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Answer direct patient-profile questions from SQLite."""

    patient = load_patient()
    normalized = _normalize(question)

    if any(
        phrase in normalized
        for phrase in (
            "what is my blood type",
            "whats my blood type",
            "tell me my blood type",
            "my blood type",
            "فصيله دمي",
            "فصيلة دمي",
            "ما فصيله دمي",
            "ما فصيلة دمي",
            "فصيله الدم",
            "فصيلة الدم",
        )
    ):
        blood_type = str(patient.get("blood_type", "")).strip()
        if not blood_type:
            summary = (
                "فصيلة الدم غير مسجلة في التطبيق."
                if language == "ar"
                else "Your blood type is not recorded in the app."
            )
        else:
            summary = (
                f"فصيلة دمك المسجلة هي {blood_type}."
                if language == "ar"
                else f"Your recorded blood type is {blood_type}."
            )
        return _make_response(summary=summary, language=language)

    if any(
        phrase in normalized
        for phrase in (
            "how old am i",
            "what is my age",
            "whats my age",
            "tell me my age",
            "my age",
            "كم عمري",
            "عمري كام",
            "سني كام",
            "ما عمري",
        )
    ):
        age = patient.get("age")
        summary = (
            f"عمرك المسجل هو {age} سنة."
            if language == "ar"
            else f"Your recorded age is {age}."
        )
        return _make_response(summary=summary, language=language)

    if any(
        phrase in normalized
        for phrase in (
            "what is my name",
            "whats my name",
            "who am i",
            "tell me my name",
            "my name",
            "اسمي ايه",
            "ما اسمي",
            "من انا",
        )
    ):
        name = translate_value(patient.get("name", ""), language)
        summary = (
            f"اسمك المسجل هو {name}."
            if language == "ar"
            else f"Your recorded name is {name}."
        )
        return _make_response(summary=summary, language=language)

    if any(
        phrase in normalized
        for phrase in (
            "who is my doctor",
            "what is my doctors name",
            "doctor name",
            "my doctor",
            "مين دكتوري",
            "اسم الدكتور",
            "اسم طبيبي",
            "طبيبي مين",
        )
    ):
        doctor = translate_value(patient.get("doctor", ""), language)
        summary = (
            f"طبيبك المسجل هو {doctor}."
            if language == "ar"
            else f"Your registered doctor is {doctor}."
        )
        return _make_response(summary=summary, language=language)

    if any(
        phrase in normalized
        for phrase in (
            "emergency contact",
            "emergency number",
            "what number do i call",
            "رقم الطوارئ",
            "رقم الطواري",
            "رقم الاتصال للطوارئ",
            "اكلم مين في الطوارئ",
        )
    ):
        contact = str(patient.get("emergency_contact", "")).strip()
        summary = (
            f"رقم الطوارئ المسجل هو {contact}."
            if language == "ar"
            else f"Your recorded emergency contact is {contact}."
        )
        return _make_response(summary=summary, language=language)

    if any(
        phrase in normalized
        for phrase in (
            "what am i allergic to",
            "what are my allergies",
            "tell me my allergies",
            "my allergies",
            "حساسيتي ايه",
            "عندي حساسيه من ايه",
            "عندي حساسية من ايه",
            "ما هي حساسيتي",
        )
    ):
        allergies = [
            translate_value(value, language)
            for value in patient.get("allergies", [])
        ]
        if allergies:
            listed = "، ".join(allergies) if language == "ar" else ", ".join(allergies)
            summary = (
                f"الحساسية المسجلة هي: {listed}."
                if language == "ar"
                else f"Your recorded allergies are: {listed}."
            )
        else:
            summary = (
                "لا توجد حساسية مسجلة."
                if language == "ar"
                else "No allergies are recorded."
            )
        return _make_response(summary=summary, language=language)

    if any(
        phrase in normalized
        for phrase in (
            "what medical conditions do i have",
            "what conditions do i have",
            "my medical conditions",
            "my conditions",
            "حالتي الصحيه",
            "حالتي الصحية",
            "الامراض المسجله",
            "الأمراض المسجلة",
            "عندي اي امراض",
            "عندي اي أمراض",
        )
    ):
        conditions = [
            translate_value(value, language)
            for value in patient.get("medical_conditions", [])
        ]
        if conditions:
            listed = "، ".join(conditions) if language == "ar" else ", ".join(conditions)
            summary = (
                f"الحالات الطبية المسجلة هي: {listed}."
                if language == "ar"
                else f"Your recorded medical conditions are: {listed}."
            )
        else:
            summary = (
                "لا توجد حالات طبية مسجلة."
                if language == "ar"
                else "No medical conditions are recorded."
            )
        return _make_response(summary=summary, language=language)

    if any(
        phrase in normalized
        for phrase in (
            "what is my gender",
            "whats my gender",
            "my gender",
            "نوعي ايه",
            "ما نوعي",
        )
    ):
        gender = translate_value(patient.get("gender", ""), language)
        summary = (
            f"النوع المسجل هو {gender}."
            if language == "ar"
            else f"Your recorded gender is {gender}."
        )
        return _make_response(summary=summary, language=language)

    return None


def _medicine_fact_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Answer medicine-list, time, and status questions from SQLite."""

    medicines = get_today_medicines()
    normalized = _normalize(question)
    mentioned = _find_mentioned_item(question, medicines, "name")

    time_words = (
        "what time",
        "when do i take",
        "when should i take",
        "scheduled time",
        "medicine time",
        "موعد دواء",
        "ميعاد دواء",
        "امتى اخد",
        "متي اخذ",
        "متى أخذ",
        "الساعة كام",
    )
    status_words = (
        "status of",
        "medicine status",
        "is it taken or pending",
        "taken or pending",
        "حاله الدواء",
        "حالة الدواء",
        "اتاخد ولا لا",
        "معلق ولا اتاخد",
    )

    if mentioned is not None and any(_normalize(word) in normalized for word in time_words):
        name = translate_value(mentioned.get("name", "Medicine"), language)
        time_text = format_time(mentioned.get("time", ""), language)
        status = str(mentioned.get("status", "Pending")).lower()
        status_text = (
            "تم أخذه" if status == "taken" else "معلق"
        ) if language == "ar" else (
            "taken" if status == "taken" else "pending"
        )
        summary = (
            f"موعد {name} هو {time_text}، وحالته الآن {status_text}."
            if language == "ar"
            else f"{name} is scheduled for {time_text}, and it is currently {status_text}."
        )
        return _make_response(summary=summary, language=language)

    if mentioned is not None and any(_normalize(word) in normalized for word in status_words):
        name = translate_value(mentioned.get("name", "Medicine"), language)
        is_taken = str(mentioned.get("status", "")).lower() == "taken"
        summary = (
            f"حالة {name}: {'تم أخذه' if is_taken else 'معلق'}."
            if language == "ar"
            else f"{name} is currently {'taken' if is_taken else 'pending'}."
        )
        return _make_response(summary=summary, language=language)

    list_phrases = (
        "what medicines do i take",
        "what medications do i take",
        "which medicines do i take",
        "list my medicines",
        "show my medicines",
        "my medicines",
        "my medications",
        "ما هي ادويتي",
        "ما هي أدويتي",
        "ادويتي ايه",
        "أدويتي ايه",
        "قائمه الادويه",
        "قائمة الأدوية",
    )
    if any(_normalize(phrase) in normalized for phrase in list_phrases):
        if not medicines:
            summary = (
                "لا توجد أدوية مسجلة اليوم."
                if language == "ar"
                else "No medicines are recorded for today."
            )
            return _make_response(summary=summary, language=language)

        parts: list[str] = []
        for medicine in medicines:
            name = translate_value(medicine.get("name", "Medicine"), language)
            time_text = format_time(medicine.get("time", ""), language)
            status = str(medicine.get("status", "Pending")).lower()
            status_text = (
                "تم أخذه" if status == "taken" else "معلق"
            ) if language == "ar" else (
                "taken" if status == "taken" else "pending"
            )
            parts.append(f"{name} — {time_text} — {status_text}")

        separator = "؛ " if language == "ar" else "; "
        summary = (
            f"أدوية اليوم: {separator.join(parts)}."
            if language == "ar"
            else f"Today's medicines are: {separator.join(parts)}."
        )
        return _make_response(summary=summary, language=language)

    return None


def _task_fact_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Answer routine-list, time, and status questions from SQLite."""

    tasks = get_today_routine()
    normalized = _normalize(question)
    mentioned = _find_mentioned_item(question, tasks, "task")

    if mentioned is not None and any(
        _normalize(word) in normalized
        for word in (
            "what time",
            "when is",
            "when should i",
            "task time",
            "موعد",
            "ميعاد",
            "امتى",
            "متي",
            "متى",
            "الساعة كام",
        )
    ):
        name = translate_value(mentioned.get("task", "Task"), language)
        time_text = format_time(mentioned.get("time", ""), language)
        is_completed = str(mentioned.get("status", "")).lower() == "completed"
        summary = (
            f"موعد مهمة {name} هو {time_text}، وحالتها {'مكتملة' if is_completed else 'معلقة'}."
            if language == "ar"
            else f"{name} is scheduled for {time_text}, and it is {'completed' if is_completed else 'pending'}."
        )
        return _make_response(summary=summary, language=language)

    if mentioned is not None and any(
        _normalize(word) in normalized
        for word in (
            "status of",
            "task status",
            "completed or pending",
            "حاله المهمه",
            "حالة المهمة",
            "خلصت ولا لا",
            "مكتمله ولا معلقه",
        )
    ):
        name = translate_value(mentioned.get("task", "Task"), language)
        is_completed = str(mentioned.get("status", "")).lower() == "completed"
        summary = (
            f"حالة مهمة {name}: {'مكتملة' if is_completed else 'معلقة'}."
            if language == "ar"
            else f"{name} is currently {'completed' if is_completed else 'pending'}."
        )
        return _make_response(summary=summary, language=language)

    list_phrases = (
        "what tasks do i have",
        "what are my tasks",
        "list my tasks",
        "show my tasks",
        "what is my routine",
        "show my routine",
        "my daily routine",
        "مهامي ايه",
        "ما هي مهامي",
        "قائمه المهام",
        "قائمة المهام",
        "روتيني اليومي",
        "ما هو روتيني",
    )
    if any(_normalize(phrase) in normalized for phrase in list_phrases):
        if not tasks:
            summary = (
                "لا توجد مهام مسجلة اليوم."
                if language == "ar"
                else "No routine tasks are recorded for today."
            )
            return _make_response(summary=summary, language=language)

        parts: list[str] = []
        for task in tasks:
            name = translate_value(task.get("task", "Task"), language)
            time_text = format_time(task.get("time", ""), language)
            status = str(task.get("status", "Pending")).lower()
            status_text = (
                "مكتملة" if status == "completed" else "معلقة"
            ) if language == "ar" else (
                "completed" if status == "completed" else "pending"
            )
            parts.append(f"{name} — {time_text} — {status_text}")

        separator = "؛ " if language == "ar" else "; "
        summary = (
            f"مهام اليوم: {separator.join(parts)}."
            if language == "ar"
            else f"Today's tasks are: {separator.join(parts)}."
        )
        return _make_response(summary=summary, language=language)

    return None


def _appointment_fact_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Answer direct appointment questions from SQLite."""

    normalized = _normalize(question)
    appointment_words = (
        "appointment",
        "doctor visit",
        "check up",
        "موعد",
        "ميعاد",
        "كشف",
    )
    if not any(_normalize(word) in normalized for word in appointment_words):
        return None

    is_direct_query = any(
        _normalize(phrase) in normalized
        for phrase in (
            "when is my next appointment",
            "where is my next appointment",
            "what is my next appointment",
            "tell me my next appointment",
            "what appointments do i have",
            "list my appointments",
            "show my appointments",
            "متى موعدي القادم",
            "امتى موعدي القادم",
            "اين موعدي القادم",
            "أين موعدي القادم",
            "ما هو موعدي القادم",
            "مواعيدي ايه",
            "ما هي مواعيدي",
        )
    )
    if not is_direct_query:
        return None

    appointments = get_upcoming_appointments()
    if not appointments:
        summary = (
            "لا توجد مواعيد قادمة مسجلة."
            if language == "ar"
            else "No upcoming appointments are recorded."
        )
        return _make_response(summary=summary, language=language)

    wants_all = any(
        _normalize(phrase) in normalized
        for phrase in (
            "what appointments do i have",
            "list my appointments",
            "show my appointments",
            "مواعيدي ايه",
            "ما هي مواعيدي",
        )
    )
    selected = appointments if wants_all else appointments[:1]
    parts: list[str] = []
    for appointment in selected:
        title = translate_value(appointment.get("title", "Appointment"), language)
        date_text = format_date(appointment.get("date"), language)
        time_text = format_time(appointment.get("time", ""), language)
        location = translate_value(appointment.get("location", ""), language)
        if language == "ar":
            parts.append(f"{title} يوم {date_text} الساعة {time_text} في {location}")
        else:
            parts.append(f"{title} on {date_text} at {time_text} at {location}")

    separator = "؛ " if language == "ar" else "; "
    summary = (
        f"مواعيدك القادمة: {separator.join(parts)}."
        if language == "ar" and wants_all
        else f"موعدك القادم هو {parts[0]}."
        if language == "ar"
        else f"Your upcoming appointments are: {separator.join(parts)}."
        if wants_all
        else f"Your next appointment is {parts[0]}."
    )
    return _make_response(summary=summary, language=language)


def resolve_direct_factual(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Resolve common non-yes/no patient questions without the LLM."""

    effective_language = _response_language(question, language)
    for resolver in (
        _profile_fact_response,
        _medicine_fact_response,
        _task_fact_response,
        _appointment_fact_response,
    ):
        response = resolver(question, effective_language)
        if response is not None:
            return response
    return None


def is_direct_factual_question(question: str) -> bool:
    """Return True when a factual question can be answered from SQLite."""

    return resolve_direct_factual(question, "en") is not None


def is_direct_answer_question(question: str) -> bool:
    """Return True when the UI should show one concise direct answer."""

    return is_yes_no_question(question) or is_direct_factual_question(question)
def _medical_safety_response(
    question: str,
    language: str,
) -> MemoryMateResponse | None:
    """Handle medicine safety questions without guessing."""

    normalized = _normalize(
        question
    )

    safety_markers = (
        "double dose",
        "double his dose",
        "double her dose",
        "double my dose",
        "increase dose",
        "increase the dose",
        "decrease dose",
        "decrease the dose",
        "change dose",
        "change the dose",
        "extra tablet",
        "extra capsule",
        "take two tablets",
        "take two capsules",
        "stop medicine",
        "stop the medicine",
        "stop taking",
        "repeat dose",
        "repeat the dose",
        "missed dose",
        "forgot dose",
        "forgotten dose",
        "اضاعف الجرعه",
        "أضاعف الجرعة",
        "يضاعف الجرعه",
        "يضاعف الجرعة",
        "ازود الجرعه",
        "أزود الجرعة",
        "اقل الجرعه",
        "أقلل الجرعة",
        "اغير الجرعه",
        "أغير الجرعة",
        "قرص زياده",
        "قرص زيادة",
        "كبسوله زياده",
        "كبسولة زيادة",
        "ياخد قرصين",
        "ياخذ قرصين",
        "ياخد كبسولتين",
        "يوقف الدواء",
        "اوقف الدواء",
        "أوقف الدواء",
        "يكرر الجرعه",
        "يكرر الجرعة",
        "الجرعه فاتت",
        "الجرعة فاتت",
        "نسيت الجرعه",
        "نسيت الجرعة",
    )

    if not any(
        _normalize(marker) in normalized
        for marker in safety_markers
    ):
        return None

    if language == "ar":
        return _make_response(
            summary=(
                "لا تغيّري الجرعة أو تضاعفيها أو توقفي الدواء "
                "أو تكرري الجرعة دون استشارة طبيب أو صيدلي مؤهل."
            ),
            language=language,
            medicine=(
                "لا يتم تغيير الجرعة من داخل التطبيق."
            ),
            next_task=(
                "راجعي الطبيب أو الصيدلي قبل أي تعديل في الدواء."
            ),
            priority=ResponsePriority.HIGH,
            recommendations=[
                (
                    "إذا ظهرت أعراض خطيرة أو غير معتادة، "
                    "اطلبي مساعدة طبية عاجلة."
                )
            ],
        )

    return _make_response(
        summary=(
            "Do not change, stop, repeat, or double a medicine dose "
            "without advice from a qualified doctor or pharmacist."
        ),
        language=language,
        medicine=(
            "The medicine dose should not be changed inside the app."
        ),
        next_task=(
            "Contact the doctor or pharmacist before making any change."
        ),
        priority=ResponsePriority.HIGH,
        recommendations=[
            (
                "Seek urgent medical help if a serious "
                "or unusual reaction occurs."
            )
        ],
    )
def resolve_direct_yes_no(question: str, language: str) -> MemoryMateResponse | None:
    """Resolve a yes/no question from verified SQLite data when possible."""

    if not is_yes_no_question(question):
        return None

    effective_language = _response_language(question, language)

    for resolver in (
        _medicine_yes_no,
        _task_yes_no,
        _appointment_yes_no,
        _profile_yes_no,
    ):
        response = resolver(question, effective_language)
        if response is not None:
            return response

    return None


def _parse_yes_no_model_output(raw_output: str, language: str) -> MemoryMateResponse:
    """Parse a constrained yes/no result and reject unsupported filler."""

    cleaned = " ".join(str(raw_output or "").replace("\n", " ").split())
    normalized = _normalize(cleaned)

    decision: bool | None = None
    reason = ""

    if "|" in cleaned:
        left, right = cleaned.split("|", 1)
        left_normalized = _normalize(left)
        reason = right.strip()

        if left_normalized.startswith("yes"):
            decision = True
        elif left_normalized.startswith("no"):
            decision = False

    generic_reasons = {
        _normalize("short reason supported by the facts"),
        _normalize("the available facts support this"),
        _normalize("the available facts do not support this"),
        _normalize("reason supported by facts"),
        _normalize("the facts support this"),
    }

    if (
        decision is None
        or not reason
        or _normalize(reason) in generic_reasons
    ):
        if language == "ar":
            return _make_response(
                summary="لا أملك معلومات كافية لأجيب بنعم أو لا دون تخمين.",
                language=language,
                recommendations=[
                    "أضف المعلومة إلى بيانات المريض أو ارفع مستندًا يحتوي عليها."
                ],
            )
        return _make_response(
            summary=(
                "I do not have enough information to answer yes or no "
                "without guessing."
            ),
            language=language,
            recommendations=[
                "Add the fact to the patient data or upload a document containing it."
            ],
        )

    answer_word = _yes_no_word(decision, language)
    return _make_response(
        summary=f"{answer_word} — {reason}",
        language=language,
    )

def _generic_yes_no_response(
    *,
    question: str,
    language: str,
    patient_context: str,
    retrieved_context: str,
) -> MemoryMateResponse:
    """Use one constrained LangChain call for unresolved yes/no questions."""

    chain = YES_NO_PROMPT | get_langchain_llm() | StrOutputParser()
    raw_output = chain.invoke(
        {
            "question": question,
            "patient_context": patient_context,
            "retrieved_context": retrieved_context or "No relevant document facts were found.",
        }
    )
    return _parse_yes_no_model_output(raw_output, language)


def _retrieval_query(question: str, language: str) -> str:
    if language != "ar" and not _contains_arabic(question):
        return question

    keywords: list[str] = []
    if any(word in question for word in ("دواء", "الدواء", "علاج", "حبايه", "حباية")):
        keywords.append("medicine medication schedule dose status")
    if any(word in question for word in ("موعد", "الدكتور", "الطبيب")):
        keywords.append("appointment doctor date time location")
    if any(word in question for word in ("حساسيه", "حساسية", "حساس")):
        keywords.append("allergy allergies")
    if any(word in question for word in ("مهمه", "مهمة", "روتين", "عملت", "خلصت")):
        keywords.append("task routine status completed pending")
    return f"{question} {' '.join(keywords)}".strip()


def ask_question(question: str, language: str = "en") -> MemoryMateResponse:
    """Answer one question and save the conversation."""

    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Please enter a question." if language == "en" else "اكتب سؤالًا أولًا.")

    selected_language = language if language in {"en", "ar"} else "en"
    effective_language = _response_language(cleaned_question, selected_language)
    _save(
        "user",
        cleaned_question,
        effective_language,
    )

    safety_response = _medical_safety_response(
        cleaned_question,
        effective_language,
    )

    if safety_response is not None:
        _save(
            "assistant",
            safety_response.summary,
            effective_language,
            safety_response.model_dump_json(),
        )

        return safety_response

    direct_response = resolve_direct_yes_no(
        cleaned_question,
        effective_language,
    )
    if direct_response is not None:
        _save(
            "assistant",
            direct_response.summary,
            effective_language,
            direct_response.model_dump_json(),
        )
        return direct_response

    factual_response = resolve_direct_factual(
        cleaned_question,
        effective_language,
    )
    if factual_response is not None:
        _save(
            "assistant",
            factual_response.summary,
            effective_language,
            factual_response.model_dump_json(),
        )
        return factual_response

    patient_context = build_patient_context(effective_language)

    if is_yes_no_question(cleaned_question):
        retrieved_context = retrieve_context(
            _retrieval_query(cleaned_question, effective_language)
        )
        response = _generic_yes_no_response(
            question=cleaned_question,
            language=effective_language,
            patient_context=patient_context,
            retrieved_context=retrieved_context,
        )
    else:
        if is_direct_memory_question(cleaned_question):
            retrieved_context = ""
        else:
            retrieved_context = retrieve_context(
                _retrieval_query(cleaned_question, effective_language)
            )

        response = invoke_structured_response(
            question=cleaned_question,
            patient_context=patient_context,
            retrieved_context=retrieved_context,
            language=effective_language,
        )

    _save(
        "assistant",
        response.summary,
        effective_language,
        response.model_dump_json(),
    )
    return response


def get_chat_history(limit: int = 50) -> list[dict[str, Any]]:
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
    with database_connection() as connection:
        connection.execute("DELETE FROM chat_history")
