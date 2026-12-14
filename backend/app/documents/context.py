"""Сборка контекста для подстановки в .docx-шаблоны (docxtpl / Jinja2).

Формат дат: «15» марта 2027 г. — как принято в бланках.
Полный список ключей — в docs/TEMPLATES.md.
"""

from __future__ import annotations

import os
from datetime import date, timedelta
from typing import Any

from ..schemas import DocumentGenerateRequest, UserType, VacationCalcResponse
from .registry import get_spec

MONTHS_GENITIVE = (
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
)

GLUE_LIMIT_PER_YEAR = 10
# Подразделение, которое дописывается к должности заявителя
POSITION_SUFFIX = os.getenv("POSITION_SUFFIX", "ДВПСА")

TRANSPORT_SHORT = {
    "avia": "авиа",
    "rail": "ж/д",
    "auto": "авто",
}
TRANSPORT_SINGLE = {
    "avia": "авиатранспортом",
    "rail": "ж/д транспортом",
    "auto": "автотранспортом",
}
TRANSPORT_ORDER = ("avia", "rail", "auto")

COMPANION_LABELS = {
    "wife": "жена",
    "husband": "муж",
    "son": "сын",
    "daughter": "дочь",
}
CHILD_TYPES = {"son", "daughter"}


def format_companion(
    companion_type: str,
    companion_name: str,
    birth_year: int | None,
    fallback: str = "",
) -> str:
    """«сын - Иванов Дмитрий Иванович 2013 г.р.» / «жена - Иванова Альбина Ивановна»."""
    label = COMPANION_LABELS.get(companion_type)
    name = companion_name.strip()
    if not label or not name:
        return fallback.strip()
    suffix = ""
    if companion_type in CHILD_TYPES and birth_year:
        suffix = f" {birth_year} г.р."
    return f"{label} - {name}{suffix}"


def format_date_ru(value: date | None) -> str:
    """Отформатировать дату как «15» марта 2027 г."""
    if value is None:
        return ""
    return f"«{value.day:02d}» {MONTHS_GENITIVE[value.month - 1]} {value.year} г."


def format_period_ru(start: date | None, end: date | None) -> str:
    """Период в виде «с «15» марта 2027 г. по «20» марта 2027 г.»."""
    if start is None:
        return ""
    if end is None or end == start:
        return f"с {format_date_ru(start)}"
    return f"с {format_date_ru(start)} по {format_date_ru(end)}"


def format_short_name(full_name: str) -> str:
    """«Иванов Иван Иванович» → «И.И. Иванов» (как в подписи бланка)."""
    parts = full_name.split()
    if len(parts) >= 3 and parts[1] and parts[2]:
        return f"{parts[1][0]}.{parts[2][0]}. {parts[0]}"
    if len(parts) == 2 and parts[1]:
        return f"{parts[1][0]}. {parts[0]}"
    return full_name


def split_position(value: str) -> tuple[str, str]:
    """Разбить «Должность – продолжение» на две строки бланка."""
    text = value.strip()
    for separator in ("–", "—", " - "):
        index = text.find(separator)
        if index == -1:
            continue
        if separator == " - ":
            return text[:index].strip(), text[index + len(separator) :].strip()
        return text[: index + 1].strip(), text[index + 1 :].strip()
    return text, ""


def format_position(value: str) -> str:
    """Дописать подразделение к должности («… ДВПСА»), если его ещё нет."""
    text = value.strip()
    if not text or not POSITION_SUFFIX:
        return text
    if POSITION_SUFFIX.lower() in text.lower():
        return text
    return f"{text} {POSITION_SUFFIX}"


def format_transport(codes: list[str], fallback: str = "") -> str:
    """Собрать формулировку транспорта: «авиа, ж/д, автотранспортом»."""
    selected = [code for code in TRANSPORT_ORDER if code in set(codes)]
    if not selected:
        return fallback.strip()
    if len(selected) == 1:
        return TRANSPORT_SINGLE[selected[0]]

    prefixes = [TRANSPORT_SHORT[code] for code in selected]
    if prefixes[-1] == "авто":
        return ", ".join(prefixes) + "транспортом"
    return ", ".join(prefixes) + " транспортом"


def next_working_day(start: date, holidays: set[date]) -> date:
    """Первый рабочий день после даты: пропускаем сб/вс и праздники из админки."""
    current = start + timedelta(days=1)
    while current.weekday() >= 5 or current in holidays:
        current += timedelta(days=1)
    return current


