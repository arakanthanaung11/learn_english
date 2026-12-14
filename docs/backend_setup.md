# Backend Setup — English Learning Platform

> Day 4 — Django Project Initialization & Backend Foundation.
> Design basis: [architecture.md](architecture.md),
> [architecture_decisions.md](architecture_decisions.md),
> [technology_stack.md](technology_stack.md),
> [project_structure.md](project_structure.md),
> [database_mvp_scope.md](database_mvp_scope.md),
> [django_model_guidelines.md](django_model_guidelines.md).
> Status: [backend_foundation_status.md](backend_foundation_status.md).

## 1. Requirements

- Python 3.12 (developed/verified on 3.12.3)
- PostgreSQL 15+ for normal development (primary database, Day 2/Day 3)
- pip + venv (standard library)

## 2. Virtual environment and dependencies

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements/development.txt
```

Requirement files (all versions pinned):

| File | Contents |
|---|---|
| `requirements/base.txt` | Django 5.2 LTS, DRF, psycopg[binary], django-environ, django-cors-headers, drf-spectacular |
| `requirements/development.txt` | base + pytest, pytest-django, coverage |
| `requirements/production.txt` | base + gunicorn (Day 2 deployment design; not deployed yet) |

`djangorestframework-simplejwt` is intentionally **not** installed yet:
JWT authentication is a later day (Day 2 ADR: ~15-minute access token +
rotating refresh). Until then DRF uses `SessionAuthentication`, and the
default permission is `IsAuthenticated` so future protected endpoints
are never anonymous by default.

## 3. Environment configuration

```bash
cp .env.example .env
```

Edit `backend/.env` (gitignored; never commit it, never put real
production credentials in it):

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required. The `.env.example` value is a development-only placeholder — replace it even locally. |
| `DJANGO_DEBUG` | `True` locally; production settings force `False`. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated. Local default includes `localhost,127.0.0.1,10.0.2.2`. |
| `DB_ENGINE` | `postgres` (default, primary) or `sqlite` (explicit development/test override only; production rejects it). |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL connection. |
| `CORS_ALLOWED_ORIGINS` | Explicit web origins. Wildcard is rejected in production. |
| `CSRF_TRUSTED_ORIGINS` | Explicit trusted origins (production). |
| `API_DOCS_ENABLED` | Schema/Swagger/ReDoc. Default on in development, off in production. |
| `LOG_LEVEL` | Console log level. |

Settings modules:

- `config.settings.development` — default for `manage.py`; safe local
  defaults, fails fast if `DJANGO_SECRET_KEY` is unset.
- `config.settings.production` — `DEBUG=False` enforced, HTTPS/secure
  cookie/HSTS settings, strict hosts, fail-fast on missing
  `DJANGO_SECRET_KEY`/`DJANGO_ALLOWED_HOSTS`/`DB_*`, rejects SQLite and
  wildcard CORS. WSGI/ASGI default to production settings.

## 4. PostgreSQL setup

PostgreSQL is the intended primary database. It was **not available in
the Day 4 build environment**, so the live connection is unverified
there; configuration is implemented and tests ran on the explicit
SQLite override (see foundation status doc). On a developer machine,
either install PostgreSQL locally or run it with Docker:

```bash
# Option A: Docker (developer machine)
docker run --name english-learning-db \
  -e POSTGRES_DB=english_learning_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=replace-with-local-password \
  -p 5432:5432 -d postgres:16

# Option B: local PostgreSQL
createdb english_learning_db
```

Then set matching `DB_*` values in `backend/.env` and run:

```bash
python manage.py migrate
python manage.py createsuperuser
```

Day 4 creates no product models; migrations applied are Django
contrib only (auth, sessions, admin, contenttypes).

### SQLite override (tests only)

For isolated tests on a machine without PostgreSQL:

```bash
DB_ENGINE=sqlite python manage.py test
```

This does not change the architecture: PostgreSQL remains primary, and
production settings refuse to start with SQLite.

## 5. Running the development server

```bash
python manage.py check
python manage.py runserver 127.0.0.1:8000
```

Endpoints:

| URL | Purpose |
|---|---|
| `GET /api/v1/health/` | `{"status": "ok", "service": "english-learning-api"}` |
| `GET /api/v1/ready/` | Database readiness; safe generic 503 on failure |
| `/api/schema/` | OpenAPI schema (drf-spectacular) |
| `/api/docs/` | Swagger UI |
| `/api/redoc/` | ReDoc |
| `/admin/` | Django Admin ("English Learning Platform Admin") |

Verify:

```bash
curl http://127.0.0.1:8000/api/v1/health/
curl http://127.0.0.1:8000/api/v1/ready/
```

## 6. Flutter client networking (development)

The Django dev server binds `127.0.0.1:8000` on the host machine.

- **Android Emulator:** the host machine is reachable at `10.0.2.2`, so
  the Flutter API base URL is `http://10.0.2.2:8000/api/v1/`.
  `10.0.2.2` is already in the development `ALLOWED_HOSTS` default.
- **iOS Simulator:** shares the host network; use
  `http://127.0.0.1:8000/api/v1/`.
- **Physical Android device:** use the development machine's LAN IP
  (for example `http://192.168.1.20:8000/api/v1/` — your IP will
  differ; never hardcode it in the repo). Start Django with
  `python manage.py runserver 0.0.0.0:8000` and add the LAN IP to
  `DJANGO_ALLOWED_HOSTS` in `backend/.env`. Use this only on a trusted
  local network and only for development.

CORS note: native mobile apps are not bound by browser CORS, but
`CORS_ALLOWED_ORIGINS` is still configured explicitly for web clients;
production never allows all origins.

## 7. Tests

```bash
DB_ENGINE=sqlite python manage.py test
DB_ENGINE=sqlite python -m pytest -q
```

(With PostgreSQL running, the `DB_ENGINE=sqlite` override can be
omitted.) Production posture check:

```bash
DJANGO_SETTINGS_MODULE=config.settings.production \
DJANGO_SECRET_KEY=<long-random-value> \
DJANGO_ALLOWED_HOSTS=api.example.com \
DB_NAME=english_learning_db DB_USER=postgres \
DB_PASSWORD=<value> DB_HOST=127.0.0.1 \
python manage.py check --deploy
```

## 8. Troubleshooting

- **`DJANGO_SECRET_KEY is not set`** — copy `.env.example` to `.env` or
  export the variable. There is deliberately no hardcoded fallback.
- **`connection refused` / readiness 503** — PostgreSQL is not running
  or `DB_*` values do not match. Start PostgreSQL (section 4) or use
  the SQLite override for tests.
- **`DisallowedHost`** — add the host/IP you are connecting through to
  `DJANGO_ALLOWED_HOSTS` in `.env` (emulator: `10.0.2.2`; physical
  device: your LAN IP).
- **Schema/docs URLs 404** — `API_DOCS_ENABLED` is off (production
  default). Enable it explicitly in development if needed.
- **Admin login page but no user** — run migrations, then
  `python manage.py createsuperuser`.
- **Port already in use** — stop the other process or run on another
  port and update the client base URL accordingly.
