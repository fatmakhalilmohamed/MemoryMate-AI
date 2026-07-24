"""Text question with text and browser audio response."""

from __future__ import annotations

import base64
import time

import streamlit as st

from localization import t
from services.chat_service import ask_question
from utils.session import Session
from utils.ui import render_structured_response


SAMPLES = {
    "en": [
        "What medicine should I take next?",
        "What should I do now?",
        "When is my next appointment?",
    ],
    "ar": [
        "ما هو الدواء التالي؟",
        "ماذا أفعل الآن؟",
        "متى موعدي القادم؟",
    ],
}


VOICE_INPUT_KEY = "voice_question_input_v3"
VOICE_PENDING_KEY = "voice_pending_question_v3"
VOICE_EMPTY_KEY = "voice_empty_question_v3"


def _queue_question() -> None:
    """Save the current question and clear the visible input."""

    question = str(
        st.session_state.get(
            VOICE_INPUT_KEY,
            "",
        )
    ).strip()

    if not question:
        st.session_state[VOICE_EMPTY_KEY] = True
        return

    st.session_state[VOICE_PENDING_KEY] = question
    st.session_state[VOICE_INPUT_KEY] = ""
    st.session_state[VOICE_EMPTY_KEY] = False


def _set_sample_question(question: str) -> None:
    """Place a suggested question inside the input field."""

    st.session_state[VOICE_INPUT_KEY] = question
    st.session_state[VOICE_EMPTY_KEY] = False


def _render_speech_buttons(
    text: str,
    language: str,
) -> None:
    """Display working browser text-to-speech controls."""

    encoded_text = base64.b64encode(
        text.encode("utf-8")
    ).decode("ascii")

    speech_language = (
        "ar-EG"
        if language == "ar"
        else "en-US"
    )

    listen_label = (
        "🔊 استمع إلى الرد"
        if language == "ar"
        else "🔊 Listen to answer"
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

            const listenButton = document.getElementById(
                "listenButton"
            );

            const stopButton = document.getElementById(
                "stopButton"
            );

            listenButton.addEventListener(
                "click",
                function () {{
                    window.speechSynthesis.cancel();

                    const message = (
                        new SpeechSynthesisUtterance(
                            decodedText
                        )
                    );

                    message.lang = speechLanguage;
                    message.rate = 0.95;
                    message.pitch = 1.0;
                    message.volume = 1.0;

                    const voices = (
                        window.speechSynthesis.getVoices()
                    );

                    const languagePrefix = (
                        speechLanguage
                            .slice(0, 2)
                            .toLowerCase()
                    );

                    const matchingVoice = voices.find(
                        voice => (
                            voice.lang
                                .toLowerCase()
                                .startsWith(
                                    languagePrefix
                                )
                        )
                    );

                    if (matchingVoice) {{
                        message.voice = matchingVoice;
                    }}

                    window.speechSynthesis.speak(
                        message
                    );
                }}
            );

            stopButton.addEventListener(
                "click",
                function () {{
                    window.speechSynthesis.cancel();
                }}
            );
        </script>
    </body>
    </html>
    """

    st.components.v1.html(
        html_code,
        height=70,
        scrolling=False,
    )


def show_voice() -> None:
    """Display text input and optional audio playback."""

    language = Session.language()

    if VOICE_INPUT_KEY not in st.session_state:
        st.session_state[VOICE_INPUT_KEY] = ""

    if VOICE_EMPTY_KEY not in st.session_state:
        st.session_state[VOICE_EMPTY_KEY] = False

    st.title(
        f"🎙️ {t('voice', language)}"
    )

    if language == "ar":
        st.info(
            "اكتب السؤال، وسيظهر الرد كنص. "
            "بعدها اضغط على زر الاستماع لسماع الرد."
        )
    else:
        st.info(
            "Type a question to receive a text answer, "
            "then press Listen to hear the answer aloud."
        )

    # ---------------------------------------------------------
    # Suggested questions
    # ---------------------------------------------------------
    st.subheader(
        "أسئلة مقترحة"
        if language == "ar"
        else "Suggested questions"
    )

    for index, sample in enumerate(
        SAMPLES[language]
    ):
        st.button(
            sample,
            key=(
                f"voice_sample_"
                f"{language}_{index}_v3"
            ),
            use_container_width=True,
            on_click=_set_sample_question,
            args=(sample,),
        )

    # ---------------------------------------------------------
    # Question input
    # ---------------------------------------------------------
    input_column, send_column = st.columns(
        [7, 1],
        vertical_alignment="bottom",
    )

    with input_column:
        st.text_input(
            label=(
                "اكتب سؤالك"
                if language == "ar"
                else "Type your question"
            ),
            key=VOICE_INPUT_KEY,
            placeholder=(
                "اكتب سؤالك هنا..."
                if language == "ar"
                else "Type your question here..."
            ),
            label_visibility="collapsed",
        )

    with send_column:
        st.button(
            (
                "إرسال"
                if language == "ar"
                else "Send"
            ),
            key="voice_send_button_v3",
            type="primary",
            use_container_width=True,
            on_click=_queue_question,
        )

    if st.session_state.get(
        VOICE_EMPTY_KEY,
        False,
    ):
        st.warning(
            "اكتب سؤالًا أولًا."
            if language == "ar"
            else "Enter a question first."
        )

    # ---------------------------------------------------------
    # Process the question
    # ---------------------------------------------------------
    pending_question = st.session_state.pop(
        VOICE_PENDING_KEY,
        None,
    )

    if pending_question:
        with st.spinner(
            t(
                "thinking",
                language,
            )
        ):
            try:
                started_at = time.perf_counter()

                response = ask_question(
                    str(pending_question),
                    language,
                )

                elapsed_time = (
                    time.perf_counter()
                    - started_at
                )

                st.session_state[
                    "voice_last_response"
                ] = response

                st.session_state[
                    "voice_last_language"
                ] = language

                st.session_state[
                    "voice_last_question"
                ] = str(pending_question)

                st.session_state[
                    "voice_last_elapsed"
                ] = elapsed_time

            except Exception as error:
                st.error(
                    str(error)
                )

    # ---------------------------------------------------------
    # Display the latest response
    # ---------------------------------------------------------
    response = st.session_state.get(
        "voice_last_response"
    )

    response_language = st.session_state.get(
        "voice_last_language"
    )

    if (
        response is not None
        and response_language == language
    ):
        st.divider()

        st.subheader(
            "الإجابة"
            if language == "ar"
            else "Answer"
        )

        render_structured_response(
            response,
            language,
        )

        answer_text = str(
            response.summary
        ).strip()

        if answer_text:
            st.success(
                answer_text
            )

            _render_speech_buttons(
                answer_text,
                language,
            )

        elapsed_time = float(
            st.session_state.get(
                "voice_last_elapsed",
                0.0,
            )
        )

        st.caption(
            (
                f"زمن الرد: {elapsed_time:.1f} ثانية"
                if language == "ar"
                else (
                    f"Response time: "
                    f"{elapsed_time:.1f} seconds"
                )
            )
        )