def build_context(
    payload: DocumentGenerateRequest,
    header: Any,
    calc: VacationCalcResponse | None = None,
    holidays: set[date] | None = None,
) -> dict[str, Any]:
    """Собрать словарь для подстановки в шаблон.

    :param header: объект шапки («Кому») с полями position / rank / full_name
    :param calc: результат расчёта приклеивания дней (только основной отпуск)
    :param holidays: праздники из админки — для расчёта выхода на службу
    """
    holidays = holidays or set()
    spec = get_spec(payload.document_type)

    start = payload.start_date
    base_days = payload.days
    end = payload.end_date
    glue_days = payload.glue_days
    weekend_days = 0
    holiday_days = 0
    glue_limit_left = max(0, GLUE_LIMIT_PER_YEAR - payload.already_used_glue_days)

    if calc is not None:
        start = calc.start_date
        base_days = calc.base_days
        end = calc.end_date
        glue_days = calc.glue_days
        weekend_days = calc.weekend_days
        holiday_days = calc.holiday_days
        glue_limit_left = calc.glue_limit_left
    elif start is not None and base_days:
        end = start + timedelta(days=base_days - 1)

    end_with_glue = end
    if end is not None and glue_days:
        end_with_glue = end + timedelta(days=glue_days)

    days_with_glue = (base_days or 0) + glue_days
    # «Выход на службу» — первый рабочий день после отпуска
    return_to_service_date = (
        next_working_day(end_with_glue, holidays) if end_with_glue is not None else None
    )
    approver_position_line1, approver_position_line2 = split_position(
        payload.approver_position
    )
    is_employee = payload.user_type is UserType.EMPLOYEE

    context: dict[str, Any] = {
        # ---------- типы и служебное ----------
        "document_type": payload.document_type.value,
        "document_title": spec.title,
        "document_subject": spec.subject,
        "user_type": payload.user_type.value,
        "is_employee": is_employee,
        "is_worker": not is_employee,
        "today_ru": format_date_ru(date.today()),
        "today_iso": date.today().isoformat(),

        # ---------- «Кому» (шапка из админки) ----------
        "header_position": getattr(header, "position", ""),
        "header_rank": getattr(header, "rank", ""),
        "header_full_name": getattr(header, "full_name", ""),

        # ---------- заявитель ----------
        "position": format_position(payload.position),
        "rank": payload.rank,
        "full_name": payload.full_name,
        "approver": payload.approver,
        "approver_position": payload.approver_position,
        "approver_position_line1": approver_position_line1,
        "approver_position_line2": approver_position_line2,
        "approver_name": payload.approver_name,

        # ---------- отпуск ----------
        "start_date": start,
        "end_date": end,
        "end_date_with_glue": end_with_glue,
        "days": base_days,
        "days_with_glue": days_with_glue,
        "glue_days": glue_days,
        "weekend_days": weekend_days,
        "holiday_days": holiday_days,
        "already_used_glue_days": payload.already_used_glue_days,
        "glue_limit_left": glue_limit_left,
        "vacation_year": start.year if start else "",
        "vacation_year_tail": f"{start.year % 100:02d}" if start else "",
        "has_main": payload.has_main,
        "has_seniority": payload.has_seniority,
        "start_day": f"{start.day:02d}" if start else "",
        "start_month_ru": MONTHS_GENITIVE[start.month - 1] if start else "",
        "start_year_tail": f"{start.year % 100:02d}" if start else "",
        "service_start_day": (
            f"{payload.service_start_date.day:02d}"
            if payload.service_start_date
            else ""
        ),
        "service_start_month_ru": (
            MONTHS_GENITIVE[payload.service_start_date.month - 1]
            if payload.service_start_date
            else ""
        ),
        "service_start_year_tail": (
            f"{payload.service_start_date.year % 100:02d}"
            if payload.service_start_date
            else ""
        ),
        "place": payload.place,
        "road_days": payload.road_days,
        "road_days_count": payload.road_days_count or 0,
        "is_part": payload.is_part,
        "material_help": payload.material_help,

        # ---------- доп. сведения основного рапорта ----------
        "seniority_days": payload.seniority_days,
        "service_start_date": payload.service_start_date,
        "service_start_date_ru": format_date_ru(payload.service_start_date),
        "companions": format_companion(
            payload.companion_type,
            payload.companion_name,
            payload.companion_birth_year,
            payload.companions,
        ),
        "transport": format_transport(payload.transports, payload.transport),

        # ---------- перенос отпуска в графике ----------
        "planned_start_date": payload.planned_start_date,
        "planned_end_date": payload.planned_end_date,
        "reason": payload.reason,

        # ---------- отформатированные даты (для бланков) ----------
        "start_date_ru": format_date_ru(start),
        "end_date_ru": format_date_ru(end),
        "end_date_with_glue_ru": format_date_ru(end_with_glue),
        "vacation_period_ru": format_period_ru(start, end),
        "vacation_period_with_glue_ru": format_period_ru(start, end_with_glue),
        "planned_start_date_ru": format_date_ru(payload.planned_start_date),
        "planned_end_date_ru": format_date_ru(payload.planned_end_date),
        "planned_period_ru": format_period_ru(
            payload.planned_start_date, payload.planned_end_date
        ),

        # ---------- подпись и кадровая справка ----------
        "full_name_short": format_short_name(payload.full_name),
        "return_to_service_date": return_to_service_date,
        "return_to_service_date_ru": format_date_ru(return_to_service_date),
    }

    # Доп. поля из формы доступны и как extra.xxx, и напрямую (если имя не занято)
    context["extra"] = dict(payload.extra)
    for key, value in payload.extra.items():
        context.setdefault(key, value)

    return context
