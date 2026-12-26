import sqlite3
import shutil
from datetime import datetime
from config import DB_PATH, BACKUP_DIR

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def backup_database() -> str:
    if not DB_PATH.exists():
        return ""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"backup_{timestamp}.db"
    shutil.copy2(DB_PATH, backup_file)
    return str(backup_file)