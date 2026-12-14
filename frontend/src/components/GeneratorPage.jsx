import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';

import { api, saveBlob } from '../api';
import { DOCUMENTS, createEmptyForm } from '../constants';
import { buildPayload } from '../utils';
import FormPanel from './FormPanel.jsx';
import PreviewPanel from './PreviewPanel.jsx';

export default function GeneratorPage() {
  const [form, setForm] = useState(createEmptyForm);
  const [headers, setHeaders] = useState([]);
  const [approvers, setApprovers] = useState([]);
  const [docsStatus, setDocsStatus] = useState({});
  const [calc, setCalc] = useState(null);
  const [calcError, setCalcError] = useState('');
  const [calcLoading, setCalcLoading] = useState(false);
  const [activeDoc, setActiveDoc] = useState('raport_main');
  const [preview, setPreview] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const patchForm = (patch) => setForm((prev) => ({ ...prev, ...patch }));

  useEffect(() => {
    let alive = true;

    api
      .getHeaders()
      .then((list) => {
        if (!alive) return;
        setHeaders(list);
        setForm((prev) =>
          prev.headerId === '' && list.length > 0 ? { ...prev, headerId: list[0].id } : prev,
        );
      })
      .catch((err) => alive && setError(err.message));

    api
      .getDocuments()
      .then((list) => {
        if (!alive) return;
        const status = {};
        for (const item of list) status[item.document_type] = item.template_available;
        setDocsStatus(status);
      })
      .catch(() => {});

    api
      .getApprovers()
      .then((list) => {
        if (alive) setApprovers(list);
      })
      .catch(() => {});

    return () => {
      alive = false;
    };
  }, []);

  const spec = useMemo(() => {
    const list = DOCUMENTS[form.userType] || [];
    return list.find((doc) => doc.type === form.documentType) || list[0];
  }, [form.userType, form.documentType]);

  useEffect(() => {
    if (!spec?.glue || !form.startDate || !form.days) {
      setCalc(null);
      setCalcError('');
      setCalcLoading(false);
      return undefined;
    }

    setCalcLoading(true);
    const timer = setTimeout(() => {
      api
        .calculate({
          start_date: form.startDate,
          days: Number(form.days),
          already_used_glue_days: Number(form.alreadyUsedGlue) || 0,
        })
        .then((result) => {
          setCalc(result);
          setCalcError('');
        })
        .catch((err) => {
          setCalc(null);
          setCalcError(err.message);
        })
        .finally(() => setCalcLoading(false));
    }, 350);

    return () => clearTimeout(timer);
  }, [spec, form.startDate, form.days, form.alreadyUsedGlue]);

  const tabs = useMemo(() => {
    const list = [{ docType: form.documentType, isMain: true }];
    for (const extra of spec?.extras || []) {
      if (form.extraChecks[extra.key]) {
        list.push({ docType: extra.docType, isMain: false });
      }
    }
    return list;
  }, [form.documentType, form.extraChecks, spec]);

  useEffect(() => {
    if (!tabs.some((item) => item.docType === activeDoc)) {
      setActiveDoc(form.documentType);
    }
  }, [tabs, activeDoc, form.documentType]);

  const header = useMemo(
    () => headers.find((item) => String(item.id) === String(form.headerId)) || null,
    [headers, form.headerId],
  );

  function missingFor(docType) {
    const items = [];
    if (!form.headerId) items.push('шапка «Кому»');
    if (!form.fullName.trim()) items.push('ФИО');
    if (!form.startDate) items.push('дата начала');
    if (spec?.requiresDays && !form.days) items.push('количество дней');
    if (docType === 'raport_abroad' && !form.place.trim()) items.push('место (страна)');
    return items;
  }

  const mainMissing = missingFor(form.documentType);
  // Приклеенные дни нужны и в доп. бланках (например, выезд за границу — на весь период)
  const calcFor = (docType) => (spec?.glue ? calc : null);

  useEffect(() => {
    if (docsStatus[activeDoc] !== true) {
      setPreview(null);
      return undefined;
    }
    let alive = true;
    const timer = setTimeout(() => {
      api
        .previewFile(buildPayload(form, activeDoc, calcFor(activeDoc)))
        .then(({ blob }) => {
          if (alive) setPreview({ docType: activeDoc, blob, error: '' });
        })
        .catch((err) => {
          if (alive) setPreview({ docType: activeDoc, blob: null, error: err.message });
        });
    }, 600);
    return () => {
      alive = false;
      clearTimeout(timer);
    };
  }, [activeDoc, docsStatus, form, calc]);

  async function downloadOne(docType) {
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const { blob, filename } = await api.generate(
        buildPayload(form, docType, calcFor(docType)),
      );
      saveBlob(blob, filename);
      setNotice(`Документ сформирован: ${filename}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function downloadAll() {
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const documents = tabs.map((item) =>
        buildPayload(form, item.docType, calcFor(item.docType)),
      );
      const { blob, filename } = await api.generateBundle({ documents });
      saveBlob(blob, filename);
      setNotice(`Архив сформирован: ${filename}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>Рапорты и заявления на отпуск</h1>
          <p className="app-header__sub">Генератор бланков · МЧС России</p>
        </div>
        <nav className="app-nav">
          <Link to="/admin" className="btn btn--ghost">
            Админка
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

      <main className="app-layout">
        <FormPanel
          form={form}
          onChange={patchForm}
          headers={headers}
          approvers={approvers}
          spec={spec}
          calc={calc}
          calcError={calcError}
          calcLoading={calcLoading}
          missing={mainMissing}
        />
        <PreviewPanel
          tabs={tabs}
          activeDoc={activeDoc}
          onSelect={setActiveDoc}
          form={form}
          calc={calc}
          header={header}
          docsStatus={docsStatus}
          preview={preview}
          busy={busy}
          onDownload={downloadOne}
          onDownloadAll={downloadAll}
          missingFor={missingFor}
          hasHeaders={headers.length > 0}
        />
      </main>
    </div>
  );
}
