"""PDF upload, FAISS indexing, medicine import, and appointment import."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from localization import t
from rag.service import (
    clear_knowledge_base,
    delete_document,
    index_pdf,
)
from services.appointment_import_service import (
    extract_appointment_from_pdf,
)
from services.appointment_service import (
    add_appointment,
)
from services.document_service import (
    list_documents,
)
from services.medicine_service import (
    add_confirmed_medicines,
)
from services.prescription_import_service import (
    extract_medicines_from_pdf,
)
from utils.file_handler import FileHandler
from utils.session import Session
from utils.settings import get_settings


_MEDICINE_CANDIDATES_KEY = (
    "prescription_medicine_candidates_v1"
)

_MEDICINE_SOURCE_KEY = (
    "prescription_medicine_source_v1"
)

_APPOINTMENT_CANDIDATE_KEY = (
    "appointment_candidate_v1"
)

_DELETE_MESSAGE_KEY = (
    "deleted_pdf_message_v1"
)


def _save_pdf(
    uploaded_file: Any,
) -> Path:
    """Save an uploaded PDF in the configured upload folder."""

    settings = get_settings()

    maximum_size = (
        settings.max_upload_mb
        * 1024
        * 1024
    )

    if uploaded_file.size > maximum_size:
        raise ValueError(
            f"Maximum upload size is "
            f"{settings.max_upload_mb} MB."
        )

    path = FileHandler.unique_path(
        settings.upload_folder,
        uploaded_file.name,
    )

    if path.suffix.lower() != ".pdf":
        raise ValueError(
            "Only PDF files are accepted."
        )

    path.write_bytes(
        uploaded_file.getbuffer()
    )

    return path


def _preview_medicines(
    language: str,
) -> None:
    """Display extracted medicines for user confirmation."""

    candidates = st.session_state.get(
        _MEDICINE_CANDIDATES_KEY,
        [],
    )

    if not candidates:
        return

    st.divider()

    st.subheader(
        (
            "💊 Medicine import preview"
            if language == "en"
            else "💊 معاينة الأدوية المستخرجة"
        )
    )

    st.warning(
        (
            "Review every row before confirming. "
            "Imported medicines are added as Pending."
        )
        if language == "en"
        else (
            "راجعي كل صف قبل التأكيد. "
            "تُضاف الأدوية بحالة معلّق."
        )
    )

    rows: list[dict[str, object]] = []

    for candidate in candidates:
        rows.append(
            {
                "Select": True,
                "Medicine": candidate.get(
                    "name",
                    "",
                ),
                "Dose": candidate.get(
                    "dosage",
                    "",
                ),
                "Time": candidate.get(
                    "time",
                    "",
                ),
                "Instructions": candidate.get(
                    "instructions",
                    "",
                ),
                "PDF status": candidate.get(
                    "source_status",
                    "",
                ),
            }
        )

    edited = st.data_editor(
        pd.DataFrame(
            rows
        ),
        hide_index=True,
        use_container_width=True,
        num_rows="fixed",
        key=(
            "prescription_medicine_"
            "preview_editor_v1"
        ),
        column_config={
            "Select": (
                st.column_config.CheckboxColumn(
                    (
                        "Add"
                        if language == "en"
                        else "إضافة"
                    )
                )
            ),
            "Medicine": (
                st.column_config.TextColumn(
                    (
                        "Medicine"
                        if language == "en"
                        else "الدواء"
                    ),
                    required=True,
                )
            ),
            "Dose": (
                st.column_config.TextColumn(
                    (
                        "Dose"
                        if language == "en"
                        else "الجرعة"
                    )
                )
            ),
            "Time": (
                st.column_config.TextColumn(
                    (
                        "Time"
                        if language == "en"
                        else "الوقت"
                    ),
                    required=True,
                    help="Example: 08:00 AM",
                )
            ),
            "Instructions": (
                st.column_config.TextColumn(
                    (
                        "Instructions"
                        if language == "en"
                        else "التعليمات"
                    )
                )
            ),
            "PDF status": (
                st.column_config.TextColumn(
                    (
                        "PDF status"
                        if language == "en"
                        else "الحالة داخل الملف"
                    ),
                    disabled=True,
                )
            ),
        },
    )

    selected = edited[
        edited["Select"] == True  # noqa: E712
    ]

    confirm_label = (
        f"Confirm and add "
        f"{len(selected)} medicine(s)"
        if language == "en"
        else (
            f"تأكيد وإضافة "
            f"{len(selected)} دواء"
        )
    )

    confirm_clicked = st.button(
        confirm_label,
        type="primary",
        disabled=selected.empty,
        key=(
            "confirm_prescription_"
            "medicine_import_v1"
        ),
    )

    if not confirm_clicked:
        return

    payload = [
        {
            "name": str(
                row["Medicine"]
            ).strip(),
            "dosage": str(
                row["Dose"]
            ).strip(),
            "time": str(
                row["Time"]
            ).strip(),
            "instructions": str(
                row["Instructions"]
            ).strip(),
        }
        for _, row in selected.iterrows()
    ]

    summary = add_confirmed_medicines(
        payload
    )

    st.session_state.pop(
        _MEDICINE_CANDIDATES_KEY,
        None,
    )

    st.session_state.pop(
        _MEDICINE_SOURCE_KEY,
        None,
    )

    if language == "en":
        st.success(
            f"Added {summary['added']} medicine(s). "
            f"Skipped {summary['duplicates']} duplicate(s) "
            f"and {summary['invalid']} invalid row(s)."
        )

    else:
        st.success(
            f"تمت إضافة {summary['added']} دواء. "
            f"تم تجاهل {summary['duplicates']} مكرر، "
            f"و{summary['invalid']} صف غير صالح."
        )


def _preview_appointment(
    language: str,
) -> None:
    """Display an extracted appointment for confirmation."""

    candidate = st.session_state.get(
        _APPOINTMENT_CANDIDATE_KEY
    )

    if not candidate:
        return

    st.divider()

    st.subheader(
        (
            "📅 Appointment import preview"
            if language == "en"
            else "📅 معاينة الموعد المستخرج"
        )
    )

    st.info(
        (
            "Review the appointment before adding it. "
            "After confirmation, the Home page will "
            "show the nearest appointment automatically."
        )
        if language == "en"
        else (
            "راجعي بيانات الموعد قبل إضافته. "
            "بعد التأكيد ستعرض الصفحة الرئيسية "
            "أقرب موعد تلقائيًا."
        )
    )

    try:
        initial_date = datetime.strptime(
            str(
                candidate.get(
                    "date",
                    "",
                )
            ),
            "%Y-%m-%d",
        ).date()

        initial_time = datetime.strptime(
            str(
                candidate.get(
                    "time",
                    "09:00 AM",
                )
            ),
            "%I:%M %p",
        ).time()

    except ValueError:
        st.error(
            (
                "The extracted appointment date or time is invalid."
                if language == "en"
                else (
                    "التاريخ أو الوقت المستخرج "
                    "للموعد غير صالح."
                )
            )
        )

        return

    with st.form(
        key="appointment_preview_form_v1",
    ):
        title = st.text_input(
            (
                "Appointment title"
                if language == "en"
                else "اسم الموعد"
            ),
            value=str(
                candidate.get(
                    "title",
                    "",
                )
            ),
        )

        appointment_date = st.date_input(
            (
                "Date"
                if language == "en"
                else "التاريخ"
            ),
            value=initial_date,
        )

        appointment_time = st.time_input(
            (
                "Time"
                if language == "en"
                else "الوقت"
            ),
            value=initial_time,
        )

        location = st.text_input(
            (
                "Location"
                if language == "en"
                else "المكان"
            ),
            value=str(
                candidate.get(
                    "location",
                    "",
                )
            ),
        )

        confirm_appointment = (
            st.form_submit_button(
                (
                    "✅ Confirm appointment"
                    if language == "en"
                    else "✅ تأكيد الموعد"
                ),
                type="primary",
                use_container_width=True,
            )
        )

    if not confirm_appointment:
        return

    clean_title = title.strip()
    clean_location = location.strip()

    if not clean_title:
        st.error(
            (
                "Appointment title is required."
                if language == "en"
                else "اسم الموعد مطلوب."
            )
        )

        return

    result = add_appointment(
        title=clean_title,
        appointment_date=(
            appointment_date.strftime(
                "%Y-%m-%d"
            )
        ),
        appointment_time=(
            appointment_time.strftime(
                "%I:%M %p"
            )
        ),
        location=clean_location,
    )

    st.session_state.pop(
        _APPOINTMENT_CANDIDATE_KEY,
        None,
    )

    if result["added"]:
        st.success(
            (
                "Appointment added successfully. "
                "It is now available on the Home page."
            )
            if language == "en"
            else (
                "تمت إضافة الموعد بنجاح، "
                "وسيظهر الآن في الصفحة الرئيسية."
            )
        )

    else:
        st.warning(
            (
                "This appointment already exists."
                if language == "en"
                else "هذا الموعد موجود بالفعل."
            )
        )


def show_upload() -> None:
    """Display the PDF upload and import page."""

    language = Session.language()

    st.title(
        f"📄 {t('upload', language)}"
    )

    st.write(
        (
            "Upload prescriptions, doctor reports, "
            "appointment documents, or medicine manuals. "
            "The PDF is indexed in FAISS and readable "
            "medicines or appointments can be imported "
            "into SQLite."
        )
        if language == "en"
        else (
            "ارفعي الوصفات أو تقارير الطبيب أو ملفات "
            "المواعيد أو أدلة الأدوية. تتم فهرسة الملف "
            "داخل FAISS، ويمكن إضافة الأدوية والمواعيد "
            "المقروءة إلى SQLite."
        )
    )

    uploaded = st.file_uploader(
        t(
            "choose_pdf",
            language,
        ),
        type=["pdf"],
        key="rag_pdf_upload",
    )

    save_clicked = st.button(
        t(
            "save_index",
            language,
        ),
        type="primary",
        key="save_index_and_extract_v1",
        disabled=uploaded is None,
    )

    if save_clicked and uploaded is not None:
        try:
            path = _save_pdf(
                uploaded
            )

            with st.spinner(
                (
                    "Indexing PDF and extracting data..."
                    if language == "en"
                    else (
                        "جارٍ فهرسة الملف "
                        "واستخراج البيانات..."
                    )
                )
            ):
                chunks = index_pdf(
                    path
                )

                medicine_candidates = (
                    extract_medicines_from_pdf(
                        path
                    )
                )

                appointment_candidate = (
                    extract_appointment_from_pdf(
                        path
                    )
                )

            st.success(
                f"{t('document_indexed', language)} "
                f"({chunks} chunks)"
            )

            st.session_state[
                _MEDICINE_CANDIDATES_KEY
            ] = medicine_candidates

            st.session_state[
                _MEDICINE_SOURCE_KEY
            ] = path.name

            # Prevent an old appointment preview from remaining.
            st.session_state.pop(
                _APPOINTMENT_CANDIDATE_KEY,
                None,
            )

            if appointment_candidate:
                st.session_state[
                    _APPOINTMENT_CANDIDATE_KEY
                ] = appointment_candidate

            if not medicine_candidates:
                st.info(
                    (
                        "No medicine candidates were detected."
                        if language == "en"
                        else (
                            "لم يتم اكتشاف أدوية "
                            "واضحة داخل الملف."
                        )
                    )
                )

            if appointment_candidate is None:
                st.info(
                    (
                        "No appointment was detected."
                        if language == "en"
                        else (
                            "لم يتم اكتشاف موعد "
                            "واضح داخل الملف."
                        )
                    )
                )

        except Exception as error:
            st.error(
                str(error)
            )

    _preview_medicines(
        language
    )

    _preview_appointment(
        language
    )

    deleted_message = st.session_state.pop(
        _DELETE_MESSAGE_KEY,
        None,
    )

    if deleted_message:
        st.success(
            deleted_message
        )

    st.divider()

    st.subheader(
        t(
            "indexed_documents",
            language,
        )
    )

    documents = list_documents()

    if not documents:
        st.info(
            t(
                "no_indexed_documents",
                language,
            )
        )

    for document in documents:
        status = (
            "مفهرس"
            if language == "ar"
            else "Indexed"
        )

        chunks_label = (
            "أجزاء"
            if language == "ar"
            else "chunks"
        )

        document_column, delete_column = (
            st.columns(
                [8, 2],
                vertical_alignment="center",
            )
        )

        with document_column:
            st.write(
                f"📄 **{document['filename']}** — "
                f"{document['chunk_count']} "
                f"{chunks_label} · {status}"
            )

        with delete_column:
            delete_clicked = st.button(
                (
                    "🗑️ حذف الملف"
                    if language == "ar"
                    else "🗑️ Delete PDF"
                ),
                key=(
                    f"delete_indexed_pdf_"
                    f"{document['id']}"
                ),
                use_container_width=True,
            )

        if delete_clicked:
            result = delete_document(
                int(
                    document["id"]
                )
            )

            if result["found"]:
                message = (
                    (
                        f"Deleted {result['filename']} "
                        f"from FAISS and the "
                        f"indexed-document list."
                    )
                    if language == "en"
                    else (
                        f"تم حذف {result['filename']} "
                        f"من FAISS وقائمة المستندات."
                    )
                )

            else:
                message = (
                    "The document no longer exists."
                    if language == "en"
                    else "لم يعد الملف موجودًا."
                )

            st.session_state[
                _DELETE_MESSAGE_KEY
            ] = message

            st.rerun()

    with st.expander(
        t(
            "clear_knowledge_base",
            language,
        )
    ):
        st.caption(
            (
                "This clears every indexed document "
                "from FAISS. It does not delete "
                "medicines or appointments already "
                "confirmed in SQLite."
            )
            if language == "en"
            else (
                "يمسح هذا كل المستندات المفهرسة "
                "من FAISS، ولا يحذف الأدوية أو "
                "المواعيد التي تمت إضافتها إلى SQLite."
            )
        )

        confirm_clear = st.checkbox(
            t(
                "confirm_clear",
                language,
            ),
            key="confirm_clear_faiss",
        )

        clear_clicked = st.button(
            t(
                "clear_knowledge_base",
                language,
            ),
            disabled=not confirm_clear,
            key="clear_faiss_button",
        )

        if clear_clicked:
            clear_knowledge_base()

            st.warning(
                t(
                    "knowledge_base_cleared",
                    language,
                )
            )

            st.rerun()