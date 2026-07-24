"""Fast bilingual MemoryMate AI chat page."""

from __future__ import annotations

import time

import streamlit as st

from localization import t
from services.chat_service import (
    ask_question,
    clear_chat_history,
    get_chat_history,
    is_direct_answer_question,
)
from utils.session import Session
from utils.ui import render_structured_response


SUGGESTIONS = {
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


# Separate keys for the visible input and the submitted question.
CHAT_INPUT_KEY = "memorymate_chat_question_v5"
PENDING_QUESTION_KEY = "memorymate_pending_question_v5"
EMPTY_QUESTION_KEY = "memorymate_empty_question_v5"


def _load_saved_history() -> None:
    """Load recent messages from SQLite once per session."""

    if st.session_state.get("messages"):
        return

    history = get_chat_history(limit=20)

    for row in history:
        st.session_state.messages.append(
            {
                "role": str(
                    row.get(
                        "role",
                        "assistant",
                    )
                ),
                "content": str(
                    row.get(
                        "content",
                        "",
                    )
                ),
            }
        )


def _choose_suggestion(question: str) -> None:
    """Put a suggested question inside the input box."""

    st.session_state[CHAT_INPUT_KEY] = question
    st.session_state[EMPTY_QUESTION_KEY] = False


def _queue_question() -> None:
    """Save the current question for processing and clear the input."""

    question = str(
        st.session_state.get(
            CHAT_INPUT_KEY,
            "",
        )
    ).strip()

    if not question:
        st.session_state[EMPTY_QUESTION_KEY] = True
        return

    # Keep the submitted question separately.
    st.session_state[PENDING_QUESTION_KEY] = question

    # Clear the visible field immediately.
    st.session_state[CHAT_INPUT_KEY] = ""

    st.session_state[EMPTY_QUESTION_KEY] = False


def _clear_chat() -> None:
    """Clear Streamlit and SQLite chat history."""

    Session.clear_chat()
    clear_chat_history()

    st.session_state[CHAT_INPUT_KEY] = ""
    st.session_state.pop(
        PENDING_QUESTION_KEY,
        None,
    )

    st.session_state[EMPTY_QUESTION_KEY] = False


def _display_saved_messages() -> None:
    """Display previous messages below the fixed question area."""

    for message in st.session_state.get(
        "messages",
        [],
    ):
        role = str(
            message.get(
                "role",
                "assistant",
            )
        )

        content = str(
            message.get(
                "content",
                "",
            )
        )

        with st.chat_message(role):
            st.markdown(content)


def _process_question(
    question: str,
    language: str,
) -> None:
    """Process one question using the MemoryMate workflow."""

    cleaned_question = question.strip()

    if not cleaned_question:
        return

    st.session_state.messages.append(
        {
            "role": "user",
            "content": cleaned_question,
        }
    )

    with st.chat_message("user"):
        st.markdown(cleaned_question)

    started_at = time.perf_counter()

    with st.chat_message("assistant"):
        with st.spinner(
            t(
                "thinking",
                language,
            )
        ):
            try:
                response = ask_question(
                    cleaned_question,
                    language,
                )

                # Direct questions and yes/no questions display
                # one concise answer.
                if is_direct_answer_question(
                    cleaned_question
                ):
                    st.success(response.summary)

                # Other questions display the structured response.
                else:
                    render_structured_response(
                        response,
                        language,
                    )

                answer = response.summary

                elapsed_time = (
                    time.perf_counter()
                    - started_at
                )

                if language == "ar":
                    st.caption(
                        f"زمن الرد: "
                        f"{elapsed_time:.1f} ثانية"
                    )
                else:
                    st.caption(
                        f"Response time: "
                        f"{elapsed_time:.1f} seconds"
                    )

            except Exception as error:
                if language == "ar":
                    answer = (
                        "تعذر تشغيل مسار الذكاء الاصطناعي.\n\n"
                        f"التفاصيل: {error}"
                    )
                else:
                    answer = (
                        "The AI workflow could not answer.\n\n"
                        f"Details: {error}"
                    )

                st.error(answer)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )


def show_chat() -> None:
    """Display the MemoryMate AI chat page."""

    language = Session.language()

    _load_saved_history()

    if CHAT_INPUT_KEY not in st.session_state:
        st.session_state[CHAT_INPUT_KEY] = ""

    if EMPTY_QUESTION_KEY not in st.session_state:
        st.session_state[EMPTY_QUESTION_KEY] = False

    st.title(
        f"💬 {t('chat', language)}"
    )

    if language == "ar":
        st.caption(
            "يجيب المساعد باستخدام بيانات المريض في SQLite، "
            "والروتين اليومي، والمواعيد، ومستندات PDF."
        )
    else:
        st.caption(
            "The assistant answers using SQLite patient data, "
            "daily routine, appointments, and uploaded PDF documents."
        )

    # -------------------------------------------------------------
    # Suggested questions
    # -------------------------------------------------------------
    with st.expander(
        (
            "Suggested questions"
            if language == "en"
            else "أسئلة مقترحة"
        ),
        expanded=True,
    ):
        for index, suggestion in enumerate(
            SUGGESTIONS[language]
        ):
            st.button(
                suggestion,
                key=(
                    f"suggested_question_"
                    f"{language}_{index}_v5"
                ),
                use_container_width=True,
                on_click=_choose_suggestion,
                args=(suggestion,),
            )

    # -------------------------------------------------------------
    # Question area — always displayed above the messages
    # -------------------------------------------------------------
    question_container = st.container(
        border=True,
    )

    with question_container:
        input_column, send_column = st.columns(
            [7, 1],
            vertical_alignment="bottom",
        )

        with input_column:
            st.text_input(
                label=t(
                    "ask_placeholder",
                    language,
                ),
                key=CHAT_INPUT_KEY,
                placeholder=t(
                    "ask_placeholder",
                    language,
                ),
                label_visibility="collapsed",
            )

        with send_column:
            st.button(
                (
                    "Send"
                    if language == "en"
                    else "إرسال"
                ),
                key="send_chat_question_v5",
                use_container_width=True,
                type="primary",
                on_click=_queue_question,
            )

    if st.session_state.get(
        EMPTY_QUESTION_KEY,
        False,
    ):
        st.warning(
            "Please choose or type a question first."
            if language == "en"
            else "اختاري سؤالًا أو اكتبيه أولًا."
        )

    # -------------------------------------------------------------
    # Previous chat messages
    # -------------------------------------------------------------
    _display_saved_messages()

    # Process the submitted question after the input was cleared.
    pending_question = st.session_state.pop(
        PENDING_QUESTION_KEY,
        None,
    )

    if pending_question:
        _process_question(
            str(pending_question),
            language,
        )

    st.button(
        (
            "🗑️ Clear chat"
            if language == "en"
            else "🗑️ مسح المحادثة"
        ),
        key="clear_chat_button_v5",
        on_click=_clear_chat,
    )