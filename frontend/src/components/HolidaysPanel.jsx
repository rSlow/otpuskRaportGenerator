import { useState } from 'react';

import { formatDateRu } from '../utils';

export default function HolidaysPanel({ holidays, loading, onCreate, onDelete }) {
  const [form, setForm] = useState({ date: '', name: '' });
  const [submitting, setSubmitting] = useState(false);

  async function submit(event) {
    event.preventDefault();
    if (!form.date) return;
    setSubmitting(true);
    const created = await onCreate({ date: form.date, name: form.name.trim() });
    if (created) setForm({ date: '', name: '' });
    setSubmitting(false);
  }

  return (
    <section className="panel">
      <h2 className="panel__title">Праздничные дни</h2>
      <p className="hint">
        Праздники учитываются при приклеивании дней к основному отпуску. Федеральные
        праздники не захардкожены — добавьте нужные даты на год.
      </p>

      <form className="admin-form admin-form--row" onSubmit={submit}>
        <label className="field">
          <span className="field__label">Дата</span>
          <input
            type="date"
            value={form.date}
            onChange={(event) => setForm({ ...form, date: event.target.value })}
          />
        </label>
        <label className="field">
          <span className="field__label">Название</span>
          <input
            type="text"
            value={form.name}
            placeholder="например, День защитника Отечества"
            onChange={(event) => setForm({ ...form, name: event.target.value })}
          />
        </label>
        <button type="submit" className="btn btn--primary" disabled={submitting || !form.date}>
          Добавить
        </button>
      </form>

      <table className="admin-table">
        <thead>
          <tr>
            <th>Дата</th>
            <th>Название</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {holidays.map((holiday) => (
            <tr key={holiday.id}>
              <td>{formatDateRu(holiday.date)}</td>
              <td>{holiday.name || '—'}</td>
              <td className="admin-table__actions">
                <button
                  type="button"
                  className="btn btn--small btn--danger"
                  onClick={() => onDelete(holiday)}
                >
                  Удалить
                </button>
              </td>
            </tr>
          ))}
          {!loading && holidays.length === 0 && (
            <tr>
              <td colSpan="3" className="admin-table__empty">
                Праздники не заданы — приклеивание будет считать только выходные
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </section>
  );
}
