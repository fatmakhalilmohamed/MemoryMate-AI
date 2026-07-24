"""Browser notification-sound helpers for MemoryMate AI Lite."""

from __future__ import annotations

import base64
from datetime import datetime
from pathlib import Path
from typing import Iterable

import streamlit as st

from services.notification_service import list_notifications


SOUND_ENABLED_KEY = "notification_sound_enabled"
SOUNDED_NOTIFICATION_IDS_KEY = "notification_sound_played_ids"
SOUND_FILE = Path(__file__).resolve().parents[1] / "assets" / "notification.wav"


def _parse_scheduled_for(value: object) -> datetime | None:
    """Parse the datetime formats currently stored in SQLite."""

    text = str(value or "").strip()
    if not text:
        return None

    formats = (
        "%Y-%m-%d %I:%M %p",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
    )

    for date_format in formats:
        try:
            return datetime.strptime(text, date_format)
        except ValueError:
            continue

    return None


def is_notification_sound_enabled() -> bool:
    """Return whether the user enabled browser notification sounds."""

    return bool(st.session_state.get(SOUND_ENABLED_KEY, False))


def get_due_unread_notification_ids(
    *,
    now: datetime | None = None,
) -> list[int]:
    """Return unread notifications whose scheduled time has arrived."""

    current_time = now or datetime.now()
    notification_ids: list[int] = []

    for notification in list_notifications(
        unread_only=True,
        language="en",
    ):
        scheduled_for = _parse_scheduled_for(
            notification.get("scheduled_for")
        )

        if scheduled_for is None or scheduled_for > current_time:
            continue

        try:
            notification_ids.append(int(notification["id"]))
        except (KeyError, TypeError, ValueError):
            continue

    return notification_ids


def _store_sounded_ids(values: Iterable[int]) -> None:
    """Store notification IDs that already produced a sound."""

    st.session_state[SOUNDED_NOTIFICATION_IDS_KEY] = sorted(
        {int(value) for value in values}
    )


def enable_notification_sound() -> None:
    """Enable sound and treat currently due alerts as already announced."""

    st.session_state[SOUND_ENABLED_KEY] = True
    _store_sounded_ids(get_due_unread_notification_ids())


def disable_notification_sound() -> None:
    """Disable automatic sounds for the current browser session."""

    st.session_state[SOUND_ENABLED_KEY] = False


def play_notification_sound(*, force: bool = False) -> bool:
    """Play the bundled WAV sound in the browser."""

    if not force and not is_notification_sound_enabled():
        return False

    if not SOUND_FILE.exists():
        return False

    encoded_audio = base64.b64encode(
        SOUND_FILE.read_bytes()
    ).decode("ascii")

    st.markdown(
        f"""
        <audio autoplay preload="auto" style="display:none">
            <source
                src="data:audio/wav;base64,{encoded_audio}"
                type="audio/wav"
            >
        </audio>
        """,
        unsafe_allow_html=True,
    )

    return True


def check_and_play_due_notification_sound() -> bool:
    """Play once when one or more newly due notifications are detected."""

    if not is_notification_sound_enabled():
        return False

    due_ids = set(get_due_unread_notification_ids())
    sounded_ids = {
        int(value)
        for value in st.session_state.get(
            SOUNDED_NOTIFICATION_IDS_KEY,
            [],
        )
    }

    new_due_ids = due_ids - sounded_ids

    # Remove IDs that are no longer unread so the session state stays small.
    remaining_sounded_ids = sounded_ids & due_ids

    if not new_due_ids:
        _store_sounded_ids(remaining_sounded_ids)
        return False

    played = play_notification_sound(force=True)

    if played:
        remaining_sounded_ids.update(new_due_ids)

    _store_sounded_ids(remaining_sounded_ids)
    return played
