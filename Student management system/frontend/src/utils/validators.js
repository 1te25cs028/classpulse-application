const emailPattern = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const namePattern = /^[A-Za-z .'-]{1,50}$/;

export function validateStudent(values) {
  const errors = {};
  if (!values.roll_number || !/^[A-Z0-9]{6,15}$/.test(values.roll_number)) {
    errors.roll_number = "Roll number must be 6-15 characters (A-Z, 0-9)";
  }
  for (const key of ["first_name", "last_name"]) {
    if (!namePattern.test(values[key] || "")) errors[key] = "Enter a valid name";
  }
  if (!emailPattern.test(values.email || "") || values.email.length > 120) {
    errors.email = "Enter a valid email address";
  }
  const birth = new Date(`${values.dob}T00:00:00`);
  const age = new Date().getFullYear() - birth.getFullYear() -
    (new Date().toISOString().slice(5, 10) < values.dob?.slice(5, 10) ? 1 : 0);
  if (!values.dob || Number.isNaN(birth.getTime()) || age < 16 || age > 60) {
    errors.dob = "Date of birth must give an age between 16 and 60";
  }
  if (!["male", "female", "other"].includes(values.gender)) errors.gender = "Select a gender";
  if (values.phone && !/^[6-9]\d{9}$/.test(values.phone)) errors.phone = "Enter a 10-digit mobile number";
  if ((values.address || "").length > 255) errors.address = "Address is too long";
  if (!values.department_id) errors.department_id = "Select a department";
  if (!Number.isInteger(Number(values.semester)) || Number(values.semester) < 1 || Number(values.semester) > 8) {
    errors.semester = "Semester must be between 1 and 8";
  }
  const year = Number(values.admission_year);
  if (!Number.isInteger(year) || year < 2000 || year > new Date().getFullYear()) {
    errors.admission_year = "Enter a valid admission year";
  }
  return errors;
}

export function validateCourse(values) {
  const errors = {};
  if (!/^[A-Za-z]{2,4}\d{3}$/.test(values.code || "")) errors.code = "Code looks like CS301";
  if ((values.title || "").length < 3 || values.title.length > 100) errors.title = "Title must be 3-100 characters";
  if (!Number.isInteger(Number(values.credits)) || Number(values.credits) < 1 || Number(values.credits) > 6) {
    errors.credits = "Credits must be between 1 and 6";
  }
  if (!values.department_id) errors.department_id = "Select a department";
  if (!Number.isInteger(Number(values.semester)) || Number(values.semester) < 1 || Number(values.semester) > 8) {
    errors.semester = "Semester must be between 1 and 8";
  }
  return errors;
}
