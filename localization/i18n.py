"""English/Arabic localization helpers for MemoryMate AI Lite."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any


TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "app_name": "MemoryMate AI Lite",
        "tagline": "Memory support, one step at a time",
        "home": "Home",
        "medicines": "Medicines",
        "routine": "Daily Routine",
        "chat": "AI Chat",
        "upload": "Upload Documents",
        "summary": "Daily Summary",
        "notifications": "Notifications",
        "analytics": "Analytics",
        "voice": "Voice Chat Simulation",
        "faces": "Face Recognition",
        "about": "About",
        "daily_support": "Daily Support",
        "smart_features": "Smart Features",
        "project": "Project",
        "language": "Language",
        "english": "English",
        "arabic": "العربية",
        "welcome": "Welcome, {name}",
        "today_is": "Today is {date}",
        "patient_profile": "Patient profile",
        "next_appointment": "Next appointment",
        "todays_medicines": "Today's medicines",
        "todays_tasks": "Today's tasks",
        "no_medicines": "No medicines are scheduled today.",
        "no_tasks": "No routine tasks are scheduled today.",
        "mark_taken": "Mark as taken",
        "taken": "Taken",
        "undo": "Undo",
        "mark_complete": "Mark complete",
        "completed": "Completed",
        "pending": "Pending",
        "ask_placeholder": "Ask MemoryMate AI...",
        "thinking": "MemoryMate is thinking...",
        "clear_chat": "Clear chat",
        "medicine_information": "Medicine information",
        "next_task": "Next task",
        "answer_summary": "Answer",
        "priority": "Priority",
        "recommendations": "Recommendations",
        "generate_summary": "Generate AI summary",
        "save_index": "Save and index document",
        "choose_pdf": "Choose a PDF file",
        "document_indexed": "Document indexed successfully.",
        "voice_simulation_help": "This is a classroom simulation. Choose or type a transcript instead of using a live microphone.",
        "simulate_listening": "Simulate listening",
        "send_transcript": "Send transcript to MemoryMate",
        "known_people": "Known people",
        "register_person": "Register a known person",
        "recognize_face": "Recognize a face",
        "mark_read": "Mark as read",
        "mark_all_read": "Mark all as read",
        "no_notifications": "No notifications right now.",
        "daily_reset_note": "Medicine and routine status reset automatically on the first app run of each new day.",
        "reset_today": "Reset today's status",
        "status": "Status",
        "time": "Time",
        "date": "Date",
        "location": "Location",
        "doctor": "Doctor",
        "age": "Age",
        "gender": "Gender",
        "blood_type": "Blood type",
        "emergency_contact": "Emergency contact",
        "medical_conditions": "Medical conditions",
        "allergies": "Allergies",
        "no_upcoming_appointment": "No upcoming appointment.",
        "indexed_documents": "Indexed documents",
        "no_indexed_documents": "No indexed documents yet.",
        "clear_knowledge_base": "Clear FAISS knowledge base",
        "knowledge_base_cleared": "FAISS knowledge base cleared.",
        "confirm_clear": "I understand that this removes the indexed document knowledge.",
        "daily_status": "Daily status",
        "status_details": "Status details",
        "documents": "Documents",
        "ai_questions": "AI questions",
        "pending_actions": "Pending actions",
        "compliance": "Compliance",
        "transcript": "Transcript",
        "simulated_question": "Simulated spoken question",
        "simulate_playback": "Simulate voice playback",
        "playback_complete": "Voice playback simulation completed.",
        "register": "Register",
        "name": "Name",
        "relationship": "Relationship",
        "known_face_image": "Clear face image of the known person",
        "face_to_recognize": "Face to recognize",
        "delete": "Delete",
        "structured_json": "Structured JSON",
    },
    "ar": {
        "app_name": "ميموري ميت للذكاء الاصطناعي",
        "tagline": "دعم للذاكرة خطوة بخطوة",
        "home": "الرئيسية",
        "medicines": "الأدوية",
        "routine": "الروتين اليومي",
        "chat": "المحادثة الذكية",
        "upload": "رفع المستندات",
        "summary": "الملخص اليومي",
        "notifications": "التنبيهات",
        "analytics": "التحليلات",
        "voice": "محاكاة المحادثة الصوتية",
        "faces": "التعرف على الوجوه",
        "about": "عن المشروع",
        "daily_support": "الدعم اليومي",
        "smart_features": "المميزات الذكية",
        "project": "المشروع",
        "language": "اللغة",
        "english": "English",
        "arabic": "العربية",
        "welcome": "أهلاً، {name}",
        "today_is": "اليوم هو {date}",
        "patient_profile": "بيانات المريض",
        "next_appointment": "الموعد القادم",
        "todays_medicines": "أدوية اليوم",
        "todays_tasks": "مهام اليوم",
        "no_medicines": "لا توجد أدوية مجدولة اليوم.",
        "no_tasks": "لا توجد مهام مجدولة اليوم.",
        "mark_taken": "تأكيد أخذ الدواء",
        "taken": "تم أخذه",
        "undo": "تراجع",
        "mark_complete": "تأكيد الإنجاز",
        "completed": "مكتمل",
        "pending": "معلّق",
        "ask_placeholder": "اسأل ميموري ميت...",
        "thinking": "ميموري ميت يفكر...",
        "clear_chat": "مسح المحادثة",
        "medicine_information": "معلومات الدواء",
        "next_task": "المهمة التالية",
        "answer_summary": "الإجابة",
        "priority": "الأولوية",
        "recommendations": "التوصيات",
        "generate_summary": "إنشاء الملخص الذكي",
        "save_index": "حفظ وفهرسة المستند",
        "choose_pdf": "اختر ملف PDF",
        "document_indexed": "تمت فهرسة المستند بنجاح.",
        "voice_simulation_help": "هذه محاكاة تعليمية. اختر أو اكتب النص بدل استخدام ميكروفون مباشر.",
        "simulate_listening": "محاكاة الاستماع",
        "send_transcript": "إرسال النص إلى ميموري ميت",
        "known_people": "الأشخاص المعروفون",
        "register_person": "تسجيل شخص معروف",
        "recognize_face": "التعرف على وجه",
        "mark_read": "تحديد كمقروء",
        "mark_all_read": "تحديد الكل كمقروء",
        "no_notifications": "لا توجد تنبيهات حاليًا.",
        "daily_reset_note": "تعود حالة الأدوية والمهام إلى معلّق تلقائيًا عند أول تشغيل للتطبيق في كل يوم جديد.",
        "reset_today": "إعادة حالة اليوم",
        "status": "الحالة",
        "time": "الوقت",
        "date": "التاريخ",
        "location": "المكان",
        "doctor": "الطبيب",
        "age": "العمر",
        "gender": "النوع",
        "blood_type": "فصيلة الدم",
        "emergency_contact": "رقم الطوارئ",
        "medical_conditions": "الحالات الطبية",
        "allergies": "الحساسية",
        "no_upcoming_appointment": "لا يوجد موعد قادم.",
        "indexed_documents": "المستندات المفهرسة",
        "no_indexed_documents": "لا توجد مستندات مفهرسة حتى الآن.",
        "clear_knowledge_base": "مسح قاعدة معرفة FAISS",
        "knowledge_base_cleared": "تم مسح قاعدة معرفة FAISS.",
        "confirm_clear": "أفهم أن هذا سيحذف المعرفة المفهرسة من المستندات.",
        "daily_status": "الحالة اليومية",
        "status_details": "تفاصيل الحالة",
        "documents": "المستندات",
        "ai_questions": "أسئلة الذكاء الاصطناعي",
        "pending_actions": "الإجراءات المعلقة",
        "compliance": "نسبة الالتزام",
        "transcript": "النص الناتج من الصوت",
        "simulated_question": "السؤال الصوتي المحاكى",
        "simulate_playback": "محاكاة تشغيل الرد صوتيًا",
        "playback_complete": "اكتملت محاكاة تشغيل الرد الصوتي.",
        "register": "تسجيل",
        "name": "الاسم",
        "relationship": "صلة القرابة",
        "known_face_image": "صورة واضحة لوجه الشخص المعروف",
        "face_to_recognize": "الوجه المراد التعرف عليه",
        "delete": "حذف",
        "structured_json": "بيانات JSON المنظمة",
    },
}


DYNAMIC_VALUE_TRANSLATIONS: dict[str, str] = {
    "Ahmed Hassan": "أحمد حسن",
    "Dr. Mohamed Ali": "د. محمد علي",
    "Male": "ذكر",
    "Female": "أنثى",
    "Alzheimer's Disease": "مرض ألزهايمر",
    "Hypertension": "ارتفاع ضغط الدم",
    "Penicillin": "البنسلين",
    "Donepezil": "دونيبيزيل",
    "Vitamin D": "فيتامين د",
    "Aspirin": "أسبرين",
    "Memantine": "ميمانتين",
    "Take Morning Walk": "المشي الصباحي",
    "Breakfast": "الإفطار",
    "Read Newspaper": "قراءة الجريدة",
    "Lunch": "الغداء",
    "Evening Exercise": "التمارين المسائية",
    "Dinner": "العشاء",
    "Neurologist Check-up": "فحص طبيب الأعصاب",
    "Blood Test": "تحليل دم",
    "Cairo Medical Center": "مركز القاهرة الطبي",
    "Al Salam Laboratory": "معمل السلام",
    "Pending": "معلّق",
    "Completed": "مكتمل",
    "Taken": "تم أخذه",
    "Upcoming": "قادم",
    "Daughter": "ابنة",
    "Son": "ابن",
    "Wife": "زوجة",
    "Husband": "زوج",
    "Doctor": "طبيب",
    "Caregiver": "مقدم رعاية",
    "Friend": "صديق",
}

ARABIC_WEEKDAYS = {
    "Monday": "الاثنين",
    "Tuesday": "الثلاثاء",
    "Wednesday": "الأربعاء",
    "Thursday": "الخميس",
    "Friday": "الجمعة",
    "Saturday": "السبت",
    "Sunday": "الأحد",
}

ARABIC_MONTHS = {
    "January": "يناير",
    "February": "فبراير",
    "March": "مارس",
    "April": "أبريل",
    "May": "مايو",
    "June": "يونيو",
    "July": "يوليو",
    "August": "أغسطس",
    "September": "سبتمبر",
    "October": "أكتوبر",
    "November": "نوفمبر",
    "December": "ديسمبر",
}


def t(key: str, language: str = "en", **values: Any) -> str:
    selected = language if language in TRANSLATIONS else "en"
    template = TRANSLATIONS[selected].get(key, TRANSLATIONS["en"].get(key, key))
    try:
        return template.format(**values)
    except (KeyError, ValueError):
        return template


def language_label(code: str) -> str:
    return "العربية" if code == "ar" else "English"


def translate_value(value: object, language: str = "en") -> str:
    text = str(value or "").strip()
    if language != "ar":
        return text
    return DYNAMIC_VALUE_TRANSLATIONS.get(text, text)


def format_time(value: object, language: str = "en") -> str:
    text = str(value or "").strip()
    if not text:
        return "-"
    if language == "ar":
        return text.replace("AM", "ص").replace("PM", "م")
    return text


def format_date(value: object | None = None, language: str = "en", include_weekday: bool = True) -> str:
    if value is None:
        parsed = datetime.now()
    elif isinstance(value, datetime):
        parsed = value
    elif isinstance(value, date):
        parsed = datetime.combine(value, datetime.min.time())
    else:
        text = str(value).strip()
        parsed = None
        for pattern in ("%Y-%m-%d", "%Y-%m-%d %I:%M %p", "%Y-%m-%d %H:%M"):
            try:
                parsed = datetime.strptime(text, pattern)
                break
            except ValueError:
                continue
        if parsed is None:
            return text

    if language == "ar":
        weekday = ARABIC_WEEKDAYS.get(parsed.strftime("%A"), parsed.strftime("%A"))
        month = ARABIC_MONTHS.get(parsed.strftime("%B"), parsed.strftime("%B"))
        date_text = f"{parsed.day} {month} {parsed.year}"
        return f"{weekday}، {date_text}" if include_weekday else date_text

    return parsed.strftime("%A, %d %B %Y" if include_weekday else "%d %B %Y")


def status_label(value: object, language: str = "en") -> str:
    return translate_value(value, language)
