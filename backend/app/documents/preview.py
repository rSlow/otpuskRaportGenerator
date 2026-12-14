"""Подготовка .docx к браузерному предпросмотру.

docx-preview не умеет рисовать подчёркнутые табы — линии бланка.
Поэтому в копии документа для предпросмотра подчёркнутые табы заменяются
на подчёркнутые неразрывные пробелы, длина считается по ширине текста
и позиции табуляции (шрифт Times/Liberation Serif через Pillow).
"""

from __future__ import annotations

from functools import lru_cache
from io import BytesIO
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from PIL import ImageFont

NBSP = "\u00a0"
EMU_PER_POINT = 12700
LINE_GAP_PT = 4.0  # зазор перед линией
LINE_SAFETY_PT = 14.0  # запас, чтобы строка не переносилась
FONT_CANDIDATES = (
    r"C:\Windows\Fonts\times.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
)


@lru_cache(maxsize=8)
def _font(size_px: int):
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size=max(size_px, 8))
            except OSError:
                continue
    return None


def _text_width(text: str, size_pt: float) -> float:
    """Ширина текста в пунктах (масштаб: рисуем крупнее, затем делим)."""
    scale = 4
    font = _font(int(round(size_pt * scale)))
    if font is None:
        return len(text) * size_pt * 0.5
    return font.getlength(text) / scale


def _run_size_pt(run, fallback: float = 12.0) -> float:
    size = run.font.size
    return float(size.pt) if size is not None else fallback


def _replace_tabs(paragraph) -> None:
    stops = sorted(stop.position for stop in paragraph.paragraph_format.tab_stops)
    if not stops:
        return

    fmt = paragraph.paragraph_format
    indent_pt = (
        (fmt.left_indent or 0) + (fmt.first_line_indent or 0)
    ) / EMU_PER_POINT
    prefix_width = max(indent_pt, 0.0)
    fallback_size = 12.0
    replaced = False

    run_list = list(paragraph.runs)

    # хвостовой таб после ФИО рисует лишнюю линию и выталкивает имя —
    # в предпросмотре убираем его, если в абзаце есть ещё один таб
    tab_indices = [
        index
        for index, run in enumerate(run_list)
        if run._element.find(qn("w:tab")) is not None
    ]
    if len(tab_indices) >= 2:
        last = tab_indices[-1]
        if all(not run.text.strip() for run in run_list[last + 1 :]):
            run_list[last]._element.getparent().remove(run_list[last]._element)
            run_list.pop(last)

    widths = [
        _text_width(run.text, _run_size_pt(run, fallback_size)) for run in run_list
    ]

    for run_index, run in enumerate(run_list):
        if run._element.find(qn("w:tab")) is None:
            prefix_width += widths[run_index]
            continue

        size_pt = _run_size_pt(run, fallback_size)
        fallback_size = size_pt
        tab_count = len(run._element.findall(qn("w:tab")))
        # оставляем место под текст, который идёт после линии (например, ФИО)
        suffix_width = sum(widths[run_index + 1 :])
        anchor_element = run._element
        # табы в наших бланках одиночные; обрабатываем каждый по порядку
        for _ in range(tab_count):
            stop = next(
                (pos for pos in stops if pos / EMU_PER_POINT > prefix_width + 1),
                None,
            )
            if stop is None:
                break
            available = (
                stop / EMU_PER_POINT
                - prefix_width
                - suffix_width
                - LINE_GAP_PT
                - LINE_SAFETY_PT
            )
            # 3% запаса на разницу метрик шрифта браузера и Pillow
            available -= max(0.0, available * 0.03)
            nbsp_width = _text_width(NBSP, size_pt) or size_pt * 0.25
            count = max(3, int(available / nbsp_width))
            prefix_width += count * nbsp_width + LINE_GAP_PT
            replaced = True

            new_run = paragraph.add_run(NBSP * count)
            rpr = run._element.find(qn("w:rPr"))
            if rpr is not None:
                from copy import deepcopy

                new_run._element.insert(0, deepcopy(rpr))
            new_run.underline = True
            # ставим линию ровно на место таба, а не в конец абзаца
            anchor_element.addnext(new_run._element)
            anchor_element = new_run._element

        # убираем табы из исходного run'а, остальной текст оставляем
        for tab in run._element.findall(qn("w:tab")):
            run._element.remove(tab)
        if not run.text:
            run._element.getparent().remove(run._element)

    if replaced:
        # иначе браузер растягивает пробелы в тексте перед линией
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def tabs_to_lines(content: bytes) -> bytes:
    """Заменить подчёркнутые табы на линии из NBSP (для предпросмотра)."""
    document = Document(BytesIO(content))
    for paragraph in document.paragraphs:
        _replace_tabs(paragraph)
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()
