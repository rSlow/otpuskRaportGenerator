from io import BytesIO

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn

from app.documents.preview import NBSP, tabs_to_lines


def _make_docx_with_tab() -> bytes:
    document = Document()
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        4500000, WD_TAB_ALIGNMENT.RIGHT
    )
    paragraph.add_run("Отпуск буду проводить в ")
    tab_run = paragraph.add_run("\t")
    tab_run.underline = True
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_tabs_replaced_with_underlined_lines():
    source = _make_docx_with_tab()
    result = tabs_to_lines(source)

    document = Document(BytesIO(result))
    paragraph = document.paragraphs[0]
    tab_runs = [
        run for run in paragraph.runs if run._element.find(qn("w:tab")) is not None
    ]
    assert tab_runs == []
    assert NBSP in paragraph.text

    line_run = next(run for run in paragraph.runs if NBSP in run.text)
    assert line_run.underline is True
    assert len(line_run.text) > 10


def test_tabs_to_lines_keeps_text():
    result = tabs_to_lines(_make_docx_with_tab())
    text = Document(BytesIO(result)).paragraphs[0].text
    assert text.startswith("Отпуск буду проводить в ")
