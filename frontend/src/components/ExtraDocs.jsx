export default function ExtraDocs({ form, onChange, spec }) {
  const extras = spec?.extras || [];
  if (extras.length === 0) return null;

  function toggleExtra(key, checked) {
    onChange({ extraChecks: { ...form.extraChecks, [key]: checked } });
  }

  return (
    <fieldset className="checks">
      <legend>Дополнительно</legend>
      {extras.map((extra) => (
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
  );
}
