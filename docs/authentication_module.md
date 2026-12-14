# Authentication Module — Day 6

> Day 6 — User Registration, Login & JWT Authentication.
> Client contract: [authentication_api_contract.md](authentication_api_contract.md).
> Builds on Day 5 accounts ([accounts_module.md](accounts_module.md))
> and the Day 3 `UserSession` spec. No Flutter UI, courses, learning,
> gamification, subscriptions, ads, community, or deployment work.

## Architecture

- App: `apps.accounts` (existing Day 5 app, extended — no duplicate
  user model/serializers/views).
- Views (`views.py`) are thin; all auth logic is in `services.py`
  (register, login/session issue, rotation/reuse, logout, password
  change/reset, verification). Serializers validate input; scoped
  throttles live in `throttling.py`; API exceptions in
  `exceptions.py`; permissions in `permissions.py`.
- Responses return payloads directly; errors use the Day 4 envelope
  `{"error": {"code", "message", "details"}}`. The
  `{success, message, data}` wrapper was **not** adopted (incompatible
  with the established Day 4/5 contract).
- Email is the login identifier (`USERNAME_FIELD = "email"`, no
  username field). Payloads use `email`; emails are
  lowercase-normalized with a `Lower(email)` unique constraint.
- DRF authentication: `JWTAuthentication` primary,
  `SessionAuthentication` retained for Django Admin/browsable-API
  development. Default permission stays `IsAuthenticated`; protected
  endpoints additionally require `IsActiveAccount`. Public auth
  endpoints are explicitly `AllowAny` with **no** authentication
  classes, so a stale/invalid Bearer header cannot block
  login/refresh/reset.

## Registration

`POST /api/v1/accounts/register/` `{email, password,
password_confirm, first_name, last_name}` → `201` user object, **no
JWT issued**. Validates email format, Django password validators
(min length 10, common/numeric/similarity), confirmation match, and
case-insensitive duplicate email. Privileged fields (`role`,
`is_staff`, `is_superuser`, `account_status`, …) are rejected with
`400`, never applied. Creation is atomic with profile, settings, and
the default student role (Day 5 provisioning signal + explicit
`ensure_user_defaults`).

**Account-status decision:** new accounts start `active` with
`email_verified_at = null` and may sign in before verifying.
Justification: SRS FR-004 requires verification *before sensitive
actions* (purchases, recovery changes) with strictness explicitly
left as an owner-policy TBD, and architecture §G.1 repeats that;
neither gates login. A verification email is sent on registration,
unverified state is visible in the user payload (FR-004 resend
banner), and `IsEmailVerified` permission exists for future
sensitive endpoints. If the owner later chooses strict gating, the
`pending_verification` status and its login block already work
(verification transitions it to `active`).

## Login

`POST /api/v1/accounts/login/` `{email, password}` →
`{access, refresh, user}`. Unknown email and wrong password return
the identical generic `401 invalid_credentials` (dummy-hash check
keeps timing similar). Correct password on an
inactive/suspended/pending-verification account returns
`403 account_not_active` and no tokens. On success a `UserSession`
is created and `last_login` updated.

## JWT configuration & lifecycle

`djangorestframework-simplejwt==5.5.1` (+ PyJWT), pinned in
`requirements/base.txt`; `rest_framework_simplejwt.token_blacklist`
installed.

| Setting | Value |
|---|---|
| Access lifetime | 15 min (`JWT_ACCESS_TOKEN_LIFETIME_MINUTES`) |
| Refresh lifetime | 7 days (`JWT_REFRESH_TOKEN_LIFETIME_DAYS`) — Day 6 instruction; Day 2 ADR-007 said ~30 days, today's explicit value wins |
| Rotation / blacklist after rotation | On / On |
| Algorithm | HS256 |
| Signing key | `JWT_SIGNING_KEY` env if set, else `DJANGO_SECRET_KEY`; never hardcoded/exposed |
| Header | `Authorization: Bearer <access>` |
| Claims | `user_id`, `token_type`, `jti`, `family_id`, `iat`, `exp` only |
| `CHECK_USER_IS_ACTIVE` | True — inactive users rejected at authentication even with unexpired access tokens |

