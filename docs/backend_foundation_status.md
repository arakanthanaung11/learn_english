# Backend Foundation Status — Day 4

> Day 4 — Django Project Initialization & Backend Foundation.
> Setup guide: [backend_setup.md](backend_setup.md).
> **Completion status: COMPLETE** (with the PostgreSQL environment
> limitation recorded below — configuration implemented, live
> PostgreSQL connection not verified in the build environment).

## Implemented features

- Django 5.2 LTS project `config` in `backend/` (monorepo layout per
  Day 2), Python 3.12, virtual environment at `backend/.venv`
  (gitignored).
- Modular settings: `config/settings/base.py`,
  `development.py`, `production.py`; environment-driven via
  django-environ (`backend/.env`, never committed; `.env.example`
  provided with placeholders only).
- PostgreSQL configuration from `DB_*` environment variables
  (psycopg). Explicit `DB_ENGINE=sqlite` override for isolated
  development/tests only; production settings reject SQLite.
- Django REST Framework: `/api/v1/` prefix, URL-path versioning
  (`v1`), `IsAuthenticated` default permission, session authentication
  only for now (JWT planned, not implemented), page-number pagination
  (20/page; keyset override noted for high-volume lists), anon/user
  throttling, shared error envelope
  `{"error": {"code", "message", "details"}}`.
- `apps.core` foundation app (no models, no business logic):
  health/readiness views, URL config, permission conventions
  (`IsAdminRole`, `IsTeacherOrAdminRole` placeholders), exception
  handler, tests.
- `GET /api/v1/health/` → `200 {"status": "ok", "service":
  "english-learning-api"}`; `GET /api/v1/ready/` → database check,
  `200` ready / safe generic `503` (no internal details exposed).
- OpenAPI via drf-spectacular: `/api/schema/`, `/api/docs/` (Swagger),
  `/api/redoc/`; gated by `API_DOCS_ENABLED` (on in development, off
  in production unless explicitly enabled).
- Django Admin at `/admin/` with "English Learning Platform Admin"
  branding; superuser creation verified (see below).
- CORS via django-cors-headers with explicit env origins; wildcard
  rejected in production. Emulator (`10.0.2.2:8000`), iOS simulator
  (`127.0.0.1:8000`), and physical-device (LAN IP) networking
  documented in [backend_setup.md](backend_setup.md).
- Structured console logging (app/django/error loggers); database
  query logging suppressed to WARNING so parameter values do not leak
  into logs. Passwords, tokens, secrets, and payment credentials are
  never logged.
- Security baseline: env secret key with fail-fast validation,
  DEBUG/ALLOWED_HOSTS from environment, CSRF configuration, production
  HTTPS redirect, secure cookies, HSTS, content-type nosniff, referrer
  policy, `X-Frame-Options: DENY`. This is a baseline, not a claim of
  complete security.
- i18n: English + Myanmar in `LANGUAGES`, UTC timezone, `USE_TZ`.

## Files created

Backend (26 files): `manage.py`, `pytest.ini`, `.env.example`,
`.gitignore`, `README.md`, `locale/.gitkeep`,
`config/{__init__,urls,wsgi,asgi}.py`,
`config/settings/{__init__,base,development,production}.py`,
`apps/__init__.py`,
`apps/core/{__init__,apps,urls,views,permissions,exceptions}.py`,
`apps/core/tests/{__init__,test_health,test_config}.py`,
`requirements/{base,development,production}.txt`.

Docs (2 files): `docs/backend_setup.md`,
`docs/backend_foundation_status.md` (this file).

No Day 1–Day 3 document was modified. No product models, migrations,
or future-feature apps were created (`apps.core` has no models and no
migrations package).

## Dependencies installed (backend/.venv, pinned in requirements)

| Package | Version | Where |
|---|---|---|
| Django | 5.2.20 | base |
| djangorestframework | 3.18.3 | base |
| psycopg[binary] | 3.3.10 | base |
| django-environ | 0.14.0 | base |
| django-cors-headers | 4.9.0 | base |
| drf-spectacular | 0.30.0 | base |
| gunicorn | 27.0.1 | production |
| pytest | 9.2.0 | development |
| pytest-django | 4.14.0 | development |
| coverage | 7.18.0 | development |

