"""Общие фикстуры: изолированная БД и синтетические .docx-шаблоны.

Важно: переменные окружения выставляются до импорта приложения,
потому что каталог шаблонов читается при импорте реестра.
"""

import os
import tempfile
from pathlib import Path

import pytest

_TMP = Path(tempfile.mkdtemp(prefix="mchs-docs-tests-"))
_TEMPLATES = _TMP / "templates"
_TEMPLATES.mkdir(parents=True, exist_ok=True)

os.environ["DATABASE_PATH"] = str(_TMP / "test.db")
os.environ["TEMPLATES_DIR"] = str(_TEMPLATES)

from docx import Document  # noqa: E402


def _make_template(name: str, lines: list[str]) -> None:
    document = Document()
    for line in lines:
        document.add_paragraph(line)
    document.save(_TEMPLATES / name)


for _template in ("raport_main.docx", "raport_abroad.docx"):
    _make_template(
        _template,
        [
            "{{ header_position }}",
            "{{ header_full_name }}",
            "{{ document_subject }}",
            "{{ full_name }}",
            "{{ vacation_period_with_glue_ru }}",
            "{% if road_days %}дни на дорогу{% endif %}",
        ],
    )


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def header_id(client) -> int:
    response = client.post(
        "/api/admin/headers",
        json={
            "position": "Начальник отдела",
            "rank": "полковник внутренней службы",
            "full_name": "Петров Пётр Петрович",
            "is_active": True,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


@pytest.fixture(scope="session")
def holiday(client) -> dict:
    response = client.post(
        "/api/admin/holidays", json={"date": "2027-03-08", "name": "8 Марта"}
    )
    assert response.status_code == 201, response.text
    return response.json()
