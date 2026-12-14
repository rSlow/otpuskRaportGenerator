"""Генерация .docx: рендер шаблонов docxtpl, текстовый предпросмотр, архив."""

from __future__ import annotations

from io import BytesIO
from datetime import date
from pathlib import Path
from typing import Iterable
from zipfile import ZIP_DEFLATED, ZipFile

from docx import Document as DocxDocument
from docxtpl import DocxTemplate
from jinja2 import ChainableUndefined, Environment

from ..schemas import DocumentGenerateRequest, VacationCalcResponse
from .context import build_context
from .preview import tabs_to_lines
from .registry import DocumentSpec, get_spec, validate_payload

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
ZIP_MIME = "application/zip"


class TemplateNotAvailableError(RuntimeError):
    """Шаблон .docx не загружен в каталог шаблонов."""

    def __init__(self, spec: DocumentSpec):
        self.spec = spec
        super().__init__(
            f"Шаблон «{spec.template_name}» не загружен. Положите файл в каталог "
            f"шаблонов (backend/templates) — и документ «{spec.title}» станет доступен."
        )


def _jinja_env() -> Environment:
    # Неизвестные плейсхолдеры подставляются пустой строкой, а не ломают генерацию.
    return Environment(undefined=ChainableUndefined)


_TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}


def _slugify(value: str) -> str:
    """Транслитерация для имени файла (кириллица в Content-Disposition нежелательна)."""
    chars: list[str] = []
    for char in value.lower():
        if char in _TRANSLIT:
            chars.append(_TRANSLIT[char])
        elif char.isascii() and char.isalnum():
            chars.append(char)
        else:
            chars.append("_")
    slug = "".join(chars).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug


def build_filename(
    spec: DocumentSpec,
    payload: DocumentGenerateRequest,
    calc: VacationCalcResponse | None = None,
) -> str:
    start = calc.start_date if calc else payload.start_date
    parts = [spec.document_type.value]
    surname = _slugify(payload.full_name).split("_")[0] if payload.full_name else ""
    if surname:
        parts.append(surname)
    if start:
        parts.append(start.isoformat())
    return "_".join(parts) + ".docx"


def render_document(
    payload: DocumentGenerateRequest,
    header: object,
    calc: VacationCalcResponse | None = None,
    holidays: set[date] | None = None,
    validate: bool = True,
    tab_lines: bool = False,
) -> tuple[bytes, str]:
    """Отрендерить один .docx. Возвращает (содержимое, имя файла).

    :param validate: False — для живого предпросмотра: рендерим даже с пустыми полями
    :param tab_lines: True — для предпросмотра: подчёркнутые табы заменяются линиями
    """
    spec = validate_payload(payload) if validate else get_spec(payload.document_type)
    if not spec.template_available:
        raise TemplateNotAvailableError(spec)

    template = DocxTemplate(str(spec.template_path))
    template.render(build_context(payload, header, calc, holidays), _jinja_env())

    buffer = BytesIO()
    template.save(buffer)
    content = buffer.getvalue()
    if tab_lines:
        content = tabs_to_lines(content)
    return content, build_filename(spec, payload, calc)


def extract_paragraphs(content: bytes) -> list[str]:
    """Вытащить непустые абзацы из .docx (для точного предпросмотра)."""
    document = DocxDocument(BytesIO(content))
    texts: list[str] = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            texts.append(text)

    # Шапка и реквизиты в бланках часто набраны таблицей.
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    text = paragraph.text.strip()
                    if text:
                        texts.append(text)

    return texts


def build_bundle(files: Iterable[tuple[bytes, str]], missing: list[str]) -> bytes:
    """Собрать zip-архив из отрендеренных документов."""
    buffer = BytesIO()
    used: set[str] = set()

    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        for content, filename in files:
            name = filename
            counter = 2
            while name in used:
                path = Path(filename)
                name = f"{path.stem}_{counter}{path.suffix}"
                counter += 1
            used.add(name)
            archive.writestr(name, content)

        if missing:
            archive.writestr(
                "_not_generated.txt",
                "Эти документы не сформированы — шаблоны ещё не загружены:\n\n"
                + "\n".join(missing)
                + "\n",
            )

    return buffer.getvalue()
