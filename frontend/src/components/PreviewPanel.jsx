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
  docPreview,
  busy,
  onDownload,
  onDownloadAll,
  missingFor,
  hasHeaders,
}) {
  const tab = tabs.find((item) => item.docType === activeDoc) || tabs[0];
  const available = docsStatus[tab.docType] !== false;
  const missing = missingFor(tab.docType);
  const canDownload = missing.length === 0 && available;
  const blocks = buildPreview(form, tab.docType, calc, header);
  const exact = Boolean(
    docPreview && docPreview.available && docPreview.docType === tab.docType,
  );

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

      <div className="preview-scroll">
        <article className="sheet">
          <div className="sheet__caption">
            {title} · {exact ? 'точный предпросмотр по шаблону' : 'предварительный макет'}
          </div>

          {exact ? (
            docPreview.paragraphs.map((text, index) => (
              <p className="doc-line doc-line--p" key={`${index}-${text}`}>
                {text}
              </p>
            ))
          ) : (
            blocks.map((block, index) => {
              if (block.type === 'spacer') {
                return <div className="doc-spacer" key={`spacer-${index}`} />;
              }
              return (
                <div className={`doc-line doc-line--${block.type}`} key={`${index}-${block.type}`}>
                  {block.text}
                </div>
              );
            })
          )}
        </article>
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

      {available && hasHeaders && docPreview && !docPreview.available && docPreview.message && (
        <p className="hint hint--warn">
          Предпросмотр по шаблону недоступен: {docPreview.message}
        </p>
      )}

      {available && missing.length > 0 && (
        <p className="hint">Для скачивания заполните: {missing.join(', ')}.</p>
      )}
    </section>
  );
}
