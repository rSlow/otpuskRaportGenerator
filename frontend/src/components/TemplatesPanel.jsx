export default function TemplatesPanel({ documents }) {
  return (
    <section className="panel">
      <h2 className="panel__title">Шаблоны .docx</h2>
      <p className="hint">
        Файлы лежат в backend/templates. Пока шаблона нет, кнопка скачивания
        этого документа отключена. Как размечать плейсхолдеры — docs/TEMPLATES.md.
      </p>

      <ul className="template-list">
        {documents.map((document) => (
          <li
            key={document.document_type}
            className={document.template_available ? 'is-ok' : 'is-warn'}
          >
            <div>
              <div className="template-list__name">{document.template_name}</div>
              <div className="template-list__title">{document.title}</div>
            </div>
            <span
              className={`badge ${document.template_available ? 'badge--ok' : 'badge--warn'}`}
            >
              {document.template_available ? 'загружен' : 'нет файла'}
            </span>
          </li>
        ))}
        {documents.length === 0 && <li className="admin-table__empty">Нет данных</li>}
      </ul>
    </section>
  );
}
