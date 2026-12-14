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


class ApproverBase(BaseModel):
    position: str = ""
    full_name: str = ""
    is_active: bool = True


class ApproverCreate(ApproverBase):
    pass


class ApproverUpdate(ApproverBase):
    pass


class ApproverOut(ApproverBase):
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
    # Согласующий (свободный ввод или выбор из справочника)
    approver: str = ""
    approver_position: str = ""  # должность, звание согласующего
    approver_name: str = ""  # ФИО согласующего

    # Данные сотрудника/работника
    position: str = ""
    rank: str = ""
    full_name: str = ""

    # Отпуск
    vacation_type: str = ""  # main / seniority / irregular (справочно, в бланк идёт subject)
    start_date: date | None = None
    days: int | None = Field(default=None, ge=1, le=365)
    end_date: date | None = None  # для основного отпуска пересчитывается на сервере
    place: str = ""  # место проведения отпуска / страна при выезде за границу

    # Доп. сведения для основного рапорта сотрудника (все опциональные)
    seniority_days: int = Field(default=0, ge=0, le=100)  # доп. отпуск за стаж службы
    service_start_date: date | None = None  # дата начала службы (стаж)
    companions: str = ""  # совместно следуют (старое поле, fallback)
    companion_type: str = ""  # wife / husband / son / daughter
    companion_name: str = ""  # ФИО родственника
    companion_birth_year: int | None = Field(default=None, ge=1900, le=2100)

    # «Дни на дорогу» — только галочка, количество вписывается в бланк вручную
    road_days: bool = False
    road_days_count: int | None = Field(default=None, ge=2, le=15)

    # Транспорт: коды avia / rail / auto (можно несколько)
    transports: list[str] = Field(default_factory=list)
    transport: str = ""  # свободный текст (старое поле, используется как fallback)

    # Что берём: True — «часть основного отпуска», False — «основной отпуск»
    is_part: bool = True
    # Какие отпуска включает рапорт: основной и/или дополнительный за выслугу
    has_main: bool = True
    has_seniority: bool = False

    # Приклеенные выходные/праздничные дни (только основной отпуск сотрудников)
    glue_days: int = Field(default=0, ge=0, le=10)
    already_used_glue_days: int = Field(default=0, ge=0, le=10)

    # Перенос отпуска в графике
    planned_start_date: date | None = None  # дата по графику
    planned_end_date: date | None = None
    reason: str = ""  # причина переноса

    # Мат. помощь
    material_help: bool = False

    # Произвольные доп. поля: ключи попадают в контекст шаблона как есть
    extra: dict[str, str] = Field(default_factory=dict)


class DocumentBundleRequest(BaseModel):
    """Несколько документов одним архивом («скачать всё»)."""

    documents: list[DocumentGenerateRequest] = Field(min_length=1)


class DocumentPreviewResponse(BaseModel):
    """Предпросмотр: текст, вытащенный из сгенерированного .docx."""

    available: bool
    message: str = ""
    filename: str = ""
    paragraphs: list[str] = []


class ExtraDocumentInfo(BaseModel):
    """Галочка, открывающая отдельный бланк."""

    key: str
    label: str
    document_type: DocumentType


class DocumentInfo(BaseModel):
    """Описание документа для фронтенда + статус загрузки шаблона."""

    document_type: DocumentType
    user_type: UserType
    title: str
    subject: str = ""
    template_name: str
    template_available: bool
    glue: bool = False
    road_days: bool = False
    requires_days: bool = True
    extras: list[ExtraDocumentInfo] = []
