from datetime import date
from types import SimpleNamespace

from app.documents.context import (
    build_context,
    format_companion,
    format_date_ru,
    format_period_ru,
    format_position,
    format_short_name,
    format_transport,
    split_position,
)
from app.schemas import DocumentGenerateRequest, DocumentType, UserType
from app.vacation_logic import calculate_vacation

HEADER = SimpleNamespace(position="Начальник", rank="полковник", full_name="Петров П.П.")


def _payload(**overrides):
    base = {
        "document_type": DocumentType.RAPORT_MAIN,
        "user_type": UserType.EMPLOYEE,
        "header_id": 1,
        "full_name": "Иванов Иван Иванович",
        "start_date": date(2027, 3, 1),
        "days": 15,
    }
    base.update(overrides)
    return DocumentGenerateRequest(**base)


def test_date_format_ru():
    assert format_date_ru(date(2027, 3, 5)) == "«05» марта 2027 г."
    assert format_date_ru(None) == ""


def test_period_format_ru():
    assert format_period_ru(date(2027, 3, 1), date(2027, 3, 20)) == (
        "с «01» марта 2027 г. по «20» марта 2027 г."
    )


def test_context_dates_and_header():
    context = build_context(_payload(), HEADER)
    assert context["end_date"] == date(2027, 3, 15)
    assert context["end_date_ru"] == "«15» марта 2027 г."
    assert context["header_full_name"] == "Петров П.П."
    assert context["vacation_period_ru"] == (
        "с «01» марта 2027 г. по «15» марта 2027 г."
    )


def test_context_extra_fields_are_flattened():
    context = build_context(_payload(extra={"unit_number": "12"}), HEADER)
    assert context["unit_number"] == "12"
    assert context["extra"]["unit_number"] == "12"


def test_short_name_for_signature():
    assert format_short_name("Иванов Иван Иванович") == "И.И. Иванов"
    assert format_short_name("Иванов Иван") == "И. Иванов"
    assert format_short_name("Иванов") == "Иванов"


def test_return_to_service_skips_weekend_and_holidays():
    holidays = {date(2027, 3, 8)}
    calc = calculate_vacation(date(2027, 3, 1), 15, holidays, 0)
    assert calc.final_end_date == date(2027, 3, 20)  # суббота

    context = build_context(_payload(), HEADER, calc, holidays)
    # 21.03 — воскресенье, значит на службу 22.03 (понедельник)
    assert context["return_to_service_date"] == date(2027, 3, 22)
    assert context["return_to_service_date_ru"] == "«22» марта 2027 г."


def test_date_parts_for_underlines():
    payload = _payload(
        start_date=date(2027, 3, 1),
        service_start_date=date(2015, 1, 1),
    )
    context = build_context(payload, HEADER)
    assert context["vacation_year_tail"] == "27"
    assert context["start_day"] == "01"
    assert context["start_month_ru"] == "марта"
    assert context["start_year_tail"] == "27"
    assert context["service_start_day"] == "01"
    assert context["service_start_month_ru"] == "января"
    assert context["service_start_year_tail"] == "15"


def test_transport_variants():
    assert format_transport(["avia"]) == "авиатранспортом"
    assert format_transport(["rail"]) == "ж/д транспортом"
    assert format_transport(["auto"]) == "автотранспортом"
    assert format_transport(["avia", "rail", "auto"]) == "авиа, ж/д, автотранспортом"
    assert format_transport(["avia", "rail"]) == "авиа, ж/д транспортом"
    assert format_transport(["auto", "avia"]) == "авиа, автотранспортом"
    assert format_transport([], "своим ходом") == "своим ходом"


def test_companion_formats():
    assert (
        format_companion("son", "Иванов Дмитрий Иванович", 2013)
        == "сын - Иванов Дмитрий Иванович 2013 г.р."
    )
    assert (
        format_companion("wife", "Иванова Альбина Ивановна", None)
        == "жена - Иванова Альбина Ивановна"
    )
    assert format_companion("", "Иванов Иван", None) == ""


def test_position_gets_unit_suffix():
    assert format_position("старший инспектор учебного отдела") == (
        "старший инспектор учебного отдела ДВПСА"
    )
    assert format_position("старший инспектор ДВПСА") == "старший инспектор ДВПСА"
    assert format_position("") == ""


def test_split_position_two_lines():
    assert split_position(
        "Врио заместителя начальника университета – начальник ДВПСА полковник вн. сл."
    ) == (
        "Врио заместителя начальника университета –",
        "начальник ДВПСА полковник вн. сл.",
    )
    assert split_position("Просто должность") == ("Просто должность", "")


def test_approver_fields_in_context():
    payload = _payload(
        approver_position="Врио заместителя начальника университета –",
        approver_name="С.А. Савченко",
    )
    context = build_context(payload, HEADER)
    assert context["approver_position"].startswith("Врио")
    assert context["approver_name"] == "С.А. Савченко"


def test_optional_rapot_details_in_context():
    payload = _payload(
        seniority_days=7,
        service_start_date=date(2015, 1, 1),
        companions="жена – Иванова Альбина Ивановна",
        transport="авиатранспортом",
    )
    context = build_context(payload, HEADER)
    assert context["seniority_days"] == 7
    assert context["service_start_date_ru"] == "«01» января 2015 г."
    assert context["companions"].startswith("жена")
    assert context["transport"] == "авиатранспортом"
