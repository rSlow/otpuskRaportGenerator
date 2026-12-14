"""Самодостаточный HTML для сравнения рендера docx-preview.

Скрипт: рендерит пример документа из текущего шаблона (с линиями вместо
табов) и собирает samples/preview.html, который открывается в браузере.

Запуск из каталога backend:
    uv run python scripts/make_preview_html.py
"""

import base64
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))

from app.documents.generator import render_document  # noqa: E402
from app.schemas import DocumentGenerateRequest, DocumentType, UserType  # noqa: E402

BUNDLE = ROOT / "frontend" / "node_modules" / "docx-preview" / "dist" / "docx-preview.min.js"
JSZIP = ROOT / "frontend" / "node_modules" / "jszip" / "dist" / "jszip.min.js"
OUT = ROOT / "samples" / "preview.html"
SAMPLE = ROOT / "samples" / "raport_main_новый_пример.docx"

bundle = BUNDLE.read_text(encoding="utf-8").replace("</script", "<\\/script")
jszip = JSZIP.read_text(encoding="utf-8").replace("</script", "<\\/script")

header = SimpleNamespace(
    position=(
        "Первому заместителю начальника Санкт-Петербургского университета "
        "ГПС МЧС России"
    ),
    rank="генерал-майору внутренней службы",
    full_name="А.С. Смирнову",
)
payload = DocumentGenerateRequest(
    document_type=DocumentType.RAPORT_MAIN,
    user_type=UserType.EMPLOYEE,
    header_id=1,
    full_name="Иванов Иван Иванович",
    position="старший инспектор учебного отдела",
    rank="капитан вн. сл.",
    start_date=date(2027, 3, 1),
    days=15,
    seniority_days=10,
    has_main=True,
    has_seniority=True,
    service_start_date=date(2015, 1, 1),
    place="г. Москва",
    transports=["rail", "auto"],
    companion_type="son",
    companion_name="Иванов Дмитрий Иванович",
    companion_birth_year=2013,
    approver_position=(
        "Врио заместителя начальника университета – "
        "начальник ДВПСА полковник вн. сл."
    ),
    approver_name="С.А. Савченко",
)
content, _ = render_document(
    payload, header, None, set(), validate=False, tab_lines=True
)
SAMPLE.write_bytes(content)
docx_b64 = base64.b64encode(content).decode("ascii")

HTML = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Сравнение рендера рапорта</title>
<style>
  body { margin: 0; padding: 16px; background: #e7ecf3; font-family: 'Segoe UI', Arial, sans-serif; }
  h1 { font-size: 18px; }
  h2 { font-size: 15px; margin: 24px 0 8px; }
  .docx-host { background: #fff; padding: 8px; border: 1px solid #cbd5e1; overflow: auto; }
  .docx-host .docx-wrapper { background: transparent !important; padding: 0 !important; }
  .docx-host .docx-wrapper, .docx-host .docx-wrapper *,
  .docx-host .docx-page, .docx-host .docx-page * {
    hyphens: none !important; -webkit-hyphens: none !important; word-break: normal !important;
  }
  .docx-host .docx-wrapper > .docx-page {
    margin: 0 auto 16px; background: #fff; box-shadow: 0 2px 14px rgba(15,35,60,.14);
  }
</style>
</head>
<body>
<h1>Предпросмотр рапорта</h1>
<div class="docx-host" id="host"></div>
<pre id="dbg" hidden style="background:#fff;font-size:11px;white-space:pre-wrap"></pre>

<script>__JSZIP__</script>
<script>__BUNDLE__</script>
<script>
  const b64 = "__DOCX__";
  function toBlob() {
    const binary = atob(b64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return new Blob([bytes], {
      type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    });
  }
  function render() {
    return docx.renderAsync(toBlob(), document.getElementById('host'), null, {
      className: 'docx-page',
      inWrapper: true,
      ignoreWidth: false,
      ignoreHeight: false,
      breakPages: true,
      renderHeaders: true,
      renderFooters: false,
    });
  }

  render()
    .then(() => {
      const host = document.getElementById('host');
      host.querySelectorAll('p').forEach((paragraph) => {
        if (!paragraph.textContent.trim()) return;
        paragraph.style.minHeight = '0';
        let maxSize = 0;
        paragraph.querySelectorAll('span').forEach((span) => {
          const size = parseFloat(getComputedStyle(span).fontSize) || 0;
          if (size > maxSize) maxSize = size;
        });
        if (maxSize > 0) paragraph.style.fontSize = `${maxSize}px`;
      });

      const paragraphs = Array.from(host.querySelectorAll('p'));
      const rows = [];
      paragraphs.forEach((p, index) => {
        const text = p.textContent || '';
        if (!text.trim()) return;
        const rect = p.getBoundingClientRect();
        const prev = paragraphs[index - 1];
        const gap = prev
          ? Math.round(rect.top - prev.getBoundingClientRect().bottom)
          : 0;
        rows.push(
          `h=${Math.round(rect.height)} gap=${gap} text=${text.slice(0, 40).replace(/\\u00a0/g, '_')}`
        );
      });
      document.getElementById('dbg').textContent = rows.join('\\n');
      document.title += ' — готово';
    })
    .catch((error) => {
      document.body.insertAdjacentHTML('afterbegin', '<pre>' + error + '</pre>');
    });
</script>
</body>
</html>
"""

html = (
    HTML.replace("__JSZIP__", jszip)
    .replace("__BUNDLE__", bundle)
    .replace("__DOCX__", docx_b64)
)
OUT.write_text(html, encoding="utf-8")
print("saved:", OUT, OUT.stat().st_size, "bytes")
