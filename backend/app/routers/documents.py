"""Публичные эндпоинты: расчёт дней и генерация документов."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Holiday
from ..schemas import (
    DocumentGenerateRequest,
    VacationCalcRequest,
    VacationCalcResponse,
)
from ..vacation_logic import calculate_vacation

router = APIRouter(tags=["documents"])


@router.post("/calculate", response_model=VacationCalcResponse)
def calculate(payload: VacationCalcRequest, db: Session = Depends(get_db)):
    """Рассчитать период отпуска с приклеенными выходными/праздниками."""
    holidays = {h.date for h in db.query(Holiday).all()}
    try:
        return calculate_vacation(
            start_date=payload.start_date,
            days=payload.days,
            holidays=holidays,
            already_used_glue_days=payload.already_used_glue_days,
        )
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.post("/generate")
def generate_document(payload: DocumentGenerateRequest):
    """Сгенерировать .docx по шаблону.

    TODO: подключить реальные шаблоны (docxtpl) после получения .docx-файлов.
    Пока возвращает 501, чтобы фронт мог отработать состояние «не готово».
    """
    raise HTTPException(
        status_code=501,
        detail="Генерация документов ещё не подключена (ожидаются шаблоны .docx)",
    )
