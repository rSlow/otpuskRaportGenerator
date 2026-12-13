from datetime import date
from types import SimpleNamespace

from app.documents.context import build_context, format_date_ru, format_period_ru
from app.schemas import DocumentGenerateRequest, DocumentType, UserType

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
