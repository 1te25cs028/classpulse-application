# Project instructions

The GitHub specifications are the source of truth. See
[`docs/source-specifications.md`](docs/source-specifications.md) before changing
requirements or API behavior.

- Use React 18 JavaScript, Vite, React Router, Axios, and plain CSS in
  `frontend/`. Do not add a UI framework.
- Use Flask, SQLAlchemy, SQLite, JWT, Marshmallow, and Flask-CORS in `backend/`.
- Keep API JSON keys in `snake_case`; use the success/error envelopes and
  endpoint contracts documented in the source specs.
- Enforce authentication, role checks, validation, and business rules on the
  backend. Do not rely on hidden UI controls.
- Hash passwords. Never commit `.env`, database files, tokens, or real student
  data. Use ORM queries rather than string-built SQL.
- Keep each change focused; add a test for changed behavior and run
  `cd backend; python -m pytest -q`.
- Run `npm run lint` and `npm run build` in `frontend/` when Node.js is
  available.
