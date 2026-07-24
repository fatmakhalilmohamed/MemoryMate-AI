"""Create and seed the local SQLite database."""

from database import initialize_database
from utils.settings import get_settings

initialize_database()
print(f"Database ready: {get_settings().database_path}")
