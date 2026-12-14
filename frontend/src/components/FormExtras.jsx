export default function FormExtras({ form, onChange, spec, showRoadDays }) {
  function toggleExtra(key, checked) {
    onChange({ extraChecks: { ...form.extraChecks, [key]: checked } });
  }

  const hasExtras = showRoadDays || (spec?.extras?.length ?? 0) > 0;

  return (
    <>
      {hasExtras && (
        <fieldset className="checks">
          <legend>Дополнительно</legend>
          {showRoadDays && (
            <>
              <label className="check">
                <input
                  type="checkbox"
                  checked={form.roadDays}
                  onChange={(event) =>
                    onChange({
                      roadDays: event.target.checked,
                      roadDaysCount: event.target.checked
                        ? form.roadDaysCount
                        : '',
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
                    onChange={(event) =>
                      onChange({ roadDaysCount: event.target.value })
                    }
                  />
                </label>
              )}
            </>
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
    </>
  );
}
