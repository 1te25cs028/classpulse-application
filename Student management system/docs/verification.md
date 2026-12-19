# Verification status

## Backend

The 34 backend tests use Flask's test client and an in-memory SQLite database.
They cover authentication, role authorization, student records, courses,
enrollment, attendance upserts and future-date rejection, marks validation,
and grade boundaries.

Run from `backend/`:

```powershell
python -m pytest -q
```

## Frontend

The frontend includes ESLint and Vite scripts:

```powershell
npm run lint
npm run build
```

Those commands require Node.js and npm. They could not be run in the current
workspace because neither executable is installed.

## Manual acceptance

After both servers are running, walk through the authentication, student
management, course/enrollment, attendance, marks, and student portal checks in
the upstream [testing-and-acceptance guide](https://github.com/AjayKamath10/ai-assisted-dev-lab/blob/main/Student%20management%20system/testing-and-acceptance.md).
Visual screenshots are intentionally not claimed as captured artifacts.
