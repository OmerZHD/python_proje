import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        database = current_app.config.get("DATABASE", "dnd_buyuler.db")
        g.db = sqlite3.connect(database)
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(_error: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = get_db()
    schema_path = Path(__file__).with_name("schema.sql")
    db.executescript(schema_path.read_text(encoding="utf-8"))
    db.commit()


def init_app(app) -> None:
    app.config.setdefault("DATABASE", "dnd_buyuler.db")
    app.teardown_appcontext(close_db)
