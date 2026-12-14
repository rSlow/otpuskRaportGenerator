"""Самодостаточный HTML для сравнения рендера docx-preview.

Открыть в браузере и посмотреть два варианта: experimental ON/OFF.
"""

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "frontend" / "node_modules" / "docx-preview" / "dist" / "docx-preview.min.js"
DOCX = ROOT / "samples" / "raport_main_новый_пример.docx"
OUT = ROOT / "samples" / "preview.html"

bundle = BUNDLE.read_text(encoding="utf-8").replace("</script", "<\\/script")
docx_b64 = base64.b64encode(DOCX.read_bytes()).decode("ascii")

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
<h1>docx-preview: сравнение режимов</h1>
<h2>1. experimental: ON (табы включены)</h2>
<div class="docx-host" id="host-on"></div>
<h2>2. experimental: OFF (как сейчас на сайте)</h2>
<div class="docx-host" id="host-off"></div>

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
  function render(hostId, experimental) {
    return docx.renderAsync(toBlob(), document.getElementById(hostId), null, {
      className: 'docx-page',
      inWrapper: true,
      ignoreWidth: false,
      ignoreHeight: false,
      breakPages: true,
      renderHeaders: true,
      renderFooters: false,
      experimental: experimental,
    });
  }
  Promise.all([render('host-on', true), render('host-off', false)])
    .then(() => { document.title += ' — готово'; })
    .catch((error) => {
      document.body.insertAdjacentHTML('afterbegin', '<pre>' + error + '</pre>');
    });
</script>
</body>
</html>
"""

html = HTML.replace("__BUNDLE__", bundle).replace("__DOCX__", docx_b64)
OUT.write_text(html, encoding="utf-8")
print("saved:", OUT, OUT.stat().st_size, "bytes")