Invalid/expired tokens are rejected server-side (`401`).

### UserSession (Day 3 spec)

One row per issued refresh token: user FK, optional device FK,
`refresh_token_jti` (unique), `token_family_id`, `issued_at`,
`expires_at`, `last_used_at`, `rotated_at`, `revoked_at`,
`revoke_reason` (`logout`, `password_change`, `password_reset`,
`reuse_detected`, `admin`, `expired`), minimized `ip_address`
(REMOTE_ADDR only) and truncated `user_agent`. **Raw refresh tokens
are never stored** — including in SimpleJWT's blacklist tables:
blacklisting is done by `jti` with an empty `OutstandingToken.token`
field rather than `RefreshToken.blacklist()`, which would persist the
raw token. Migration: `accounts.0002_usersession` (blacklist app
migrations are package-provided).

### Refresh, rotation, reuse

`POST /api/v1/accounts/token/refresh/` `{refresh}` → new
`{access, refresh}` in the same family; the presented token is
blacklisted and its session marked `rotated_at`/`last_used_at`.
Account status is rechecked (suspended users get `403`). Signature
is verified before any state change; expiry is checked after reuse
detection so an expired-but-rotated token still triggers revocation.

**Reuse detection:** presenting an already-rotated or revoked token
revokes and blacklists the **whole family** and returns
`401 token_reuse_detected`; the legitimately rotated successor stops
working too, forcing re-login (theft containment). Limits: detection
only fires when the old token is presented again; a stolen current
token used before the legitimate client refreshes is indistinguishable
until the legitimate refresh then triggers reuse revocation. A
validly signed token with no `UserSession` row (issued outside the
login flow) is rejected as `invalid_token`.

### Logout

