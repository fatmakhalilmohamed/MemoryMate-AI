"""MemoryMate AI Lite Streamlit entrypoint."""

from __future__ import annotations

import streamlit as st


st.set_page_config(
    page_title="MemoryMate AI Lite",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


from database import initialize_database
from localization import t
from pages.about import show_about
from pages.analytics import show_analytics
from pages.appointments import show_appointments
from pages.chat import show_chat
from pages.faces import show_faces
from pages.home import show_home
from pages.medicines import show_medicines
from pages.notifications import show_notifications
from pages.routine import show_routine
from pages.summary import show_summary
from pages.upload import show_upload
from pages.voice import show_voice
from services.daily_reset_service import ensure_daily_reset
from services.notification_service import (
    sync_today_notifications,
    unread_count,
)
from utils.notification_sound import (
    check_and_play_due_notification_sound,
)
from utils.session import Session
from utils.settings import get_settings


initialize_database()
Session.initialize()
settings = get_settings()


def _set_language(
    code: str,
) -> None:
    """Change the application language."""

    if code in {
        "en",
        "ar",
    }:
        Session.set(
            "language",
            code,
        )


language = Session.language()


# ---------------------------------------------------------
# Sidebar language controls
# ---------------------------------------------------------
with st.sidebar:
    st.title(
        "🧠 MemoryMate AI"
    )

    st.caption(
        t(
            "tagline",
            language,
        )
    )

    st.markdown(
        f"**{t('language', language)} / Language**"
    )

    english_column, arabic_column = st.columns(
        2
    )

    with english_column:
        st.button(
            "English",
            key="language_english",
            use_container_width=True,
            type=(
                "primary"
                if language == "en"
                else "secondary"
            ),
            on_click=_set_language,
            args=(
                "en",
            ),
        )

    with arabic_column:
        st.button(
            "العربية",
            key="language_arabic",
            use_container_width=True,
            type=(
                "primary"
                if language == "ar"
                else "secondary"
            ),
            on_click=_set_language,
            args=(
                "ar",
            ),
        )


language = Session.language()


# ---------------------------------------------------------
# Arabic right-to-left layout
# ---------------------------------------------------------
if language == "ar":
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] .main .block-container {
            direction: rtl;
            text-align: right;
        }

        section[data-testid="stSidebar"] {
            direction: rtl;
            text-align: right;
        }

        div[data-testid="stMetric"],
        div[data-testid="stChatMessage"],
        div[data-testid="stNotification"] {
            direction: rtl;
            text-align: right;
        }

        input,
        textarea {
            direction: rtl;
            text-align: right;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# Daily reset and notifications sync
# ---------------------------------------------------------
reset_happened = ensure_daily_reset()

sync_today_notifications(
    language
)


@st.fragment(
    run_every="30s",
)
def _notification_sound_watcher() -> None:
    """Refresh due alerts and play newly due sounds."""

    sync_today_notifications(
        Session.language()
    )

    check_and_play_due_notification_sound()


_notification_sound_watcher()


if reset_happened:
    st.toast(
        (
            "تمت إعادة حالة الأدوية والمهام لليوم الجديد."
            if language == "ar"
            else (
                "Medicine and routine status "
                "were reset for the new day."
            )
        )
    )


# ---------------------------------------------------------
# Navigation pages
# ---------------------------------------------------------
pages = {
    "home": st.Page(
        show_home,
        title=t(
            "home",
            language,
        ),
        icon="🏠",
        default=True,
    ),

    "medicines": st.Page(
        show_medicines,
        title=t(
            "medicines",
            language,
        ),
        icon="💊",
    ),

    "appointments": st.Page(
        show_appointments,
        title=(
            "Appointments"
            if language == "en"
            else "المواعيد"
        ),
        icon="📅",
    ),

    "routine": st.Page(
        show_routine,
        title=t(
            "routine",
            language,
        ),
        icon="📋",
    ),

    "chat": st.Page(
        show_chat,
        title=t(
            "chat",
            language,
        ),
        icon="💬",
    ),

    "upload": st.Page(
        show_upload,
        title=t(
            "upload",
            language,
        ),
        icon="📄",
    ),

    "summary": st.Page(
        show_summary,
        title=t(
            "summary",
            language,
        ),
        icon="📊",
    ),

    "notifications": st.Page(
        show_notifications,
        title=(
            f"{t('notifications', language)} "
            f"({unread_count()})"
        ),
        icon="🔔",
    ),

    "analytics": st.Page(
        show_analytics,
        title=t(
            "analytics",
            language,
        ),
        icon="📈",
    ),

    "voice": st.Page(
        show_voice,
        title=t(
            "voice",
            language,
        ),
        icon="🎙️",
    ),

    "faces": st.Page(
        show_faces,
        title=t(
            "faces",
            language,
        ),
        icon="🙂",
    ),

    "about": st.Page(
        show_about,
        title=t(
            "about",
            language,
        ),
        icon="ℹ️",
    ),
}


Session.set(
    "navigation_pages",
    pages,
)


navigation = st.navigation(
    {
        t(
            "daily_support",
            language,
        ): [
            pages["home"],
            pages["medicines"],
            pages["appointments"],
            pages["routine"],
            pages["chat"],
            pages["upload"],
            pages["summary"],
            pages["notifications"],
        ],

        t(
            "smart_features",
            language,
        ): [
            pages["analytics"],
            pages["voice"],
            pages["faces"],
        ],

        t(
            "project",
            language,
        ): [
            pages["about"],
        ],
    },
    expanded=True,
)


navigation.run()


# ---------------------------------------------------------
# Sidebar footer
# ---------------------------------------------------------
with st.sidebar:
    st.divider()

    st.caption(
        settings.app_title
    )

    st.caption(
        "Streamlit · LangChain · FAISS · "
        "Hugging Face · SQLite"
    )