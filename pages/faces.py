"""Known-person registration and offline face-similarity demo."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

from localization import t
from services.face_recognition_service import (
    FaceRecognitionError,
    recognize_person,
    register_known_person,
)
from services.known_people_service import (
    delete_known_person,
    list_known_people,
    update_known_person,
)
from services.person_localization_service import (
    is_female_relationship,
    localize_person_name,
    localize_relationship,
)
from utils.session import Session


def _error_message(
    error: Exception,
    language: str,
) -> str:
    """Return a friendly localized image-processing error."""

    if language == "en":
        return str(error)

    return (
        "تعذر معالجة الصورة. "
        "استخدم صورة واضحة لوجه أمامي واحد."
    )


def _render_speech_buttons(
    text: str,
    language: str,
) -> None:
    """Read the recognized person's name and relationship aloud."""

    encoded_text = base64.b64encode(
        text.encode("utf-8")
    ).decode("ascii")

    speech_language = (
        "ar-EG"
        if language == "ar"
        else "en-US"
    )

    listen_label = (
        "🔊 استمع إلى النتيجة"
        if language == "ar"
        else "🔊 Listen to result"
    )

    stop_label = (
        "⏹️ إيقاف الصوت"
        if language == "ar"
        else "⏹️ Stop audio"
    )

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
    </head>

    <body style="
        margin: 0;
        padding: 0;
        font-family: Arial, sans-serif;
        background: transparent;
    ">
        <div style="
            display: flex;
            gap: 10px;
            width: 100%;
        ">
            <button
                id="listenButton"
                type="button"
                style="
                    flex: 1;
                    padding: 12px 16px;
                    border: none;
                    border-radius: 8px;
                    background-color: #2563eb;
                    color: white;
                    font-size: 16px;
                    cursor: pointer;
                "
            >
                {listen_label}
            </button>

            <button
                id="stopButton"
                type="button"
                style="
                    flex: 1;
                    padding: 12px 16px;
                    border: 1px solid #d0d7de;
                    border-radius: 8px;
                    background-color: white;
                    color: #111827;
                    font-size: 16px;
                    cursor: pointer;
                "
            >
                {stop_label}
            </button>
        </div>

        <script>
            const encodedText = "{encoded_text}";

            const byteValues = Uint8Array.from(
                atob(encodedText),
                character => character.charCodeAt(0)
            );

            const decodedText = new TextDecoder(
                "utf-8"
            ).decode(byteValues);

            const speechLanguage = "{speech_language}";

            document
                .getElementById("listenButton")
                .addEventListener("click", function () {{
                    window.speechSynthesis.cancel();

                    const message =
                        new SpeechSynthesisUtterance(
                            decodedText
                        );

                    message.lang = speechLanguage;
                    message.rate = 0.9;
                    message.pitch = 1.0;
                    message.volume = 1.0;

                    const voices =
                        window.speechSynthesis.getVoices();

                    const languagePrefix =
                        speechLanguage
                            .slice(0, 2)
                            .toLowerCase();

                    const matchingVoice = voices.find(
                        voice =>
                            voice.lang
                                .toLowerCase()
                                .startsWith(
                                    languagePrefix
                                )
                    );

                    if (matchingVoice) {{
                        message.voice = matchingVoice;
                    }}

                    window.speechSynthesis.speak(
                        message
                    );
                }});

            document
                .getElementById("stopButton")
                .addEventListener("click", function () {{
                    window.speechSynthesis.cancel();
                }});
        </script>
    </body>
    </html>
    """

    st.components.v1.html(
        html_code,
        height=70,
        scrolling=False,
    )


def show_faces() -> None:
    """Display person registration and recognition tabs."""

    language = Session.language()

    st.title(
        f"🙂 {t('faces', language)}"
    )

    st.warning(
        (
            "Educational visual-similarity demo only; "
            "do not use it for security, identity "
            "verification, or medical decisions."
        )
        if language == "en"
        else (
            "هذه محاكاة تعليمية للتشابه البصري فقط، "
            "ولا تستخدم للأمان أو إثبات الهوية "
            "أو القرارات الطبية."
        )
    )

    register_tab, recognize_tab = st.tabs(
        [
            t("register_person", language),
            t("recognize_face", language),
        ]
    )

    # ---------------------------------------------------------
    # Register known person
    # ---------------------------------------------------------
    with register_tab:
        with st.form(
            key="register_known_person_form",
            clear_on_submit=True,
        ):
            name = st.text_input(
                t("name", language),
            )

            relationship = st.text_input(
                t("relationship", language),
            )

            image = st.file_uploader(
                t("known_face_image", language),
                type=["jpg", "jpeg", "png"],
            )

            register_clicked = st.form_submit_button(
                t("register", language),
                type="primary",
                use_container_width=True,
            )

            if register_clicked:
                if (
                    not name.strip()
                    or not relationship.strip()
                    or image is None
                ):
                    st.error(
                        (
                            "Name, relationship, and image "
                            "are required."
                        )
                        if language == "en"
                        else (
                            "الاسم وصلة القرابة "
                            "والصورة مطلوبة."
                        )
                    )

                else:
                    try:
                        register_known_person(
                            name,
                            relationship,
                            image.getvalue(),
                            image.name,
                        )

                        st.success(
                            (
                                "Person registered successfully."
                                if language == "en"
                                else (
                                    "تم تسجيل الشخص بنجاح."
                                )
                            )
                        )

                    except FaceRecognitionError as error:
                        st.error(
                            _error_message(
                                error,
                                language,
                            )
                        )

    # ---------------------------------------------------------
    # Recognize person
    # ---------------------------------------------------------
    with recognize_tab:
        test_image = st.file_uploader(
            t(
                "face_to_recognize",
                language,
            ),
            type=["jpg", "jpeg", "png"],
            key="test_face",
        )

        recognize_clicked = st.button(
            t(
                "recognize_face",
                language,
            ),
            type="primary",
            key="recognize_face_button",
        )

        if recognize_clicked:
            if test_image is None:
                st.warning(
                    (
                        "Upload an image first."
                        if language == "en"
                        else "ارفع صورة أولًا."
                    )
                )

            else:
                try:
                    image_bytes = test_image.getvalue()

                    match = recognize_person(
                        image_bytes,
                        test_image.name,
                    )

                    if match is None:
                        st.info(
                            (
                                "Register a known person first."
                                if language == "en"
                                else (
                                    "سجل شخصًا معروفًا أولًا."
                                )
                            )
                        )

                    elif match.matched:
                        name_text = localize_person_name(
                            match.name,
                            language,
                        )

                        relation_text = localize_relationship(
                            match.relationship,
                            language,
                        )

                        is_female = is_female_relationship(
                            match.relationship
                        )

                        if language == "ar":
                            if is_female:
                                message = (
                                    f"هذه الشخصية هي {name_text}. "
                                    f"وهي {relation_text}. "
                                    f"نسبة التشابه: "
                                    f"{match.similarity:.1%}"
                                )

                                speech_text = (
                                    f"هذه هي {name_text}. "
                                    f"وهي {relation_text}."
                                )

                            else:
                                message = (
                                    f"هذا الشخص هو {name_text}. "
                                    f"وهو {relation_text}. "
                                    f"نسبة التشابه: "
                                    f"{match.similarity:.1%}"
                                )

                                speech_text = (
                                    f"هذا هو {name_text}. "
                                    f"وهو {relation_text}."
                                )

                        else:
                            relationship_text = str(
                                match.relationship
                            ).strip()

                            if is_female:
                                message = (
                                    f"This is {name_text}. "
                                    f"She is your "
                                    f"{relationship_text}. "
                                    f"Similarity: "
                                    f"{match.similarity:.1%}"
                                )

                                speech_text = (
                                    f"This is {name_text}. "
                                    f"She is your "
                                    f"{relationship_text}."
                                )

                            else:
                                message = (
                                    f"This is {name_text}. "
                                    f"He is your "
                                    f"{relationship_text}. "
                                    f"Similarity: "
                                    f"{match.similarity:.1%}"
                                )

                                speech_text = (
                                    f"This is {name_text}. "
                                    f"He is your "
                                    f"{relationship_text}."
                                )

                        st.session_state[
                            "last_face_message"
                        ] = message

                        st.session_state[
                            "last_face_speech"
                        ] = speech_text

                        st.session_state[
                            "last_face_language"
                        ] = language

                    else:
                        st.session_state.pop(
                            "last_face_message",
                            None,
                        )

                        st.session_state.pop(
                            "last_face_speech",
                            None,
                        )

                        st.session_state.pop(
                            "last_face_language",
                            None,
                        )

                        st.warning(
                            (
                                "No confident match was found. "
                                f"Best similarity: "
                                f"{match.similarity:.1%}"
                            )
                            if language == "en"
                            else (
                                "لم يتم العثور على "
                                "تطابق موثوق. "
                                f"أفضل نسبة تشابه: "
                                f"{match.similarity:.1%}"
                            )
                        )

                except FaceRecognitionError as error:
                    st.error(
                        _error_message(
                            error,
                            language,
                        )
                    )

        # Keep the recognition result visible after reruns.
        if (
            st.session_state.get(
                "last_face_language"
            )
            == language
        ):
            message = st.session_state.get(
                "last_face_message"
            )

            speech_text = st.session_state.get(
                "last_face_speech"
            )

            if message:
                st.success(
                    str(message)
                )

            if speech_text:
                _render_speech_buttons(
                    str(speech_text),
                    language,
                )

    # ---------------------------------------------------------
    # Known people list
    # ---------------------------------------------------------
    st.subheader(
        t(
            "known_people",
            language,
        )
    )

    people = list_known_people()

    if not people:
        st.info(
            (
                "No known people registered yet."
                if language == "en"
                else (
                    "لم يتم تسجيل أشخاص "
                    "معروفين بعد."
                )
            )
        )

    for person in people:
        person_id = int(
            person["id"]
        )

        image_column, details_column, actions_column = (
            st.columns(
                [1, 3, 2],
                vertical_alignment="center",
            )
        )

        image_path = Path(
            str(
                person["image_path"]
            )
        )

        if image_path.is_file():
            image_column.image(
                str(image_path),
                width=120,
            )

        display_name = localize_person_name(
            person["name"],
            language,
        )

        display_relationship = localize_relationship(
            person["relationship"],
            language,
        )

        details_column.write(
            f"**{display_name}**"
        )

        details_column.caption(
            display_relationship
        )

        edit_column, delete_column = (
            actions_column.columns(2)
        )

        with edit_column:
            if st.button(
                (
                    "✏️ Edit"
                    if language == "en"
                    else "✏️ تعديل"
                ),
                key=f"edit_person_{person_id}",
                use_container_width=True,
            ):
                st.session_state[
                    "editing_person_id"
                ] = person_id

                st.session_state[
                    f"edit_person_name_{person_id}"
                ] = str(
                    person["name"]
                )

                st.session_state[
                    f"edit_person_relationship_{person_id}"
                ] = str(
                    person["relationship"]
                )

        with delete_column:
            if st.button(
                t(
                    "delete",
                    language,
                ),
                key=f"delete_person_{person_id}",
                use_container_width=True,
            ):
                delete_known_person(
                    person_id
                )

                if (
                    st.session_state.get(
                        "editing_person_id"
                    )
                    == person_id
                ):
                    st.session_state.pop(
                        "editing_person_id",
                        None,
                    )

                st.session_state.pop(
                    "last_face_message",
                    None,
                )

                st.session_state.pop(
                    "last_face_speech",
                    None,
                )

                st.session_state.pop(
                    "last_face_language",
                    None,
                )

                st.rerun()

        # -----------------------------------------------------
        # Edit form
        # -----------------------------------------------------
        if (
            st.session_state.get(
                "editing_person_id"
            )
            == person_id
        ):
            with st.container(
                border=True,
            ):
                display_edit_name = (
                    localize_person_name(
                        person["name"],
                        language,
                    )
                )

                st.subheader(
                    (
                        f"Edit {display_edit_name}"
                        if language == "en"
                        else (
                            f"تعديل بيانات "
                            f"{display_edit_name}"
                        )
                    )
                )

                edited_name = st.text_input(
                    (
                        "Name"
                        if language == "en"
                        else "الاسم"
                    ),
                    key=(
                        f"edit_person_name_"
                        f"{person_id}"
                    ),
                )

                edited_relationship = st.text_input(
                    (
                        "Relationship"
                        if language == "en"
                        else "صلة القرابة"
                    ),
                    key=(
                        f"edit_person_relationship_"
                        f"{person_id}"
                    ),
                )

                save_column, cancel_column = (
                    st.columns(2)
                )

                with save_column:
                    if st.button(
                        (
                            "💾 Save changes"
                            if language == "en"
                            else (
                                "💾 حفظ التعديلات"
                            )
                        ),
                        key=(
                            f"save_person_"
                            f"{person_id}"
                        ),
                        type="primary",
                        use_container_width=True,
                    ):
                        if (
                            not edited_name.strip()
                            or not edited_relationship.strip()
                        ):
                            st.error(
                                (
                                    "Name and relationship "
                                    "are required."
                                )
                                if language == "en"
                                else (
                                    "الاسم وصلة القرابة "
                                    "مطلوبان."
                                )
                            )

                        else:
                            updated = update_known_person(
                                person_id=person_id,
                                name=edited_name,
                                relationship=(
                                    edited_relationship
                                ),
                            )

                            if updated:
                                st.session_state.pop(
                                    "editing_person_id",
                                    None,
                                )

                                st.toast(
                                    (
                                        "Person updated "
                                        "successfully."
                                    )
                                    if language == "en"
                                    else (
                                        "تم تعديل بيانات "
                                        "الشخص بنجاح."
                                    )
                                )

                                st.rerun()

                            else:
                                st.error(
                                    (
                                        "The person could "
                                        "not be updated."
                                    )
                                    if language == "en"
                                    else (
                                        "تعذر تعديل بيانات "
                                        "الشخص."
                                    )
                                )

                with cancel_column:
                    if st.button(
                        (
                            "Cancel"
                            if language == "en"
                            else "إلغاء"
                        ),
                        key=(
                            f"cancel_edit_person_"
                            f"{person_id}"
                        ),
                        use_container_width=True,
                    ):
                        st.session_state.pop(
                            "editing_person_id",
                            None,
                        )

                        st.rerun()

        st.divider()