`djangorestframework-simplejwt` deliberately not installed yet (JWT
auth is a later day).

## Commands executed and results

Environment: Python 3.12.3, no PostgreSQL/psql/docker available;
tests therefore used the explicit `DB_ENGINE=sqlite` override with a
test-only secret key supplied via environment.

| Command | Result |
|---|---|
| `python3 -m venv backend/.venv` + `pip install …` | Installed versions above |
| `manage.py check` (development) | No issues |
| `manage.py test` | **14 tests, OK** (health, readiness incl. mocked DB-failure 503, URL reversing, schema endpoint, DRF defaults, production-settings fail-fast) |
| `python -m pytest -q` | **14 passed** |
| `manage.py check --deploy` (production, dummy env) | No issues with a long dummy secret; an initial short dummy secret correctly produced `security.W009` |
| `manage.py migrate` (throwaway SQLite) + `createsuperuser --noinput` | Contrib migrations applied; superuser created and verified `is_superuser/is_staff`; test database file removed afterwards |
| `manage.py runserver 127.0.0.1:8000` + `curl` | `/api/v1/health/` → 200 `{"status":"ok","service":"english-learning-api"}`; `/api/v1/ready/` → 200 ready; `/api/schema/` → OpenAPI 3.0.3; `/admin/` → 302 to login. Server stopped, test DB removed. |
| Secret scan (`grep` for hardcoded secret/password/token assignments in `backend/`, excluding `.venv`) | None found |

## Environment limitations

- **PostgreSQL was not available in the Day 4 build environment**
  (no server, `psql`, or Docker). PostgreSQL configuration is
  implemented and documented, but a live PostgreSQL connection,
  migrations against PostgreSQL, and readiness against PostgreSQL are
  **not yet verified**. First task on a machine with PostgreSQL:
  start it (see backend_setup.md §4), run `migrate`, `check`, tests,
  and curl `/api/v1/ready/` without the SQLite override.
- Flutter client integration was out of scope for Day 4; emulator /
  device networking is documented but not exercised.

## Known issues / pending tasks

- JWT authentication (access + rotating refresh, blacklist) not yet
  implemented; DRF currently session-auth only.
- Custom user model + accounts app (Day 3 design: email login,
  UserProfile/UserRole/UserSession/…) not yet created — this must land
  before any product data, because swapping the user model later is
  painful.
- Redis/Celery, cloud object storage, FCM, AdMob/IAP verification:
  designed (Day 2/Day 3), not implemented.
- Production deployment (Docker/Nginx/Gunicorn/HTTPS/CI-CD) designed,
  not built. Gunicorn is pinned in production requirements only.
- Remaining security work: JWT + token revocation, rate-limit tuning,
  CSP/security headers review at deployment, dependency scanning in
  CI, backups/PITR verification, child-safety/age-gate decisions
  (launch-blocking, from Day 1–Day 3), Interchange licensing
  (launch-blocking for branded content).
- BR-ADS-01 (HomeScreen never displays advertisements) is recorded in
  API metadata/docs; schema-level enforcement arrives with the
  advertisements app (Day 3 design).

## Day 5 recommendations

**Day 5 — Accounts foundation: custom user model + JWT authentication.**
Justification: Day 3 MVP implementation order puts `core` foundations
then `accounts` first, and the custom user model must exist before the
first product migration. Scope: `apps.accounts` with the Day 3 custom
user (email login), UserProfile/UserSettings/UserRole/UserSession/
UserDevice/UserLanguagePreference/UserPrivacySettings models +
migrations, registration/login/refresh/logout/password-reset API under
`/api/v1/auth/`, rotating refresh with blacklist/reuse revocation,
role permissions replacing the core placeholders, and tests. Verify
against real PostgreSQL if available by then. Day 5 not started.

---

# Day 5 Update — Custom User Model & User Management Foundation

> Day 5 implemented after Day 4 above. Module guide:
> [accounts_module.md](accounts_module.md).
> **Completion status: COMPLETE** (same PostgreSQL environment
> limitation: configuration implemented, live PostgreSQL not verified
> in the build environment; migrations applied and verified on
> SQLite via the explicit `DB_ENGINE=sqlite` override).

## Day 5 implemented

