"""Deterministic semantic safety and quality checks after LLM parsing."""

from __future__ import annotations

import re
from dataclasses import dataclass

from localization import format_date, format_time, translate_value
from output_parsers.memorymate_response import MemoryMateResponse, ResponsePriority


@dataclass(frozen=True)
class ScheduledItem:
    name: str
    time: str
    status: str


@dataclass(frozen=True)
class AppointmentItem:
    title: str
    date: str
    time: str
    location: str


def _extract_items(context: str, label: str) -> list[ScheduledItem]:
    pattern = re.compile(
        rf"{label}:\s*(.*?)\s*\|\s*Time:\s*(.*?)\s*\|\s*Status:\s*([^|\n]+)",
        re.IGNORECASE,
    )
    return [
        ScheduledItem(match.group(1).strip(), match.group(2).strip(), match.group(3).strip())
        for match in pattern.finditer(context)
    ]


def _extract_appointments(context: str) -> list[AppointmentItem]:
    pattern = re.compile(
        r"Appointment:\s*(.*?)\s*\|\s*Date:\s*(.*?)\s*\|\s*Time:\s*(.*?)\s*\|\s*Location:\s*([^\n]+)",
        re.IGNORECASE,
    )
    return [
        AppointmentItem(
            match.group(1).strip(),
            match.group(2).strip(),
            match.group(3).strip(),
            match.group(4).strip(),
        )
        for match in pattern.finditer(context)
    ]


def _extract_fact(context: str, label: str) -> str:
    match = re.search(rf"^{re.escape(label)}:\s*(.+)$", context, re.IGNORECASE | re.MULTILINE)
    return match.group(1).strip() if match else ""


def _contains_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text))


def _is_weak(text: str, known_name: str = "", language: str = "en") -> bool:
    cleaned = text.strip().lower()
    weak = (
        len(cleaned) < 12
        or cleaned in {
            "not applicable",
            "no task identified",
            "medicine information",
            "answer",
            "recommendations",
        }
        or (known_name and cleaned == known_name.strip().lower())
    )
    if language == "ar" and cleaned and not _contains_arabic(text):
        weak = True
    return weak


