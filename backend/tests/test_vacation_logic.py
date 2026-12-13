from datetime import date

import pytest

from app.vacation_logic import calculate_vacation


def test_period_without_weekends_has_no_glue():
    # 01.03.2027 — понедельник, 5 дней = пн–пт
    result = calculate_vacation(date(2027, 3, 1), 5, holidays=set())
    assert result.end_date == date(2027, 3, 5)
    assert result.weekend_days == 0
    assert result.glue_days == 0
    assert result.final_end_date == date(2027, 3, 5)


def test_weekends_are_glued():
    result = calculate_vacation(date(2027, 3, 1), 7, holidays=set())
    assert result.weekend_days == 2  # 06 и 07 марта
    assert result.glue_days == 2
    assert result.final_end_date == date(2027, 3, 9)


def test_holiday_on_weekend_counted_once():
    # 13.03.2027 — суббота; праздник на выходном считается один раз
    result = calculate_vacation(date(2027, 3, 1), 14, holidays={date(2027, 3, 13)})
    assert result.holiday_days == 1
    assert result.weekend_days == 3  # 06, 07, 14
    assert result.glue_days == 4


def test_glue_limit_is_respected():
    result = calculate_vacation(
        date(2027, 3, 1),
        days=15,
        holidays={date(2027, 3, 8)},
        already_used_glue_days=8,
    )
    assert result.glue_limit_left == 2
    assert result.glue_days == 2
    assert result.limit_exceeded is True
    assert result.final_end_date == date(2027, 3, 17)


def test_invalid_days_raise():
    with pytest.raises(ValueError):
        calculate_vacation(date(2027, 3, 1), 0, holidays=set())
