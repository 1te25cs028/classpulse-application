export default function FormField({
  label, name, value, onChange, error, type = "text", required = false,
  readOnly = false, options, placeholder, ...props
}) {
  const id = `field-${name}`;
  const common = {
    id, name, value: value ?? "", onChange, required, readOnly,
    "aria-invalid": Boolean(error),
    "aria-describedby": error ? `${id}-error` : undefined,
    ...props,
  };
  return (
    <label className="field" htmlFor={id}>
      <span>{label}{required && <span className="required-mark"> *</span>}</span>
      {options ? (
        <select {...common}>
          <option value="">Select…</option>
          {options.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
        </select>
      ) : <input {...common} type={type} placeholder={placeholder} />}
      {error && <small id={`${id}-error`} className="field-error">{error}</small>}
    </label>
  );
}
