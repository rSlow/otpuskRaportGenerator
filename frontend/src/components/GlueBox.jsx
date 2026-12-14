import { formatDateRu } from '../utils';

export default function GlueBox({ form, onChange, calc, calcError, calcLoading }) {
  return (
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
  );
}
