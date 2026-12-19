# Student Management System Build Plan

## Overview

Build the student management application described in the supplied GitHub
specifications. The frontend is React with plain CSS, the API is Flask, and
SQLite stores application data. The implementation will follow the published
API, validation, authorization, and database rules rather than add unrequested
features.

## Source of truth and scope

Source: `AjayKamath10/ai-assisted-dev-lab`, `Student management system/`,
branch `main`. Specifications were read from the repository before coding.
`ui-ux-spec.md` is referenced by the requirements but is absent from the
published directory; use the frontend guidelines and API shapes for page
structure.

- **Must:** FR-AUTH-01..05; FR-STU-01..03, 06..08; FR-CRS-01..04;
  FR-ENR-01..03; FR-PRT-01, 02, 05; FR-DSH-01.
- **Should:** FR-AUTH-06; FR-STU-04; FR-CRS-05; FR-ENR-04; FR-ATT-01..04;
  FR-MRK-01..04; FR-PRT-03..04; FR-DSH-03.
- **Could / defer:** FR-STU-05 and FR-STU-09, FR-DSH-02, and stretch goals.
  The specs' core Must and Should requirements take priority.

## Technical decisions

- Place the app in `Student management system/` so it does not overwrite the
  existing ClassPulse project or dirty root README and requirements.
- Use the exact specified stack: Flask + Flask-SQLAlchemy + Flask-JWT-Extended
  + Marshmallow + SQLite for backend; React/Vite + React Router + Axios + plain
  CSS for frontend.
- Follow `backend-guidelines.md`, `frontend-guidelines.md`, and `api-spec.md`.
- Create one backend seed command and use the exact documented demo credentials.
- Keep secrets in environment configuration; commit only `.env.example`.
- No Node.js is installed in the current environment. Validate the frontend
  when an appropriate Node/npm runtime is available.

## Milestones

### M0 — Walking skeleton
- [x] Create project structure, configuration, health endpoint, and API-connected
  frontend entry.
- [x] Verify `GET /api/v1/health` returns the documented JSON and frontend uses
  the configured API URL.
- Expected files: `backend/app/`, `backend/run.py`, `frontend/`, environment
  examples, `.gitignore`.
- Acceptance: setup guide Milestone 0 checks.

### M1 — Data model and seed
- [x] Implement schema, constraints, relationships, and deterministic demo seed.
- [x] Verify seed creates departments, users, students, courses, enrollments,
  attendance, and marks.
- Expected files: `backend/app/models/`, `backend/seed.py`.
- Acceptance: database schema and seed requirements.

### M2 — Authentication and authorization
- [x] Implement login, session restore, password change, role guards, and React
  protected routes.
- [x] Verify invalid credentials, API role separation, and self-service
  ownership.
- [ ] Exercise browser token persistence, expiry redirect, and browser-back
  behavior; frontend runtime is not installed here.
- Expected files: backend auth/security/routes and frontend API/context/routes.
- Acceptance: FR-AUTH-01..06.

### M3 — Student administration
- [x] Implement validated student create/list/search/filter/detail/edit and
  deactivate/reactivate operations with pagination.
- [x] Add matching admin pages and one-time temporary-password display.
- [x] Verify duplicate, validation, pagination, search, and status cases.
- Expected files: backend student model/service/schema/routes/tests and frontend
  student API/pages.
- Acceptance: FR-STU-01..08.

### M4 — Courses and enrollment
- [x] Implement course CRUD and enrollment/unenrollment with integrity checks.
- [x] Add course list/detail/form and enrollment actions.
- [x] Verify duplicate code/enrollment, inactive-student, delete-protection,
  and cascade behavior.
- Expected files: backend course/enrollment code and frontend course pages.
- Acceptance: FR-CRS-01..05 and FR-ENR-01..04.

### M5 — Attendance and marks
- [x] Implement attendance roster/upsert/summary and marks bulk upsert/grade
  computation.
- [x] Add admin entry pages and student summaries.
- [x] Verify future dates, all-or-nothing validation, upserts, empty summaries,
  and grade boundaries.
- Expected files: backend attendance/marks code and frontend pages.
- Acceptance: FR-ATT-01..04, FR-MRK-01..04.

### M6 — Dashboard and student portal
- [x] Implement dashboard aggregates and own-profile/course/attendance/marks
  views.
- [x] Verify student endpoints derive identity only from the JWT.
- Expected files: backend dashboard and `/me` routes/services; frontend portal
  and dashboard pages.
- Acceptance: FR-DSH-01, FR-DSH-03, FR-PRT-01..05.

### M7 — Verification and documentation
- [x] Run backend test suite, verify API behavior, and fix failures caused by
  implementation.
- [x] Document setup, credentials, commands, and known validation limitations.
- [ ] Run frontend lint/build if Node/npm becomes available.
- Expected files: backend tests, project README, setup and test notes.
- Acceptance: at least 15 pytest tests; frontend build and lint when toolchain is
  available.

## Risks and unknowns

- The referenced UI/UX document is absent. Keep pages aligned with the supplied
  route/API contracts and avoid claiming unprovided design details.
- Node.js/npm is unavailable in this environment; frontend compilation cannot
  be asserted until a runtime is installed.
- Python 3.14 may expose dependency compatibility issues; test the requested
  backend dependencies before writing them into the requirements.
- Seeded credentials are demo-only and must not be presented as production
  credentials.

## Progress log

- Read requirements, API, database, backend, frontend, setup, testing, and AI
  workflow documents from the specified GitHub repository before coding.
- Confirmed `ui-ux-spec.md` is not present; Python 3.14 is available and Node.js
  is not.
- Implemented the specified Must/Should API flows and corresponding React
  pages; added a deterministic seed and 34 backend tests.
- Verified seeded data counts and live API health, admin login, and student
  search. Frontend lint/build and browser screenshots remain unverified because
  Node.js/npm are unavailable in this workspace.
