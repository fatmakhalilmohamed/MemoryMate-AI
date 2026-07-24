"""Verify the bundled MemoryMate notification sound asset."""

from __future__ import annotations

import wave
from pathlib import Path

from utils.notification_sound import _parse_scheduled_for


def main() -> None:
    sound_path = (
        Path(__file__).resolve().parents[1]
        / "assets"
        / "notification.wav"
    )

    if not sound_path.exists():
        raise FileNotFoundError(sound_path)

    with wave.open(str(sound_path), "rb") as audio_file:
        assert audio_file.getnchannels() == 1
        assert audio_file.getsampwidth() == 2
        assert audio_file.getframerate() == 44100
        assert audio_file.getnframes() > 0

    assert _parse_scheduled_for("2026-07-23 06:00 PM") is not None
    assert _parse_scheduled_for("2026-07-23 18:00") is not None

    print("NOTIFICATION SOUND TEST PASSED")


if __name__ == "__main__":
    main()