`POST /api/v1/accounts/logout/` (authenticated) `{refresh}` →
`200 {"detail": "Logged out."}`. Blacklists the refresh token and
revokes its session (`revoke_reason=logout`). Idempotent: invalid,
expired, already-blacklisted, or another user's token is a no-op
still returning `200` (another user's token is never blacklisted).
**Limit:** the access token remains valid until expiry (≤15 min);
there is no instant access-token revocation. Clients must discard
tokens locally.

## Current user

`GET /api/v1/accounts/me/` (Day 5, unchanged payload) and new
`PATCH /api/v1/accounts/me/` for `first_name`/`last_name` only.
Email change is **not** supported today (needs its own verified
flow); sending `email`/`role`/`account_status`/`is_staff`/… is
rejected `400`. `me/profile/`, `me/settings/`, `devices/` keep
working, now with JWT.

## Password change

`POST /api/v1/accounts/password/change/` (authenticated)
`{old_password, new_password, new_password_confirm}`. Validators +
confirmation enforced; wrong current password → `400`. On success,
refresh sessions of **all other families** are revoked
(`password_change`); the current session (identified by the access
token's `family_id` claim) keeps its refresh token. Access tokens
already issued remain valid until expiry (documented limit;
`CHECK_REVOKE_TOKEN` deliberately left off so the current session is
not force-logged-out).

## Password reset

`POST /api/v1/accounts/password/reset/` `{email}` always returns the
same generic `200` whether or not the account exists (no enumeration
leak). For existing accounts, an email contains a link built from
`FRONTEND_PASSWORD_RESET_URL` (template with `{uid}`/`{token}`) using
Django's `PasswordResetTokenGenerator`: HMAC token, 24-hour lifetime
(`PASSWORD_RESET_TIMEOUT_HOURS`), single-use in practice because the
token hash covers the password hash and `last_login` (so a login
between request and confirm also invalidates it — standard Django
behavior). `POST .../password/reset/confirm/`
`{uid, token, new_password, new_password_confirm}` validates token,
validators, and confirmation; on success **all** refresh sessions are
revoked (`password_reset`). Tokens are never logged.

## Email verification

HMAC-signed token (Django `signing.Signer`, salt
`accounts.email-verification`) carrying uid/email/expiry; 48-hour
lifetime (`EMAIL_VERIFICATION_TIMEOUT_HOURS`). Link from
`FRONTEND_EMAIL_VERIFY_URL`. `POST /api/v1/accounts/email/verify/`
`{uid, token}` sets `email_verified_at`; single-use via that state
transition (reuse → `400 email_already_verified`); a
`pending_verification` account becomes `active`, while
suspended/inactive accounts record verification without being
reactivated. `POST /api/v1/accounts/email/verification/resend/`
`{email}` always returns the same generic `200` (no existence leak,
no mail for unknown/already-verified addresses).

## Email backend status

No real provider is configured. Development: console backend (mail
printed to the runserver console — **not delivered**). Production:
SMTP backend default with `EMAIL_HOST`/`EMAIL_PORT`/
`EMAIL_HOST_USER`/`EMAIL_HOST_PASSWORD`/`EMAIL_USE_TLS` from the
environment; deployment must provision real credentials before
launch. Send failures are logged (without tokens) and never fail the
request or leak account existence.

## Rate limiting

Scoped throttles (per client IP for anonymous endpoints;
`NUM_PROXIES=0` so `X-Forwarded-For` cannot spoof identity until a
trusted proxy exists), env-configurable:

| Scope | Default | Env var |
|---|---|---|
| `auth_register` | 10/hour | `THROTTLE_AUTH_REGISTER_RATE` |
| `auth_login` | 10/min | `THROTTLE_AUTH_LOGIN_RATE` |
| `auth_refresh` | 30/min | `THROTTLE_AUTH_REFRESH_RATE` |
| `auth_password_reset` | 5/hour | `THROTTLE_AUTH_PASSWORD_RESET_RATE` |
| `auth_email_resend` | 5/hour | `THROTTLE_AUTH_EMAIL_RESEND_RATE` |

Exceeding a limit returns `429` with code `throttled`. Caveat:
counts live in the Django cache — locmem today, so limits are
per-process until Redis (Day 2 design) backs the cache in a
multi-worker deployment.

## Security protections summary

Generic credential/reset/resend responses (no enumeration);
dummy-hash timing check on unknown-email login; Django password
validators + hashed storage; privileged-field rejection on
register/me-PATCH; server-side account-status checks at login,
refresh, authentication, and protected endpoints; rotating refresh
tokens with blacklist + family reuse revocation; raw tokens never
stored or logged; minimal JWT claims; env-only secrets; scoped
throttling; ownership-scoped device endpoints (Day 5); OpenAPI
documents the real endpoints with the `jwtAuth` Bearer scheme and no
undocumented endpoints.

## Endpoints

| Method & path | Auth | Throttle |
|---|---|---|
| `POST /api/v1/accounts/register/` | public | register |
| `POST /api/v1/accounts/login/` | public | login |
| `POST /api/v1/accounts/token/refresh/` | public | refresh |
| `POST /api/v1/accounts/logout/` | Bearer | — |
| `GET/PATCH /api/v1/accounts/me/` | Bearer + active | — |
| `POST /api/v1/accounts/password/change/` | Bearer + active | — |
| `POST /api/v1/accounts/password/reset/` | public | password_reset |
| `POST /api/v1/accounts/password/reset/confirm/` | public | password_reset |
| `POST /api/v1/accounts/email/verify/` | public | — |
| `POST /api/v1/accounts/email/verification/resend/` | public | email_resend |
| `GET/PATCH /api/v1/accounts/me/profile/` · `me/settings/` · `devices/` | Bearer + active | — |

## Known limitations

- PostgreSQL not live-verified in this environment (SQLite used for
  tests/migrate/smoke; production rejects SQLite).
- No real email delivery (console dev / unprovisioned SMTP prod).
- Access tokens cannot be instantly revoked (≤15 min window).
- Throttle cache is per-process locmem until Redis.
- Social sign-in, MFA, account deletion/export, email change:
  not implemented (later days / owner decisions).
