import { useState } from 'react';

const EMPTY = { position: '', full_name: '', is_active: true };

export default function ApproversPanel({ approvers, loading, onCreate, onDelete }) {
  const [form, setForm] = useState(EMPTY);
  const [submitting, setSubmitting] = useState(false);

  async function submit(event) {
    event.preventDefault();
    if (!form.position.trim() && !form.full_name.trim()) return;
    setSubmitting(true);
    const ok = await onCreate(form);
    if (ok) setForm(EMPTY);
    setSubmitting(false);
  }

  return (
    <section className="panel">
      <h2 className="panel__title">Согласующие</h2>
      <p className="hint">
        Варианты для блока «Мнение непосредственного начальника»: постоянный
        руководитель, врио и т.п. В форме пользователь выбирает нужный вариант.
        Должность можно разбить на две строки тире — «… – начальник ДВПСА …»:
        в бланке вторая часть уйдёт на строку с подписью.
      </p>

      <form className="admin-form" onSubmit={submit}>
        <label className="field">
          <span className="field__label">Должность, звание</span>
          <input
            type="text"
            value={form.position}
            placeholder="Врио заместителя начальника университета –"
            onChange={(event) => setForm({ ...form, position: event.target.value })}
          />
        </label>
        <label className="field">
          <span className="field__label">ФИО</span>
          <input
            type="text"
            value={form.full_name}
            placeholder="С.А. Савченко"
            onChange={(event) => setForm({ ...form, full_name: event.target.value })}
          />
        </label>
        <label className="check">
          <input
            type="checkbox"
            checked={form.is_active}
            onChange={(event) => setForm({ ...form, is_active: event.target.checked })}
          />
          <span>Показывать в форме генератора</span>
        </label>
        <div className="admin-form__actions">
          <button type="submit" className="btn btn--primary" disabled={submitting}>
            Добавить согласующего
          </button>
        </div>
      </form>

      <table className="admin-table">
        <thead>
          <tr>
            <th>Должность, звание</th>
            <th>ФИО</th>
            <th>В форме</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {approvers.map((approver) => (
            <tr key={approver.id} className={approver.is_active ? '' : 'is-muted'}>
              <td>{approver.position}</td>
              <td>{approver.full_name}</td>
              <td>{approver.is_active ? 'да' : 'нет'}</td>
              <td className="admin-table__actions">
                <button
                  type="button"
                  className="btn btn--small btn--danger"
                  onClick={() => onDelete(approver)}
                >
                  Удалить
                </button>
              </td>
            </tr>
          ))}
          {!loading && approvers.length === 0 && (
            <tr>
              <td colSpan="4" className="admin-table__empty">
                Пока нет согласующих — в форме можно ввести вручную
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </section>
  );
}
