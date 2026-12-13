"""Проверка .docx-шаблонов: наличие файлов и неизвестные плейсхолдеры.

Запуск из каталога backend:
    uv run python scripts/inspect_templates.py

Код возврата 1 — есть шаблоны с неизвестными переменными (они получат пустую строку).
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

# В Windows-консоли кириллица может ронять print при cp1251/cp866
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001 - не критично для диагностики
    pass

from docxtpl import DocxTemplate  # noqa: E402

from app.documents.context import build_context  # noqa: E402
from app.documents.registry import DOCUMENTS, TEMPLATES_DIR  # noqa: E402
from app.schemas import DocumentGenerateRequest, DocumentType, UserType  # noqa: E402

HEADER = SimpleNamespace(
    position="Начальник отдела",
    rank="полковник внутренней службы",
    full_name="Петров Пётр Петрович",
)


def _sample_payload(
    document_type: DocumentType, user_type: UserType
) -> DocumentGenerateRequest:
    """Полный пример запроса — чтобы в контексте присутствовали все ключи."""
    return DocumentGenerateRequest(
        document_type=document_type,
        user_type=user_type,
        header_id=1,
        approver="Заместитель начальника",
        position="командир отделения",
        rank="сержант внутренней службы",
        full_name="Иванов Иван Иванович",
        start_date=date(2027, 3, 1),
        days=15,
        place="г. Сочи",
        road_days=True,
        glue_days=5,
        already_used_glue_days=2,
        planned_start_date=date(2027, 6, 1),
        planned_end_date=date(2027, 6, 14),
        reason="производственная необходимость",
        extra={"some_extra_field": "значение"},
    )


def main() -> int:
    print(f"Каталог шаблонов: {TEMPLATES_DIR}")
    missing = 0
    problems = 0

    for spec in DOCUMENTS:
        print(f"\n== {spec.document_type.value} — {spec.title}")

        if not spec.template_available:
            print(f"   НЕТ ФАЙЛА: {spec.template_name}")
            missing += 1
            continue

        payload = _sample_payload(spec.document_type, spec.user_type)
        context = build_context(payload, HEADER)

        try:
            template = DocxTemplate(str(spec.template_path))
            variables = sorted(template.get_undeclared_template_variables())
        except Exception as exc:  # noqa: BLE001 - скрипт диагностический
            print(f"   ОШИБКА ЧТЕНИЯ {spec.template_name}: {exc}")
            problems += 1
            continue

        unknown = [name for name in variables if name not in context]
        print(f"   файл: {spec.template_name}")
        print(f"   плейсхолдеров: {len(variables)}")

        if unknown:
            problems += 1
            print("   НЕИЗВЕСТНЫЕ ПЕРЕМЕННЫЕ (подставятся пустыми):")
            for name in unknown:
                print(f"     - {name}")
        else:
            print("   ок: все переменные шаблона известны")

    print(f"\nИтого: нет файлов — {missing}, шаблонов с замечаниями — {problems}")
    return 0 if problems == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
