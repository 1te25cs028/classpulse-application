import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage, getFieldErrors } from "../api/client";
import FormField from "../components/FormField";
import { useToast } from "../context/ToastContext";
import { validateStudent } from "../utils/validators";

const emptyValues = {
  roll_number: "", first_name: "", last_name: "", email: "", dob: "",
  gender: "", phone: "", address: "", department_id: "", semester: "",
  admission_year: "",
};

export default function StudentFormPage() {
  const { id } = useParams();
  const editing = Boolean(id);
  const navigate = useNavigate();
  const toast = useToast();
  const [values, setValues] = useState(emptyValues);
  const [departments, setDepartments] = useState([]);
  const [errors, setErrors] = useState({});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(editing);
  const [saving, setSaving] = useState(false);
  const [credentials, setCredentials] = useState("");

  useEffect(() => {
    let active = true;
    api.departments().then(({ data }) => { if (active) setDepartments(data.data); })
      .catch((requestError) => { if (active) setError(getErrorMessage(requestError)); });
    if (editing) {
      api.student(id).then(({ data }) => {
        if (!active) return;
        const student = data.data;
        setValues({
          roll_number: student.roll_number, first_name: student.first_name,
          last_name: student.last_name, email: student.email, dob: student.dob,
          gender: student.gender, phone: student.phone || "", address: student.address || "",
          department_id: String(student.department.id), semester: String(student.semester),
          admission_year: String(student.admission_year),
        });
      }).catch((requestError) => { if (active) setError(getErrorMessage(requestError)); })
        .finally(() => { if (active) setLoading(false); });
    }
    return () => { active = false; };
  }, [editing, id]);

  function change(event) {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    if (errors[name]) setErrors((current) => ({ ...current, [name]: "" }));
  }

  async function submit(event) {
    event.preventDefault();
    const nextErrors = validateStudent(values);
    setErrors(nextErrors);
    setError("");
    if (Object.keys(nextErrors).length) return;
    const payload = {
      ...values, email: values.email.trim().toLowerCase(),
      department_id: Number(values.department_id), semester: Number(values.semester),
      admission_year: Number(values.admission_year),
      phone: values.phone || null, address: values.address || null,
    };
    if (editing) delete payload.roll_number;
    setSaving(true);
    try {
      if (editing) {
        await api.updateStudent(id, payload);
        toast("Student record updated");
        navigate(`/students/${id}`);
      } else {
        const { data } = await api.createStudent(payload);
        setCredentials(data.data.temp_password);
        toast("Student account created");
      }
    } catch (requestError) {
      setError(getErrorMessage(requestError));
      setErrors((current) => ({ ...current, ...getFieldErrors(requestError) }));
    } finally {
      setSaving(false);
    }
  }

  async function copyPassword() {
    try {
      await navigator.clipboard.writeText(credentials);
      toast("Temporary password copied");
    } catch {
      setError("Clipboard access is unavailable. Select and copy the password manually.");
    }
  }

  if (loading) return <p className="loading-state">Loading student…</p>;
  if (credentials) return (
    <section className="panel credential-panel">
      <p className="eyebrow">ACCOUNT CREATED</p><h1>Student added successfully</h1>
      <p>Share this temporary password with the student. <strong>Shown only once.</strong></p>
      <div className="credential-box"><code>{credentials}</code><button className="button button--outline" onClick={copyPassword}>Copy password</button></div>
      {error && <p className="error-banner" role="alert">{error}</p>}
      <Link className="button button--primary" to="/students">Back to students</Link>
    </section>
  );

  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">STUDENT RECORD</p><h1>{editing ? "Edit student" : "Add a student"}</h1><p className="muted">{editing ? "Update profile and academic details." : "Create the student profile and login account."}</p></div><Link className="button button--outline" to="/students">Cancel</Link></div>
      <form className="panel form-panel" onSubmit={submit} noValidate>
        <h2>Personal information</h2>
        <div className="form-grid">
          <FormField label="Roll number" name="roll_number" value={values.roll_number} onChange={change} error={errors.roll_number} required readOnly={editing} />
          <FormField label="Email" name="email" type="email" value={values.email} onChange={change} error={errors.email} required />
          <FormField label="First name" name="first_name" value={values.first_name} onChange={change} error={errors.first_name} required />
          <FormField label="Last name" name="last_name" value={values.last_name} onChange={change} error={errors.last_name} required />
          <FormField label="Date of birth" name="dob" type="date" value={values.dob} onChange={change} error={errors.dob} required />
          <FormField label="Gender" name="gender" value={values.gender} onChange={change} error={errors.gender} required options={["male", "female", "other"].map((item) => ({ value: item, label: item[0].toUpperCase() + item.slice(1) }))} />
          <FormField label="Phone" name="phone" type="tel" value={values.phone} onChange={change} error={errors.phone} />
          <FormField label="Address" name="address" value={values.address} onChange={change} error={errors.address} />
        </div>
        <h2 className="form-section-title">Academic information</h2>
        <div className="form-grid">
          <FormField label="Department" name="department_id" value={values.department_id} onChange={change} error={errors.department_id} required options={departments.map((dept) => ({ value: dept.id, label: `${dept.code} — ${dept.name}` }))} />
          <FormField label="Semester" name="semester" value={values.semester} onChange={change} error={errors.semester} required options={Array.from({ length: 8 }, (_, index) => ({ value: index + 1, label: `Semester ${index + 1}` }))} />
          <FormField label="Admission year" name="admission_year" type="number" value={values.admission_year} onChange={change} error={errors.admission_year} required min="2000" max={new Date().getFullYear()} />
        </div>
        {error && <p className="error-banner" role="alert">{error}</p>}
        <div className="form-actions"><button className="button button--primary" disabled={saving}>{saving ? "Saving…" : editing ? "Save changes" : "Create student"}</button></div>
      </form>
    </>
  );
}
