# Student Management System

A local student information app built to the supplied project specification:
React/Vite frontend, Flask REST API, SQLite storage, JWT authentication, and
role-based access for administrators and students.

## Features

- Admin and student login, session restore, logout, role-based routes, and
  password changes.
- Student create/list/search/filter/detail/edit/deactivate/reactivate, with
  server pagination and one-time temporary passwords.
- Course management, enrollment and unenrollment, with duplicate and deletion
  safeguards.
- Bulk course attendance and marks entry, attendance summaries, computed course
  percentages and grades.
- Admin dashboard and read-only student portal.
- Marshmallow backend validation, ORM/database constraints, hashed passwords,
  CORS restricted to the configured frontend origin, and pytest coverage.

## Requirements

- Python 3.11 or newer
- Node.js 20 or newer and npm
- Windows PowerShell examples below; equivalent commands work in other shells.

## Start the backend

From this directory:

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Generate two different values and replace both placeholders in .env:
python -c "import secrets; print(secrets.token_hex(32))"
python seed.py
python run.py
```

The API listens on <http://127.0.0.1:5000>. Verify the public walking-skeleton
route at <http://127.0.0.1:5000/api/v1/health>.

`seed.py` resets the development SQLite database and creates demo data. The
seeded credentials are only for local development:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@sms.test` | `Admin@123` |
| Student | `asha.rao@sms.test` | `Student@123` |

Never use these credentials for a real deployment.

## Start the frontend

In a second terminal, from this directory:

```powershell
Set-Location frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open <http://localhost:5173>. `VITE_API_URL` defaults to
`http://localhost:5000/api/v1`.

## Tests and checks

From `backend/`:

```powershell
python -m pytest -q
```

From `frontend/`:

```powershell
npm run lint
npm run build
```

## Project structure

```text
Student management system/
  AGENTS.md
  plan.md
  backend/
    app/                 Flask factory, models, validation, services, routes
    tests/               pytest API and domain tests
    run.py
    seed.py
  frontend/
    src/                 React routes, pages, API client, contexts and CSS
    package.json
  docs/                  source links and verification notes
```

## Screenshots and known limits

Screenshots are not included yet: the current implementation environment does
not have Node.js/npm, so the React app could not be built and captured here.
The source specifications' visual `ui-ux-spec.md` was also absent from the
provided GitHub folder; the interface follows its available frontend guidelines
and API contract instead. The app is for local development only and has no
deployment configuration.

## Source references

The implementation was grounded in the upstream [student-management-system
specifications](https://github.com/AjayKamath10/ai-assisted-dev-lab/tree/main/Student%20management%20system).
See [docs/source-specifications.md](docs/source-specifications.md) and
[plan.md](plan.md) for the read source list, scope and progress notes.
