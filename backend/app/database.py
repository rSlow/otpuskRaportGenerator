import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# В Docker путь к БД задаётся через переменную окружения (volume),
# локально — файл рядом с приложением.
DATABASE_PATH = os.getenv("DATABASE_PATH", "./app.db")

# Если каталога под БД нет (например, volume ещё не создан) — создаём,
# иначе SQLite упадёт с «unable to open database file».
_db_file = Path(DATABASE_PATH)
if _db_file.parent and not _db_file.parent.exists():
    _db_file.parent.mkdir(parents=True, exist_ok=True)

SQLALCHEMY_DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
