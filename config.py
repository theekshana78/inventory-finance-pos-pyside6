from pathlib import Path
import os

APP_NAME = "KumaraPOSEnterprise"
BASE_DATA_DIR = Path(os.getenv("LOCALAPPDATA", Path.home())) / APP_NAME
BASE_DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = BASE_DATA_DIR / "kumara_pos.db"
BACKUP_DIR = BASE_DATA_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)