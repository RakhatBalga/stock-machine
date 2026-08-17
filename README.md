# INSIDER//WATCH

Explainable insider-activity research built on public SEC EDGAR Form 4 and XBRL data.

## Stack

- Frontend: Next.js 16, TypeScript, Tailwind CSS, shadcn/ui conventions, Recharts, FSD
- Backend: Python 3.12, FastAPI, Clean Architecture
- Data: PostgreSQL, SQLAlchemy 2, Alembic
- Jobs: Celery and Redis
- ML/data: pandas and scikit-learn; heuristic rules remain primary until a model is validated
- Auth: Keycloak-compatible OAuth 2.0 / OIDC
- Quality: pytest, Ruff, Playwright, GitHub Actions
- Operations: Docker Compose, Caddy, Sentry, structured JSON logs

## Architecture

Frontend dependencies point inward: `routes → widgets → features → entities → shared`.
The FSD page layer is named `routes` because Next.js reserves every `pages` directory for its router.

Backend dependencies point inward: `presentation → application → domain`; SEC, PostgreSQL,
OIDC and ML implementations live under `infrastructure` and implement application ports.

## Local development

1. Copy `backend/.env.example` to `backend/.env` and replace `SEC_USER_AGENT` with a real contact email. SEC requests should identify the application owner.
2. Start the API:

   ```bash
   cd backend
   python3.12 -m venv .venv
   .venv/bin/pip install -e '.[dev]'
   .venv/bin/uvicorn app.main:app --reload
   ```

3. Start the frontend in another terminal:

   ```bash
   cp .env.example .env.local
   npm install
   npm run dev
   ```

Open `http://localhost:3000`. API docs are at `http://localhost:8000/docs`.

## Docker

```bash
SEC_USER_AGENT='INSIDER-WATCH your-real-email@example.com' docker compose up --build
```

Add `--profile auth` to start the local Keycloak container. The default Caddy config serves the app on `http://localhost` and proxies `/api/*` to FastAPI.

## Checks

```bash
npm run lint && npm run build
npm run test:e2e
cd backend && .venv/bin/ruff check app tests && .venv/bin/pytest
```

Current MVP signal rules are transparent and tested. They are filing-pattern labels, not claims about intent and not investment recommendations.