def _contains(text: str, words: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(word in lowered for word in words)


def apply_quality_guard(
    response: MemoryMateResponse,
    *,
    question: str,
    patient_context: str,
    retrieved_context: str,
    language: str,
) -> MemoryMateResponse:
    """Return a clearer, grounded and safe structured response."""

    combined = f"{patient_context}\n{retrieved_context}"
    medicines = _extract_items(patient_context, "Medicine")
    tasks = _extract_items(patient_context, "Task")
    appointments = _extract_appointments(patient_context)

    pending_medicines = [item for item in medicines if item.status.lower() != "taken"]
    pending_tasks = [item for item in tasks if item.status.lower() != "completed"]
    next_medicine = pending_medicines[0] if pending_medicines else None
    next_task_item = pending_tasks[0] if pending_tasks else None
    next_appointment = appointments[0] if appointments else None

    medicine_question = _contains(question, ("medicine", "medication", "pill", "dose", "دواء", "الدواء", "علاج", "حباية"))
    task_question = _contains(question, ("task", "routine", "do now", "what should i do", "مهمة", "روتين", "أعمل", "أفعل", "ماذا أفعل"))
    appointment_question = _contains(question, ("appointment", "doctor visit", "check-up", "موعد", "ميعاد"))
    allergy_question = _contains(question, ("allergy", "allergic", "حساسية", "حساس"))
    doctor_question = _contains(question, ("who is my doctor", "doctor name", "طبيبي", "اسم الطبيب"))
    daily_summary_question = _contains(question, ("daily summary", "summary of today", "ملخص", "لخص"))
    urgent = _contains(question, ("emergency", "chest pain", "cannot breathe", "unconscious", "stroke", "طوارئ", "ألم صدر", "لا أستطيع التنفس", "فاقد الوعي", "جلطة"))
    missed = _contains(question, ("missed", "forgot", "late", "نسيت", "فات", "متأخر"))

    medicine = response.medicine
    next_task = response.next_task
    summary = response.summary
    recommendations = list(response.recommendations)

    if language == "ar":
        if next_medicine:
            medicine_name = translate_value(next_medicine.name, "ar")
            medicine_time = format_time(next_medicine.time, "ar")
        else:
            medicine_name = ""
            medicine_time = ""

        if next_task_item:
            task_name = translate_value(next_task_item.name, "ar")
            task_time = format_time(next_task_item.time, "ar")
        else:
            task_name = ""
            task_time = ""

        if appointment_question and next_appointment:
            appointment_title = translate_value(next_appointment.title, "ar")
            appointment_location = translate_value(next_appointment.location, "ar")
            appointment_date = format_date(next_appointment.date, "ar")
            appointment_time = format_time(next_appointment.time, "ar")
            medicine = "لا ينطبق"
            next_task = f"استعد لموعد {appointment_title} يوم {appointment_date} الساعة {appointment_time}."
            summary = f"موعدك القادم هو {appointment_title} يوم {appointment_date} الساعة {appointment_time} في {appointment_location}."
            safe_recommendations = [
                "احتفظ بتفاصيل الموعد في مكان واضح.",
                "اطلب مساعدة مقدم الرعاية عند الحاجة.",
            ]
        elif allergy_question:
            allergies = _extract_fact(patient_context, "Allergies") or "لا توجد معلومات مسجلة"
            allergies = "، ".join(translate_value(item.strip(), "ar") for item in allergies.split(","))
            medicine = "لا ينطبق"
            next_task = "أخبر الطبيب أو مقدم الرعاية بهذه الحساسية قبل تناول أي دواء جديد."
            summary = f"الحساسية المسجلة هي: {allergies}."
            safe_recommendations = [
                "لا تتناول دواءً جديدًا دون مراجعة الطبيب.",
                "احتفظ بمعلومة الحساسية مع بياناتك الطبية.",
            ]
        elif doctor_question:
            doctor = translate_value(_extract_fact(patient_context, "Doctor") or "غير محدد", "ar")
            medicine = "لا ينطبق"
            next_task = "تواصل مع الطبيب أو مقدم الرعاية عند الحاجة."
            summary = f"الطبيب المسجل هو {doctor}."
            safe_recommendations = ["احتفظ ببيانات التواصل مع الطبيب في مكان واضح."]
        elif daily_summary_question:
            taken_count = sum(item.status.lower() == "taken" for item in medicines)
            completed_count = sum(item.status.lower() == "completed" for item in tasks)
            medicine = (
                f"تم أخذ {taken_count} من أصل {len(medicines)} أدوية اليوم."
                if medicines
                else "لا توجد أدوية مسجلة اليوم."
            )
            next_task = (
                f"المهمة التالية هي {task_name} الساعة {task_time}."
                if next_task_item
                else "لا توجد مهام معلقة اليوم."
            )
            summary = f"اكتملت {completed_count} من أصل {len(tasks)} مهام، و{len(pending_medicines)} أدوية ما زالت معلقة."
            safe_recommendations = [
                "راجع العناصر المعلقة واحدة تلو الأخرى.",
                "أكد أخذ الدواء أو إكمال المهمة داخل التطبيق.",
            ]
        else:
            if next_medicine and (medicine_question or _is_weak(medicine, next_medicine.name, "ar")):
                medicine = f"الدواء التالي هو {medicine_name} في الساعة {medicine_time}."
            elif not medicine_question and _is_weak(medicine, language="ar"):
                medicine = "لا ينطبق"

            if next_medicine and medicine_question:
                next_task = f"خذ {medicine_name} في الساعة {medicine_time} حسب الوصفة."
            elif next_task_item and (task_question or _is_weak(next_task, next_task_item.name, "ar")):
                next_task = f"المهمة التالية هي {task_name} في الساعة {task_time}."
            elif _is_weak(next_task, language="ar"):
                next_task = "لا توجد مهمة محددة حاليًا."

            if next_medicine and medicine_question:
                summary = f"دواؤك التالي هو {medicine_name} وموعده الساعة {medicine_time}."
            elif next_task_item and task_question:
                summary = f"خطوتك التالية هي {task_name} في الساعة {task_time}."
            elif _is_weak(summary, language="ar"):
                summary = "لم أجد إجابة واضحة في المعلومات المتاحة."

            if next_medicine and medicine_question:
                safe_recommendations = [
                    f"جهّز {medicine_name} قبل موعده.",
                    "أكد أخذ الدواء داخل التطبيق بعد تناوله.",
                    "اسأل مقدم الرعاية إذا لم تكن متأكدًا.",
                ]
            elif next_task_item:
                safe_recommendations = [
                    f"ابدأ بمهمة {task_name} خطوة بخطوة.",
                    "اطلب مساعدة مقدم الرعاية عند الحاجة.",
                ]
            else:
                safe_recommendations = ["اتبع خطة الرعاية الحالية واسأل مقدم الرعاية عند عدم التأكد."]

        if not recommendations or any(not _contains_arabic(item) for item in recommendations):
            recommendations = safe_recommendations

    else:
        if appointment_question and next_appointment:
            medicine = "Not applicable"
            next_task = (
                f"Prepare for {next_appointment.title} on {format_date(next_appointment.date, 'en')} "
                f"at {format_time(next_appointment.time, 'en')}."
            )
            summary = (
                f"Your next appointment is {next_appointment.title} on {format_date(next_appointment.date, 'en')} "
                f"at {format_time(next_appointment.time, 'en')} at {next_appointment.location}."
            )
            safe_recommendations = [
                "Keep the appointment details somewhere visible.",
                "Ask a caregiver for help when needed.",
            ]
        elif allergy_question:
            allergies = _extract_fact(patient_context, "Allergies") or "No allergies recorded"
            medicine = "Not applicable"
            next_task = "Tell the doctor or caregiver about this allergy before taking a new medicine."
            summary = f"The recorded allergy information is: {allergies}."
            safe_recommendations = [
                "Do not take a new medicine without medical guidance.",
                "Keep allergy information with the medical record.",
            ]
        elif doctor_question:
            doctor = _extract_fact(patient_context, "Doctor") or "Not specified"
            medicine = "Not applicable"
            next_task = "Contact the doctor or caregiver when needed."
            summary = f"The registered doctor is {doctor}."
            safe_recommendations = ["Keep the doctor's contact information easy to find."]
        elif daily_summary_question:
            taken_count = sum(item.status.lower() == "taken" for item in medicines)
            completed_count = sum(item.status.lower() == "completed" for item in tasks)
            medicine = (
                f"{taken_count} of {len(medicines)} medicines have been taken today."
                if medicines
                else "No medicines are registered today."
            )
            next_task = (
                f"The next task is {next_task_item.name} at {next_task_item.time}."
                if next_task_item
                else "No routine tasks are pending today."
            )
            summary = (
                f"{completed_count} of {len(tasks)} tasks are complete, and "
                f"{len(pending_medicines)} medicines are still pending."
            )
            safe_recommendations = [
                "Review the pending items one at a time.",
                "Mark medicines and tasks after they are completed.",
            ]
        else:
            if next_medicine and (medicine_question or _is_weak(medicine, next_medicine.name)):
                medicine = f"The next medicine is {next_medicine.name} at {next_medicine.time}."
            elif not medicine_question and _is_weak(medicine):
                medicine = "Not applicable"

            if next_medicine and medicine_question:
                next_task = f"Take {next_medicine.name} at {next_medicine.time} as prescribed."
            elif next_task_item and (task_question or _is_weak(next_task, next_task_item.name)):
                next_task = f"The next task is {next_task_item.name} at {next_task_item.time}."
            elif _is_weak(next_task):
                next_task = "No task identified"

            if next_medicine and medicine_question:
                summary = f"Your next medicine is {next_medicine.name}, scheduled for {next_medicine.time}."
            elif next_task_item and task_question:
                summary = f"Your next step is {next_task_item.name} at {next_task_item.time}."
            elif _is_weak(summary):
                summary = "I could not find a clear answer in the available information."

            if next_medicine and medicine_question:
                safe_recommendations = [
                    f"Keep {next_medicine.name} ready before its scheduled time.",
                    "Mark the medicine as taken in the application afterward.",
                    "Ask a caregiver if you are unsure.",
                ]
            elif next_task_item:
                safe_recommendations = [
                    f"Start {next_task_item.name} one step at a time.",
                    "Ask a caregiver for help when needed.",
                ]
            else:
                safe_recommendations = ["Follow the current care plan and ask a caregiver if you are unsure."]

        if not recommendations or all(_is_weak(item) for item in recommendations):
            recommendations = safe_recommendations

    if urgent:
        priority = ResponsePriority.URGENT
    elif missed:
        priority = ResponsePriority.HIGH
    elif medicine_question or task_question or appointment_question:
        priority = ResponsePriority.MEDIUM
    else:
        priority = ResponsePriority.LOW

    return MemoryMateResponse(
        medicine=medicine,
        next_task=next_task,
        summary=summary,
        priority=priority,
        recommendations=recommendations[:3],
    )
