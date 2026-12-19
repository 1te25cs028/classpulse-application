import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { getErrorMessage, getFieldErrors } from "../api/client";
import FormField from "../components/FormField";
import { useToast } from "../context/ToastContext";
import { validateCourse } from "../utils/validators";

const initial = { code: "", title: "", credits: "", department_id: "", semester: "", description: "" };

export default function CourseFormPage() {
  const { id } = useParams();
  const editing = Boolean(id);
  const [values, setValues] = useState(initial);
  const [departments, setDepartments] = useState([]);
  const [errors, setErrors] = useState({});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(editing);
  const [saving, setSaving] = useState(false);
  const navigate = useNavigate();
  const toast = useToast();

  useEffect(() => {
    let active = true;
    api.departments().then(({ data }) => { if (active) setDepartments(data.data); })
      .catch((requestError) => { if (active) setError(getErrorMessage(requestError)); });
    if (editing) api.course(id).then(({ data }) => {
      const course = data.data;
      if (active) setValues({
        code: course.code, title: course.title, credits: String(course.credits),
        department_id: String(course.department.id), semester: String(course.semester),
        description: course.description || "",
      });
    }).catch((requestError) => { if (active) setError(getErrorMessage(requestError)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [editing, id]);

  function change(event) {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    if (errors[name]) setErrors((current) => ({ ...current, [name]: "" }));
  }

  async function submit(event) {
    event.preventDefault();
    const nextErrors = validateCourse(values);
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length) return;
    const payload = {
      ...values, code: values.code.toUpperCase(), credits: Number(values.credits),
      department_id: Number(values.department_id), semester: Number(values.semester),
      description: values.description || null,
    };
    if (editing) delete payload.code;
    setSaving(true);
    setError("");
    try {
      if (editing) await api.updateCourse(id, payload);
      else await api.createCourse(payload);
      toast(editing ? "Course updated" : "Course created");
      navigate(editing ? `/courses/${id}` : "/courses");
    } catch (requestError) {
      setError(getErrorMessage(requestError));
      setErrors((current) => ({ ...current, ...getFieldErrors(requestError) }));
    } finally { setSaving(false); }
  }

  if (loading) return <p className="loading-state">Loading course…</p>;
  return (
    <>
      <div className="page-heading"><div><p className="eyebrow">COURSE CATALOG</p><h1>{editing ? "Edit course" : "Add a course"}</h1></div><Link className="button button--outline" to="/courses">Cancel</Link></div>
      <form className="panel form-panel" onSubmit={submit} noValidate>
        <div className="form-grid">
          <FormField label="Course code" name="code" value={values.code} onChange={change} error={errors.code} required readOnly={editing} />
          <FormField label="Title" name="title" value={values.title} onChange={change} error={errors.title} required />
          <FormField label="Department" name="department_id" value={values.department_id} onChange={change} error={errors.department_id} required options={departments.map((item) => ({ value: item.id, label: `${item.code} — ${item.name}` }))} />
          <FormField label="Semester" name="semester" value={values.semester} onChange={change} error={errors.semester} required options={Array.from({ length: 8 }, (_, index) => ({ value: index + 1, label: `Semester ${index + 1}` }))} />
          <FormField label="Credits" name="credits" type="number" value={values.credits} onChange={change} error={errors.credits} required min="1" max="6" />
          <label className="field field--full" htmlFor="course-description"><span>Description</span><textarea id="course-description" name="description" rows="4" maxLength="500" value={values.description} onChange={change} /></label>
        </div>
        {error && <p className="error-banner" role="alert">{error}</p>}
        <div className="form-actions"><button className="button button--primary" disabled={saving}>{saving ? "Saving…" : editing ? "Save changes" : "Create course"}</button></div>
      </form>
    </>
  );
}
