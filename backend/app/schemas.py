from datetime import date
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


# ---------- Справочники (админка) ----------


class HeaderBase(BaseModel):
    position: str = ""
    rank: str = ""
    full_name: str = ""
    is_active: bool = True


class HeaderCreate(HeaderBase):
    pass


class HeaderUpdate(HeaderBase):
    pass


class HeaderOut(HeaderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class HolidayBase(BaseModel):
    date: date
    name: str = ""


class HolidayCreate(HolidayBase):
    pass


class HolidayOut(HolidayBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Расчёт дней ----------


class VacationCalcRequest(BaseModel):
    """Запрос на расчёт приклеиваемых дней (основной отпуск, сотрудник)."""

    start_date: date
    days: int = Field(gt=0, le=365)
    already_used_glue_days: int = Field(default=0, ge=0, le=10)


class VacationCalcResponse(BaseModel):
    start_date: date
    end_date: date  # конец отпуска без приклеенных дней
    base_days: int
    weekend_days: int  # сб/вс внутри периода
    holiday_days: int  # праздники внутри периода
    glue_days: int  # сколько реально приклеиваем (с учётом лимита)
    glue_limit_left: int  # остаток лимита до расчёта
    final_end_date: date  # конец отпуска с приклеенными днями
    limit_exceeded: bool  # запрошено больше, чем позволяет лимит
    holidays_in_period: list[date] = []


# ---------- Генерация документов ----------


class UserType(str, Enum):
    EMPLOYEE = "employee"  # сотрудник (аттестованный) → рапорты
    WORKER = "worker"  # работник (гражданский) → заявления


class DocumentType(str, Enum):
    # сотрудник
    RAPORT_MAIN = "raport_main"  # основной + за выслугу
    RAPORT_IRREGULAR = "raport_irregular"  # ненормированный день
    RAPORT_ABROAD = "raport_abroad"  # выезд за границу
    RAPORT_RESCHEDULE = "raport_reschedule"  # перенос в графике
    # работник
    ZAYAVLENIE_PAID = "zayavlenie_paid"  # с сохранением з/п
    ZAYAVLENIE_UNPAID = "zayavlenie_unpaid"  # без сохранения з/п
    ZAYAVLENIE_MATHELP = "zayavlenie_mathelp"  # мат. помощь
    ZAYAVLENIE_RESCHEDULE = "zayavlenie_reschedule"  # перенос в графике


class DocumentGenerateRequest(BaseModel):
    """Данные для генерации одного документа."""

    document_type: DocumentType
    user_type: UserType

    # Шапка («Кому»)
    header_id: int | None = None
    # Согласующий (свободный ввод)
    approver: str = ""

    # Данные сотрудника/работника
    position: str = ""
    rank: str = ""
    full_name: str = ""

    # Отпуск
    vacation_type: str = ""  # main / seniority / irregular
    start_date: date | None = None
    days: int | None = None
    end_date: date | None = None  # для документов, где задаётся конец
    place: str = ""  # место проведения отпуска

    # Доп. дни на дорогу
    road_days: int = 0

    # Мат. помощь
    material_help: bool = False

    # Приклеенные дни (для основного отпуска)
    glue_days: int = 0

    # Произвольные доп. поля (для специфичных бланков)
    extra: dict[str, str] = {}
