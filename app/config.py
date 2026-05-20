import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def resolve_database_uri() -> str:
    """Always use an absolute DB path so Flask's debug reloader can reopen SQLite."""
    raw = os.environ.get("DATABASE_PATH", "").strip()
    if raw:
        db_path = Path(raw)
        if not db_path.is_absolute():
            db_path = BASE_DIR / db_path
    else:
        db_path = BASE_DIR / "data" / "portal.db"
    db_path = db_path.resolve()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return "sqlite:///" + str(db_path)


class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = resolve_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PDF_OUTPUT_DIR = (BASE_DIR / "data" / "reports").resolve()
    APP_PASSWORD = os.environ.get("APP_PASSWORD", "")
