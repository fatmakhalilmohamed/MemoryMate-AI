"""Reset medicine and routine completion for a fresh classroom demo."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from database import initialize_database
from services.daily_reset_service import force_reset_today

initialize_database()
force_reset_today()
print("Demo medicine and routine statuses were reset to Pending.")