- `apps.accounts` with custom `User` (`AbstractBaseUser` +
  `PermissionsMixin`, email `USERNAME_FIELD`, UUID PK,
  `AUTH_USER_MODEL = "accounts.User"` set before first migration),
  `UserManager` (`create_user`/`create_superuser`, email
  normalization, case-insensitive unique email via `Lower()` index).
- Models: `User`, `UserRole` (many per user, active-unique constraint,
  audited revocation), `UserProfile`, `UserSettings`, `UserDevice`.
  Account status (`active`/`inactive`/`suspended`/
  `pending_verification`) with `is_active` coherence and server-side
  `IsActiveAccount` permission blocking non-active users.
- Auto-provisioning of profile/settings/student role on user creation
  (idempotent; admin role added for superusers).
- Serializers (no password hash, no staff/superuser fields, roles and
  status read-only, push token write-only) and API under
  `/api/v1/accounts/`: `me/`, `me/profile/` (PATCH), `me/settings/`
  (GET/PATCH), `devices/` (GET/POST upsert), `devices/{id}/`
  (DELETE deactivate). Session auth (Day 4); **JWT is Day 6, not
  implemented**.
- Django Admin for User (email-login UserAdmin, role/profile inlines),
  UserProfile, UserSettings, UserRole, UserDevice (push token masked).
- Migration `accounts.0001_initial` generated and applied on SQLite;
  `createsuperuser --noinput` verified on a throwaway SQLite DB
  (removed afterwards).

## Day 5 files

Created: `backend/apps/accounts/{__init__,apps,models,managers,admin,
serializers,views,urls,permissions,services,validators,signals}.py`,
`backend/apps/accounts/migrations/{__init__,0001_initial}.py`,
`backend/apps/accounts/tests/{__init__,test_models,test_managers,
test_serializers,test_admin,test_api}.py`, `docs/accounts_module.md`.
Modified: `backend/config/settings/base.py` (accounts app +
`AUTH_USER_MODEL`), `backend/config/urls.py` (accounts routes),
this status document.

## Day 5 tests and checks

| Command | Result |
|---|---|
| `manage.py check` | No issues |
| `manage.py makemigrations accounts` | `0001_initial` created (5 models + constraints/indexes) |
| `manage.py migrate` (throwaway SQLite) | All contrib + `accounts.0001_initial` applied OK |
| `createsuperuser --noinput` (throwaway SQLite) | Created; staff/superuser, roles, profile/settings verified; DB removed |
| `manage.py test apps.accounts` | **39 tests, OK** |
| `manage.py test` (full suite) | **53 tests, OK** (39 accounts + 14 Day 4 core) |
| `python -m pytest -q` | **53 passed** |
| `runserver` + curl | `/api/v1/health/` 200; `/api/v1/accounts/me/` unauthenticated 403 with error envelope; schema lists all 5 accounts paths. Server stopped. |

## Day 5 known issues / remaining tasks

- PostgreSQL still not live-verified in this environment (see Day 4
  limitation); run `migrate` + tests against real PostgreSQL first
  chance. The `Lower(email)` unique constraint and conditional unique
  constraint are PostgreSQL-compatible by design.
- JWT auth, registration/login, email verification, password reset,
  social login: **Day 6**, not implemented.
- Pending Day 3 accounts models: `UserSession` (Day 6),
  `UserLanguagePreference`, `UserPrivacySettings`; `Language` and
  `MediaAsset` FKs arrive with content apps (codes/references stored
  meanwhile).
- Push-token encryption at rest, account deletion/anonymization
  execution, and child-safety/age-gate decisions remain open
  (launch-blocking items from Day 1–Day 3 unchanged).
- Redis/Celery, object storage, FCM, AdMob/IAP, deployment/CI:
  designed, not implemented. BR-ADS-01 enforcement arrives with the
  advertisements app.

## Day 6 recommendation

**Day 6 — Registration, Login, JWT Authentication:** add
djangorestframework-simplejwt (or equivalent per ADR-007), `UserSession`
refresh-token tracking (jti/family, rotation, blacklist, reuse
revocation), `/api/v1/auth/` register/login/refresh/logout/
password-reset, email verification, account-status checks at
login/refresh, auth throttling, and tests. Day 6 not started.
