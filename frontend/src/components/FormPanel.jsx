import {
  CHILD_COMPANION_TYPES,
  COMPANION_OPTIONS,
  DOCUMENTS,
  TRANSPORT_OPTIONS,
  USER_TYPES,
} from '../constants';
import { addDays, formatDateRu } from '../utils';
import ExtraDocs from './ExtraDocs.jsx';
import GlueBox from './GlueBox.jsx';

export default function FormPanel({
  form,
  onChange,
  onReset,
  headers,
  approvers,
  spec,
  calc,
  calcError,
  calcLoading,
  missing,
}) {
  const docs = DOCUMENTS[form.userType] || [];
  const showCustomApprover = form.approverId === 'custom' || approvers.length === 0;
  const transports = Array.isArray(form.transports) ? form.transports : [];
  const isMainDoc = form.documentType === 'raport_main';
  const showMain = !isMainDoc || Boolean(form.hasMain);
  const showSeniority = isMainDoc && Boolean(form.hasSeniority);

  function selectUserType(userType) {
    const first = DOCUMENTS[userType][0];
    onChange({
      userType,
      documentType: first.type,
      days: first.defaultDays || '',
      hasMain: true,
      hasSeniority: false,
      extraChecks: {},
      transports: [],
      place: '',
      seniorityDays: '',
      serviceStartDate: '',
      companionType: '',
      companionName: '',
      companionBirthYear: '',
      roadDays: false,
      roadDaysCount: '',
      plannedStartDate: '',
      plannedEndDate: '',
      reason: '',
    });
  }

  function selectDocument(docType) {
    const next = docs.find((doc) => doc.type === docType);
    onChange({ documentType: docType, days: next?.defaultDays ?? form.days });
  }

  function selectApprover(value) {
    if (value === 'custom' || value === '') {
      onChange({ approverId: value });
      return;
    }
    const found = approvers.find((item) => String(item.id) === value);
    onChange({
      approverId: value,
      approverPosition: found ? found.position : '',
      approverName: found ? found.full_name : '',
    });
  }

  function toggleTransport(code) {
    const next = transports.includes(code)
      ? transports.filter((item) => item !== code)
      : [...transports, code];
    onChange({ transports: next });
  }

  const mainDaysCount = showMain && form.days ? Number(form.days) : 0;
  const seniorityDaysCount =
    showSeniority && form.seniorityDays ? Number(form.seniorityDays) : 0;
  const showRoadDays = isMainDoc && showMain && Boolean(form.isPart);
  const roadDaysCount =
    showRoadDays && form.roadDays ? Number(form.roadDaysCount) || 0 : 0;
  const glueDaysCount = showMain ? calc?.glue_days || 0 : 0;
  const totalDays =
    mainDaysCount + seniorityDaysCount + glueDaysCount + roadDaysCount;

  let endDate = '';
  if (form.startDate) {
    if (isMainDoc) {
      if (showMain) {
        const mainEnd =
          calc?.final_end_date ||
          (mainDaysCount ? addDays(form.startDate, mainDaysCount - 1) : '');
        if (mainEnd) {
          endDate = seniorityDaysCount
            ? addDays(mainEnd, seniorityDaysCount)
            : mainEnd;
        }
      } else if (seniorityDaysCount) {
        endDate = addDays(form.startDate, seniorityDaysCount - 1);
      }
    } else if (form.days) {
      endDate = addDays(form.startDate, Number(form.days) - 1);
    }
  }
  if (endDate && roadDaysCount) {
    endDate = addDays(endDate, roadDaysCount);
  }

  return (
    <section className="panel form-panel">
      <div className="panel__title-row">
        <h2 className="panel__title">Данные документа</h2>
        <button type="button" className="btn btn--small" onClick={onReset}>
          Сбросить
        </button>
      </div>

      <div className="segmented">
        {USER_TYPES.map((type) => (
          <button
            type="button"
            key={type.value}
            className={`segmented__item ${form.userType === type.value ? 'is-active' : ''}`}
            onClick={() => selectUserType(type.value)}
          >
            <strong>{type.label}</strong>
            <small>{type.hint}</small>
          </button>
        ))}
      </div>

      <label className="field">
        <span className="field__label">Шапка «Кому»</span>
        {headers.length > 0 ? (
          <select
            value={form.headerId}
            onChange={(event) => onChange({ headerId: event.target.value })}
          >
            {headers.map((header) => (
              <option key={header.id} value={header.id}>
                {[header.position, header.rank, header.full_name].filter(Boolean).join(', ')}
              </option>
            ))}
          </select>
        ) : (
          <p className="hint hint--warn">
            Шапки не заданы — добавьте их в админке (/admin).
          </p>
        )}
      </label>

      <div className="field">
        <span className="field__label">Вид документа</span>
        <div className="doc-cards">
          {docs.map((doc) => (
            <button
              type="button"
              key={doc.type}
              className={`doc-card ${form.documentType === doc.type ? 'is-active' : ''}`}
              onClick={() => selectDocument(doc.type)}
            >
              <span className="doc-card__title">{doc.title}</span>
              <span className="doc-card__hint">{doc.subtitle}</span>
            </button>
          ))}
        </div>
      </div>

      {isMainDoc && (
        <fieldset className="checks">
          <legend>Виды отпуска в рапорте</legend>
          <label className="check">
            <input
              type="checkbox"
              checked={Boolean(form.hasMain)}
              onChange={(event) => onChange({ hasMain: event.target.checked })}
            />
            <span>
              Основной отпуск / часть основного отпуска
              <small>нажмите, чтобы выбрать часть или полный</small>
            </span>
          </label>
          <label className="check">
            <input
              type="checkbox"
              checked={Boolean(form.hasSeniority)}
              onChange={(event) => onChange({ hasSeniority: event.target.checked })}
            />
            <span>
              Дополнительный отпуск за выслугу
              <small>дни за стаж службы</small>
            </span>
          </label>
        </fieldset>
      )}

      {isMainDoc && showMain && (
        <div className="field">
          <span className="field__label">Что предоставляем</span>
          <div className="segmented">
            <button
              type="button"
              className={`segmented__item ${form.isPart ? 'is-active' : ''}`}
              onClick={() => onChange({ isPart: true })}
            >
              <strong>Часть основного отпуска</strong>
              <small>подчёркивается в бланке</small>
            </button>
            <button
              type="button"
              className={`segmented__item ${!form.isPart ? 'is-active' : ''}`}
              onClick={() =>
                onChange({ isPart: false, roadDays: false, roadDaysCount: '' })
              }
            >
              <strong>Основной отпуск</strong>
              <small>если берёте целиком</small>
            </button>
          </div>
        </div>
      )}

      <div className="field-grid">
        <label className="field">
          <span className="field__label">Начало отпуска</span>
          <input
            type="date"
            value={form.startDate}
            onChange={(event) => onChange({ startDate: event.target.value })}
          />
        </label>
        {showMain && (
          <label className="field">
            <span className="field__label">Дней основного</span>
            <input
              type="number"
              min="1"
              max="365"
              value={form.days}
              placeholder="45"
              onChange={(event) => onChange({ days: event.target.value })}
            />
          </label>
        )}
      </div>

      {showMain && spec?.glue && (
        <GlueBox
          form={form}
          onChange={onChange}
          calc={calc}
          calcError={calcError}
          calcLoading={calcLoading}
        />
      )}

      {showRoadDays && (
        <fieldset className="checks">
          <legend>Дни на дорогу</legend>
          <label className="check">
            <input
              type="checkbox"
              checked={form.roadDays}
              onChange={(event) =>
                onChange({
                  roadDays: event.target.checked,
                  roadDaysCount: event.target.checked ? form.roadDaysCount : '',
                })
              }
            />
            <span>
              Предоставить дни на дорогу
              <small>подчёркивается в основном бланке</small>
            </span>
          </label>
          {form.roadDays && (
            <label className="field">
              <span className="field__label">Дней на дорогу (2–15)</span>
              <input
                type="number"
                min="2"
                max="15"
                value={form.roadDaysCount}
                placeholder="2"
                onChange={(event) => onChange({ roadDaysCount: event.target.value })}
              />
            </label>
          )}
        </fieldset>
      )}

      {showSeniority && (
        <label className="field">
          <span className="field__label">Дней за выслугу</span>
          <select
            value={form.seniorityDays}
            onChange={(event) => onChange({ seniorityDays: event.target.value })}
          >
            <option value="">— не указано —</option>
            <option value="5">5</option>
            <option value="10">10</option>
            <option value="15">15</option>
          </select>
        </label>
      )}

      <div className="result-row">
        <div>
          <span className="field__label">Конец отпуска</span>
          <strong>{endDate ? formatDateRu(endDate) : '—'}</strong>
        </div>
        {totalDays > 0 && <span className="hint">Всего: {totalDays} дн.</span>}
      </div>

      <div className="section-divider" />

      <label className="field">
        <span className="field__label">Совместно со мной следует</span>
        <select
          value={form.companionType}
          onChange={(event) =>
            onChange({
              companionType: event.target.value,
              companionBirthYear: '',
            })
          }
        >
          <option value="">— не указано —</option>
          {COMPANION_OPTIONS.map((option) => (
            <option key={option.code} value={option.code}>
              {option.label}
            </option>
          ))}
        </select>
      </label>

      {form.companionType &&
        (CHILD_COMPANION_TYPES.includes(form.companionType) ? (
          <div className="field-grid">
            <label className="field">
              <span className="field__label">ФИО родственника</span>
              <input
                type="text"
                value={form.companionName}
                placeholder="Иванов Дмитрий Иванович"
                onChange={(event) => onChange({ companionName: event.target.value })}
              />
            </label>
            <label className="field">
              <span className="field__label">Год рождения</span>
              <input
                type="number"
                min="1900"
                max="2100"
                value={form.companionBirthYear}
                placeholder="2013"
                onChange={(event) =>
                  onChange({ companionBirthYear: event.target.value })
                }
              />
            </label>
          </div>
        ) : (
          <label className="field">
            <span className="field__label">ФИО родственника</span>
            <input
              type="text"
              value={form.companionName}
              placeholder="Иванова Альбина Ивановна"
              onChange={(event) => onChange({ companionName: event.target.value })}
            />
          </label>
        ))}

      <label className="field">
        <span className="field__label">Стаж службы с</span>
        <input
          type="date"
          value={form.serviceStartDate}
          onChange={(event) => onChange({ serviceStartDate: event.target.value })}
        />
      </label>

      <label className="field">
        <span className="field__label">Отпуск буду проводить в</span>
        <input
          type="text"
          value={form.place}
          placeholder="г. Москва"
          onChange={(event) => onChange({ place: event.target.value })}
        />
      </label>

      <fieldset className="checks">
        <legend>К месту проведения отпуска и обратно следую</legend>
        {TRANSPORT_OPTIONS.map((option) => (
          <label className="check" key={option.code}>
            <input
              type="checkbox"
              checked={transports.includes(option.code)}
              onChange={() => toggleTransport(option.code)}
            />
            <span>{option.label}</span>
          </label>
        ))}
      </fieldset>

      <div className="section-divider" />

      <label className="field">
        <span className="field__label">Должность</span>
        <input
          type="text"
          value={form.position}
          placeholder="старший инспектор учебного отдела"
          onChange={(event) => onChange({ position: event.target.value })}
        />
        <span className="hint">«ДВПСА» добавится в бланке автоматически</span>
      </label>

      <label className="field">
        <span className="field__label">Звание</span>
        <input
          type="text"
          value={form.rank}
          placeholder="сержант вн. сл."
          onChange={(event) => onChange({ rank: event.target.value })}
        />
      </label>

      <label className="field">
        <span className="field__label">ФИО заявителя</span>
        <input
          type="text"
          value={form.fullName}
          placeholder="Иванов Иван Иванович"
          onChange={(event) => onChange({ fullName: event.target.value })}
        />
      </label>

      <div className="section-divider" />

      <label className="field">
        <span className="field__label">Согласующий (мнение начальника)</span>
        <select
          value={form.approverId}
          onChange={(event) => selectApprover(event.target.value)}
        >
          <option value="">— не заполнять —</option>
          {approvers.map((item) => (
            <option key={item.id} value={String(item.id)}>
              {[item.position, item.full_name].filter(Boolean).join(' ')}
            </option>
          ))}
          <option value="custom">Свой вариант…</option>
        </select>
      </label>

      {approvers.length === 0 && (
        <p className="hint hint--warn">
          Справочник согласующих пуст — добавьте варианты в админке или впишите вручную.
        </p>
      )}

      {showCustomApprover && (
        <div className="field-grid">
          <label className="field">
            <span className="field__label">Должность, звание</span>
            <input
              type="text"
              value={form.approverPosition}
              placeholder="Врио заместителя начальника университета –"
              onChange={(event) => onChange({ approverPosition: event.target.value })}
            />
          </label>
          <label className="field">
            <span className="field__label">ФИО согласующего</span>
            <input
              type="text"
              value={form.approverName}
              placeholder="С.А. Савченко"
              onChange={(event) => onChange({ approverName: event.target.value })}
            />
          </label>
        </div>
      )}

      <ExtraDocs form={form} onChange={onChange} spec={spec} />

      {missing.length > 0 && (
        <p className="hint hint--warn">Заполните: {missing.join(', ')}.</p>
      )}
    </section>
  );
}
