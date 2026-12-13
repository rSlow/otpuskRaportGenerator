import { formatDateRu } from '../utils';

export default function FormExtras({
  form,
  onChange,
  spec,
  calc,
  calcError,
  calcLoading,
  missing,
}) {
  function toggleExtra(key, checked) {
    onChange({ extraChecks: { ...form.extraChecks, [key]: checked } });
  }

  const hasExtras = spec?.roadDays || (spec?.extras?.length ?? 0) > 0;

  return (
    <>
      {spec?.glue && (
        <div className="glue-box">
          <div className="box-head">
            <span>Приклеивание выходных и праздничных дней</span>
            <small>лимит 10 дней в календарном году</small>
          </div>
          <label className="field">
            <span className="field__label">
              Уже использовано дней приклеивания в этом году
            </span>
            <input
              type="number"
              min="0"
              max="10"
              value={form.alreadyUsedGlue}
              onChange={(event) => onChange({ alreadyUsedGlue: event.target.value })}
            />
          </label>
          {calcLoading && <p className="hint">Считаю…</p>}
          {calcError && <p className="hint hint--warn">{calcError}</p>}
          {calc && (
            <dl className="calc">
              <div>
                <dt>Выходных в периоде</dt>
                <dd>{calc.weekend_days}</dd>
              </div>
              <div>
                <dt>Праздничных</dt>
                <dd>{calc.holiday_days}</dd>
              </div>
              <div>
                <dt>Приклеено</dt>
                <dd>{calc.glue_days}</dd>
              </div>
              <div>
                <dt>Остаток лимита</dt>
                <dd>{calc.glue_limit_left}</dd>
              </div>
              <div className="calc__wide">
                <dt>Отпуск по</dt>
                <dd>{formatDateRu(calc.end_date)}</dd>
              </div>
              <div className="calc__wide">
                <dt>С приклеенными днями по</dt>
                <dd>{formatDateRu(calc.final_end_date)}</dd>
              </div>
            </dl>
          )}
          {calc?.limit_exceeded && (
            <p className="hint hint--warn">
              Лимит превышен: приклеено {calc.glue_days} из{' '}
              {calc.weekend_days + calc.holiday_days} возможных дней.
            </p>
          )}
        </div>
      )}

      {hasExtras && (
        <fieldset className="checks">
          <legend>Дополнительно</legend>
          {spec.roadDays && (
            <label className="check">
              <input
                type="checkbox"
                checked={form.roadDays}
                onChange={(event) => onChange({ roadDays: event.target.checked })}
              />
              <span>
                Предоставить дни на дорогу
                <small>подчёркивается в основном бланке</small>
              </span>
            </label>
          )}
          {(spec.extras || []).map((extra) => (
            <label className="check" key={extra.key}>
              <input
                type="checkbox"
                checked={Boolean(form.extraChecks[extra.key])}
                onChange={(event) => toggleExtra(extra.key, event.target.checked)}
              />
              <span>
                {extra.label}
                <small>отдельный документ на отдельной вкладке</small>
              </span>
            </label>
          ))}
        </fieldset>
      )}

      {form.extraChecks.reschedule && (
        <div className="glue-box">
          <div className="box-head">
            <span>Перенос отпуска в графике</span>
            <small>данные для бланка о переносе</small>
          </div>
          <div className="field-grid">
            <label className="field">
              <span className="field__label">По графику с</span>
              <input
                type="date"
                value={form.plannedStartDate}
                onChange={(event) => onChange({ plannedStartDate: event.target.value })}
              />
            </label>
            <label className="field">
              <span className="field__label">По графику по</span>
              <input
                type="date"
                value={form.plannedEndDate}
                onChange={(event) => onChange({ plannedEndDate: event.target.value })}
              />
            </label>
          </div>
          <label className="field">
            <span className="field__label">Причина переноса</span>
            <input
              type="text"
              value={form.reason}
              placeholder="производственная необходимость"
              onChange={(event) => onChange({ reason: event.target.value })}
            />
          </label>
        </div>
      )}

      {missing.length > 0 && (
        <p className="hint hint--warn">Заполните: {missing.join(', ')}.</p>
      )}
    </>
  );
}
