"""Админка: справочники шапок и праздничных дней.

Доступ закрывается на уровне nginx (basic auth) для /api/admin/.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Approver, Header, Holiday
from ..schemas import (
    ApproverCreate,
    ApproverOut,
    ApproverUpdate,
    HeaderCreate,
    HeaderOut,
    HeaderUpdate,
    HolidayCreate,
    HolidayOut,
)

router = APIRouter(prefix="/admin", tags=["admin"])


# ---------- Шапки («Кому») ----------


@router.get("/headers", response_model=list[HeaderOut])
def list_headers(db: Session = Depends(get_db)):
    return db.query(Header).order_by(Header.id).all()


@router.post("/headers", response_model=HeaderOut, status_code=201)
def create_header(payload: HeaderCreate, db: Session = Depends(get_db)):
    obj = Header(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/headers/{header_id}", response_model=HeaderOut)
def update_header(header_id: int, payload: HeaderUpdate, db: Session = Depends(get_db)):
    obj = db.get(Header, header_id)
    if not obj:
        raise HTTPException(404, "Шапка не найдена")
    for k, v in payload.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/headers/{header_id}", status_code=204)
def delete_header(header_id: int, db: Session = Depends(get_db)):
    obj = db.get(Header, header_id)
    if not obj:
        raise HTTPException(404, "Шапка не найдена")
    db.delete(obj)
    db.commit()


# ---------- Праздничные дни ----------


@router.get("/holidays", response_model=list[HolidayOut])
def list_holidays(db: Session = Depends(get_db)):
    return db.query(Holiday).order_by(Holiday.date).all()


@router.post("/holidays", response_model=HolidayOut, status_code=201)
def create_holiday(payload: HolidayCreate, db: Session = Depends(get_db)):
    exists = db.query(Holiday).filter(Holiday.date == payload.date).first()
    if exists:
        raise HTTPException(400, "Праздник с такой датой уже существует")
    obj = Holiday(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/holidays/{holiday_id}", status_code=204)
def delete_holiday(holiday_id: int, db: Session = Depends(get_db)):
    obj = db.get(Holiday, holiday_id)
    if not obj:
        raise HTTPException(404, "Праздник не найден")
    db.delete(obj)
    db.commit()


# ---------- Согласующие ----------


@router.get("/approvers", response_model=list[ApproverOut])
def list_approvers(db: Session = Depends(get_db)):
    return db.query(Approver).order_by(Approver.id).all()


@router.post("/approvers", response_model=ApproverOut, status_code=201)
def create_approver(payload: ApproverCreate, db: Session = Depends(get_db)):
    if not payload.position.strip() and not payload.full_name.strip():
        raise HTTPException(400, "Заполните должность или ФИО согласующего")
    obj = Approver(**payload.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/approvers/{approver_id}", response_model=ApproverOut)
def update_approver(
    approver_id: int, payload: ApproverUpdate, db: Session = Depends(get_db)
):
    obj = db.get(Approver, approver_id)
    if not obj:
        raise HTTPException(404, "Согласующий не найден")
    for key, value in payload.model_dump().items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/approvers/{approver_id}", status_code=204)
def delete_approver(approver_id: int, db: Session = Depends(get_db)):
    obj = db.get(Approver, approver_id)
    if not obj:
        raise HTTPException(404, "Согласующий не найден")
    db.delete(obj)
    db.commit()
