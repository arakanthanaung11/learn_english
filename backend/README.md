# English Learning Platform — Backend

Django + Django REST Framework backend (modular monolith, Day 2
architecture). Day 4 delivers the foundation only: modular settings,
environment configuration, PostgreSQL configuration, DRF defaults,
`apps.core` with health/readiness endpoints, OpenAPI docs, CORS,
logging, and tests. No product features yet.

## Quickstart

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/development.txt
cp .env.example .env        # edit values; never commit .env
python manage.py check
python manage.py migrate    # requires PostgreSQL running (see docs)
python manage.py runserver 127.0.0.1:8000
curl http://127.0.0.1:8000/api/v1/health/
```

Full instructions: [../docs/backend_setup.md](../docs/backend_setup.md).
Foundation status: [../docs/backend_foundation_status.md](../docs/backend_foundation_status.md).

## Layout

- `config/` — project configuration; settings split into
  `settings/base.py`, `settings/development.py`, `settings/production.py`
- `apps/core/` — shared foundation app (health/ready, error envelope,
  permission conventions). Future apps (accounts, courses, …) are added
  per the Day 2 plan; do not create empty apps ahead of need.
- `requirements/` — `base.txt`, `development.txt`, `production.txt`
  (pinned versions)

## Key rules

- Secrets come from environment variables only; `.env` is gitignored.
- PostgreSQL is the primary database. `DB_ENGINE=sqlite` is an explicit
  development/test override only; production settings reject it.
- API prefix is `/api/v1/`; protected endpoints default to
  `IsAuthenticated`. JWT auth is planned (Day 2 ADR) but not yet
  implemented.
- **BR-ADS-01: the HomeScreen never displays advertisements.**
