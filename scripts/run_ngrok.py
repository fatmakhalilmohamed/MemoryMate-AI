"""Start an ngrok tunnel for the Streamlit port."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pyngrok import ngrok

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / "config.env")


def main() -> None:
    token = os.getenv("NGROK_AUTHTOKEN", "").strip()
    if token:
        ngrok.set_auth_token(token)
    port = int(os.getenv("APP_PORT", "8501"))
    tunnel = ngrok.connect(port, "http")
    print(f"MemoryMate public URL: {tunnel.public_url}")
    print("Keep this terminal open. Press Ctrl+C to stop.")
    try:
        ngrok.get_ngrok_process().proc.wait()
    except KeyboardInterrupt:
        ngrok.kill()


if __name__ == "__main__":
    main()
