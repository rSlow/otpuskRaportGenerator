"""Сборка контекста для подстановки в .docx-шаблоны (docxtpl / Jinja2).

Формат дат: «15» марта 2027 г. — как принято в бланках.
Полный список ключей — в docs/TEMPLATES.md.
"""

from __future__ import annotations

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


def build_context(
    payload: DocumentGenerateRequest,
    header: Any,
    calc: VacationCalcResponse | None = None,
) -> dict[str, Any]:
    """Собрать словарь для подстановки в шаблон.

    :param header: объект шапки («Кому») с полями position / rank / full_name
    :param calc: результат расчёта приклеивания дней (только основной отпуск)
    """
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
        "position": payload.position,
        "rank": payload.rank,
        "full_name": payload.full_name,
        "approver": payload.approver,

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
        "place": payload.place,
        "road_days": payload.road_days,
        "material_help": payload.material_help,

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
    }

    # Доп. поля из формы доступны и как extra.xxx, и напрямую (если имя не занято)
    context["extra"] = dict(payload.extra)
    for key, value in payload.extra.items():
        context.setdefault(key, value)

    return context
