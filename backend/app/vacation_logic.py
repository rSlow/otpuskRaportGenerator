"""Логика расчёта отпуска и «приклеивания» выходных/праздничных дней.

Правило (для сотрудников, основной отпуск):
- Берётся период отпуска [start, start + days - 1].
- Внутри периода считаются выходные (сб, вс) и праздничные дни.
- Их количество «приклеивается» справа к периоду (отпуск продлевается).
- Суммарно за календарный год можно приклеить не более 10 дней.

Праздничные дни задаются в админке (таблица holidays), здесь — только логика.
"""

from datetime import date, timedelta

from .schemas import VacationCalcResponse

GLUE_LIMIT_PER_YEAR = 10


def _daterange(start: date, end: date):
    """Итератор по датам включительно."""
    cur = start
    while cur <= end:
        yield cur
        cur += timedelta(days=1)


def calculate_vacation(
    start_date: date,
    days: int,
    holidays: set[date],
    already_used_glue_days: int = 0,
) -> VacationCalcResponse:
    """Рассчитать период отпуска с приклеенными выходными/праздниками.

    :param start_date: дата начала отпуска
    :param days: количество дней отпуска (без приклеенных)
    :param holidays: множество праздничных дат (из БД/админки)
    :param already_used_glue_days: сколько дней уже приклеено в этом году
    """
    if days <= 0:
        raise ValueError("Количество дней должно быть положительным")

    end_date = start_date + timedelta(days=days - 1)

    weekend_days = 0
    holiday_days = 0
    holidays_in_period: list[date] = []

    for d in _daterange(start_date, end_date):
        is_weekend = d.weekday() >= 5  # 5 = сб, 6 = вс
        is_holiday = d in holidays

        # Праздник, выпавший на выходной, считаем один раз (как праздник).
        if is_holiday:
            holiday_days += 1
            holidays_in_period.append(d)
        elif is_weekend:
            weekend_days += 1

    requested_glue = weekend_days + holiday_days
    glue_limit_left = max(0, GLUE_LIMIT_PER_YEAR - already_used_glue_days)
    glue_days = min(requested_glue, glue_limit_left)
    limit_exceeded = requested_glue > glue_limit_left

    final_end_date = end_date + timedelta(days=glue_days)

    return VacationCalcResponse(
        start_date=start_date,
        end_date=end_date,
        base_days=days,
        weekend_days=weekend_days,
        holiday_days=holiday_days,
        glue_days=glue_days,
        glue_limit_left=glue_limit_left,
        final_end_date=final_end_date,
        limit_exceeded=limit_exceeded,
        holidays_in_period=holidays_in_period,
    )
