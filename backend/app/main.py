"""Точка входа FastAPI.

В проде приложение живёт за nginx: фронт — статика, /api/ → этот сервис.
Поэтому все роуты монтируются под префиксом /api.
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import admin, documents

# Создаём таблицы при старте (для SQLite этого достаточно).
Base.metadata.create_all(bind=engine)

app = FastAPI(title="МЧС — генератор рапортов и заявлений")

# CORS нужен только для локальной разработки (Vite на 5173).
# В проде фронт и API на одном origin (через nginx), CORS не задействуется.
_dev_origins = os.getenv(
    "DEV_CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
).split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in _dev_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Все роуты под /api (nginx проксирует /api/ без среза префикса).
app.include_router(admin.router, prefix="/api")
app.include_router(documents.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok"}
