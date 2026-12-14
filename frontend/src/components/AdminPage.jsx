import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';

import { api } from '../api';
import ApproversPanel from './ApproversPanel.jsx';
import HolidaysPanel from './HolidaysPanel.jsx';
import TemplatesPanel from './TemplatesPanel.jsx';

const EMPTY_HEADER = { position: '', rank: '', full_name: '', is_active: true };

export default function AdminPage() {
  const [headers, setHeaders] = useState([]);
  const [holidays, setHolidays] = useState([]);
  const [approvers, setApprovers] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [headerForm, setHeaderForm] = useState(EMPTY_HEADER);
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      const [headerList, holidayList, approverList, documentList] = await Promise.all([
        api.listHeaders(),
        api.listHolidays(),
        api.listApprovers(),
        api.getDocuments(),
      ]);
      setHeaders(headerList);
      setHolidays(holidayList);
      setApprovers(approverList);
      setDocuments(documentList);
      setError('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function resetHeaderForm() {
    setHeaderForm(EMPTY_HEADER);
    setEditingId(null);
  }

  async function submitHeader(event) {
    event.preventDefault();
    if (!headerForm.position.trim() && !headerForm.full_name.trim()) {
      setError('Заполните хотя бы должность или ФИО');
      return;
    }
    setError('');
    try {
      if (editingId) {
        await api.updateHeader(editingId, headerForm);
        setNotice('Шапка обновлена');
      } else {
        await api.createHeader(headerForm);
        setNotice('Шапка добавлена');
      }
      resetHeaderForm();
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  function startEdit(header) {
    setEditingId(header.id);
    setHeaderForm({
      position: header.position,
      rank: header.rank,
      full_name: header.full_name,
      is_active: header.is_active,
    });
  }

  async function removeHeader(header) {
    const label = header.full_name || header.position || `#${header.id}`;
    if (!window.confirm(`Удалить шапку «${label}»?`)) return;
    try {
      await api.deleteHeader(header.id);
      setNotice('Шапка удалена');
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  async function createHoliday(payload) {
    setError('');
    try {
      await api.createHoliday(payload);
      setNotice('Праздник добавлен');
      await load();
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    }
  }

  async function removeHoliday(holiday) {
    if (!window.confirm(`Удалить праздник ${holiday.date}?`)) return;
    try {
      await api.deleteHoliday(holiday.id);
      setNotice('Праздник удалён');
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  async function createApprover(payload) {
    setError('');
    try {
      await api.createApprover(payload);
      setNotice('Согласующий добавлен');
      await load();
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    }
  }

  async function removeApprover(approver) {
    const label = approver.full_name || approver.position || `#${approver.id}`;
    if (!window.confirm(`Удалить согласующего «${label}»?`)) return;
    try {
      await api.deleteApprover(approver.id);
      setNotice('Согласующий удалён');
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>Админка</h1>
          <p className="app-header__sub">
            Шапки «Кому», праздничные дни, состояние шаблонов
          </p>
        </div>
        <nav className="app-nav">
          <Link to="/" className="btn btn--ghost">
            К генератору
          </Link>
        </nav>
      </header>

      {(error || notice) && (
        <div className={`toast ${error ? 'toast--error' : 'toast--ok'}`} role="status">
          <span>{error || notice}</span>
          <button
            type="button"
            onClick={() => {
              setError('');
              setNotice('');
            }}
          >
            ×
          </button>
        </div>
      )}

      <main className="admin-layout">
        <section className="panel">
          <h2 className="panel__title">Шапки «Кому»</h2>

          <form className="admin-form" onSubmit={submitHeader}>
            <label className="field">
              <span className="field__label">Должность руководителя</span>
              <input
                type="text"
                value={headerForm.position}
                placeholder="Начальник Главного управления"
                onChange={(event) =>
                  setHeaderForm({ ...headerForm, position: event.target.value })
                }
              />
            </label>
            <label className="field">
              <span className="field__label">Звание</span>
              <input
                type="text"
                value={headerForm.rank}
                placeholder="генерал-майор внутренней службы"
                onChange={(event) => setHeaderForm({ ...headerForm, rank: event.target.value })}
              />
            </label>
            <label className="field">
              <span className="field__label">ФИО</span>
              <input
                type="text"
                value={headerForm.full_name}
                placeholder="Иванов Иван Иванович"
                onChange={(event) =>
                  setHeaderForm({ ...headerForm, full_name: event.target.value })
                }
              />
            </label>
            <label className="check">
              <input
                type="checkbox"
                checked={headerForm.is_active}
                onChange={(event) =>
                  setHeaderForm({ ...headerForm, is_active: event.target.checked })
                }
              />
              <span>Показывать в форме генератора</span>
            </label>
            <div className="admin-form__actions">
              <button type="submit" className="btn btn--primary">
                {editingId ? 'Сохранить изменения' : 'Добавить шапку'}
              </button>
              {editingId && (
                <button type="button" className="btn" onClick={resetHeaderForm}>
                  Отмена
                </button>
              )}
            </div>
          </form>

          <table className="admin-table">
            <thead>
              <tr>
                <th>Должность</th>
                <th>Звание</th>
                <th>ФИО</th>
                <th>В форме</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {headers.map((header) => (
                <tr key={header.id} className={header.is_active ? '' : 'is-muted'}>
                  <td>{header.position}</td>
                  <td>{header.rank}</td>
                  <td>{header.full_name}</td>
                  <td>{header.is_active ? 'да' : 'нет'}</td>
                  <td className="admin-table__actions">
                    <button
                      type="button"
                      className="btn btn--small"
                      onClick={() => startEdit(header)}
                    >
                      Изменить
                    </button>
                    <button
                      type="button"
                      className="btn btn--small btn--danger"
                      onClick={() => removeHeader(header)}
                    >
                      Удалить
                    </button>
                  </td>
                </tr>
              ))}
              {!loading && headers.length === 0 && (
                <tr>
                  <td colSpan="5" className="admin-table__empty">
                    Пока нет ни одной шапки
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </section>

        <HolidaysPanel
          holidays={holidays}
          loading={loading}
          onCreate={createHoliday}
          onDelete={removeHoliday}
        />

        <ApproversPanel
          approvers={approvers}
          loading={loading}
          onCreate={createApprover}
          onDelete={removeApprover}
        />

        <TemplatesPanel documents={documents} />
      </main>
    </div>
  );
}
