import { useEffect, useRef } from 'react';
import { renderAsync } from 'docx-preview';

import { EXTRA_DOC_LABELS, MAIN_DOC_LABEL } from '../constants';
import { buildPreview } from '../preview';

export default function PreviewPanel({
  tabs,
  activeDoc,
  onSelect,
  form,
  calc,
  header,
  docsStatus,
  preview,
  busy,
  onDownload,
  onDownloadAll,
  missingFor,
  hasHeaders,
}) {
  const hostRef = useRef(null);
  const tab = tabs.find((item) => item.docType === activeDoc) || tabs[0];
  const available = docsStatus[tab.docType] !== false;
  const missing = missingFor(tab.docType);
  const canDownload = missing.length === 0 && available;
  const blocks = buildPreview(form, tab.docType, calc, header);
  const exact = Boolean(preview?.blob && preview.docType === tab.docType);
  const previewError =
    preview && preview.docType === tab.docType ? preview.error : '';

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return undefined;
    host.innerHTML = '';
    if (!exact || !preview?.blob) return undefined;

    let alive = true;
    renderAsync(preview.blob, host, null, {
      className: 'docx-page',
      inWrapper: true,
      ignoreWidth: false,
      ignoreHeight: false,
      breakPages: true,
      renderHeaders: true,
      renderFooters: false,
    }).then(() => {
      if (!alive) return;
      // docx-preview ставит min-height: 1em, а браузер считает высоту строки
      // по шрифту абзаца (12 pt). Для мелких подписей (6 pt) это даёт лишний
      // отступ — подгоняем размер шрифта абзаца под его содержимое.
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
    }).catch(() => {
      if (alive) host.innerHTML = '';
    });

    return () => {
      alive = false;
      host.innerHTML = '';
    };
  }, [exact, preview]);

  const title = tab.isMain ? MAIN_DOC_LABEL : EXTRA_DOC_LABELS[tab.docType] || tab.docType;

  return (
    <section className="panel preview-panel">
      <div className="preview-toolbar">
        <div className="tabs" role="tablist">
          {tabs.map((item, index) => {
            const label = item.isMain
              ? MAIN_DOC_LABEL
              : EXTRA_DOC_LABELS[item.docType] || item.docType;
            return (
              <button
                key={item.docType}
                type="button"
                role="tab"
                aria-selected={item.docType === activeDoc}
                className={`tab ${item.docType === activeDoc ? 'is-active' : ''}`}
                onClick={() => onSelect(item.docType)}
              >
                <span className="tab__index">{index + 1}</span>
                {label}
                {docsStatus[item.docType] === false && (
                  <span className="badge badge--warn">нет шаблона</span>
                )}
              </button>
            );
          })}
        </div>

        <div className="preview-actions">
          <button
            type="button"
            className="btn btn--primary"
            disabled={busy || !canDownload}
            title={
              canDownload
                ? ''
                : missing.length > 0
                  ? `Заполните: ${missing.join(', ')}`
                  : 'Шаблон этого документа ещё не загружен'
            }
            onClick={() => onDownload(tab.docType)}
          >
            {busy ? 'Формирую…' : 'Скачать .docx'}
          </button>
          {tabs.length > 1 && (
            <button
              type="button"
              className="btn"
              disabled={busy || missingFor(form.documentType).length > 0}
              onClick={onDownloadAll}
            >
              Скачать всё (.zip)
            </button>
          )}
        </div>
      </div>

      <div className="docx-caption">
        {title} · {exact ? 'точный предпросмотр по шаблону' : 'предварительный макет'}
      </div>

      <div className="preview-scroll">
        <div
          ref={hostRef}
          className={`docx-host ${exact ? '' : 'docx-host--hidden'}`}
        />
        {!exact && (
          <article className="sheet">
            {blocks.map((block, index) => {
              if (block.type === 'spacer') {
                return <div className="doc-spacer" key={`spacer-${index}`} />;
              }
              return (
                <div
                  className={`doc-line doc-line--${block.type}`}
                  key={`${index}-${block.type}`}
                >
                  {block.text}
                </div>
              );
            })}
          </article>
        )}
      </div>

      {!available && (
        <p className="hint hint--warn">
          Шаблон для этой вкладки ещё не загружен. Положите файл в
          backend/templates — кнопка скачивания включится автоматически.
        </p>
      )}

      {!hasHeaders && (
        <p className="hint hint--warn">
          Не выбрана шапка «Кому». Добавьте её в админке — без шапки документ
          не сформируется и точный предпросмотр недоступен.
        </p>
      )}

      {available && hasHeaders && previewError && (
        <p className="hint hint--warn">
          Предпросмотр по шаблону недоступен: {previewError}
        </p>
      )}

      {available && missing.length > 0 && (
        <p className="hint">Для скачивания заполните: {missing.join(', ')}.</p>
      )}
    </section>
  );
}
