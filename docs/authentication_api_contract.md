# Authentication API Contract — Flutter Client (Day 6)

> Contract for the Flutter app against the Django backend auth API.
> Implementation details: [authentication_module.md](authentication_module.md).
> OpenAPI/Swagger (development): `http://127.0.0.1:8000/api/docs/`,
> schema at `/api/schema/` (JWT Bearer security scheme `jwtAuth`).

## Base URLs

| Environment | Base URL |
|---|---|
| Android emulator | `http://10.0.2.2:8000/api/v1/` |
| iOS simulator / desktop | `http://127.0.0.1:8000/api/v1/` |
| Physical device (same LAN) | `http://<your-machine-LAN-IP>:8000/api/v1/` — add the LAN IP to `DJANGO_ALLOWED_HOSTS` in `backend/.env`; debug builds only |
| Production | `https://<api-domain>/api/v1/` (HTTPS only; domain TBD, not deployed) |

All account endpoints below are under `accounts/` relative to the base
URL, e.g. `POST http://10.0.2.2:8000/api/v1/accounts/login/`.

## Conventions (read first)

- **Email is the login identifier.** There is no `username` field
  anywhere; registration/login payloads use `email`. Emails are stored
  and matched case-insensitively (lowercase-normalized).
- **Success responses return the resource/token payload directly.**
  There is no `{success, message, data}` wrapper.
- **Errors always use the envelope:**

  ```json
  {"error": {"code": "invalid_credentials",
             "message": "Email or password is incorrect.",
             "details": {}}}
  ```

  Validation errors use code `validation_error` with per-field
  messages in `details`, e.g.
  `{"error": {"code": "validation_error", "message": "Validation failed.",
  "details": {"email": ["An account with this email already exists."]}}}`.
- Authenticated requests send `Authorization: Bearer <access_token>`.
- Content type is `application/json`.

### User object (returned by register, login `user`, me, email verify)

```json
{
  "id": "bb35bd21-2bac-47e2-8baf-92882c6e18b2",
  "email": "learner@example.com",
  "first_name": "Than",
  "last_name": "Aung",
  "roles": ["student"],
  "account_status": "active",
  "email_verified_at": null,
  "date_joined": "2026-12-14T11:41:50Z",
  "last_login": null,
  "profile": { "...": "see me/profile" },
  "settings": { "...": "see me/settings" }
}
```

`roles` and `account_status` are read-only. No password hash,
`is_staff`, or `is_superuser` is ever returned. If
`email_verified_at` is `null`, show the "verify your email" banner
with a resend action (FR-004); login and basic use still work.

## Endpoints

### POST `accounts/register/` — public, throttled (10/hour/IP)

Request:

```json
{"email": "learner@example.com", "password": "Str0ng!Passw0rd",
 "password_confirm": "Str0ng!Passw0rd",
 "first_name": "Than", "last_name": "Aung"}
```

- `201` → user object. **No tokens are issued**; call login next. A
  verification email is sent (development: printed to the backend
  console, not delivered).
- `400 validation_error` → invalid email, duplicate email
  (case-insensitive), password mismatch, weak password (Django
  validators: min length 10, not common, not all-numeric, not similar
  to email/name), or privileged fields sent (`role`, `is_staff`,
  `is_superuser`, `account_status`, … are rejected, never applied).
- `429 throttled`.

### POST `accounts/login/` — public, throttled (10/min/IP)

Request: `{"email": "learner@example.com", "password": "Str0ng!Passw0rd"}`

- `200`:

  ```json
  {"access": "<jwt>", "refresh": "<jwt>", "user": { "...user object..." }}
  ```

- `401 invalid_credentials` — wrong password **or** unknown email
  (identical response; do not try to distinguish).
- `403 account_not_active` — correct password but the account is
  inactive/suspended/pending verification.
- `400 validation_error` (missing/malformed fields), `429 throttled`.

### POST `accounts/token/refresh/` — public, throttled (30/min/IP)

Request: `{"refresh": "<refresh_jwt>"}`

- `200` → `{"access": "<jwt>", "refresh": "<new_refresh_jwt>"}`.
  **Rotation:** the presented refresh token is blacklisted; always
  replace the stored refresh token with the returned one.
- `401 invalid_token` — expired/invalid/blacklisted/unknown token.
- `401 token_reuse_detected` — an already-rotated/revoked token was
  presented; the whole session family has been revoked. Clear stored
  tokens and route to sign-in.
- `403 account_not_active` — account suspended/inactive since login.
- `429 throttled`.

### POST `accounts/logout/` — authenticated

Request: `{"refresh": "<refresh_jwt>"}` with Bearer access token.

- `200 {"detail": "Logged out."}` — refresh token blacklisted,
  session revoked. Idempotent: invalid/expired/already-blacklisted
  refresh tokens also return `200`.
- The access token itself stays valid until it expires (≤15 min);
  the client must discard both tokens locally.
- `401` if no/invalid access token.

### GET `accounts/me/` — authenticated

`200` → user object. `401` unauthenticated/expired access token
(then refresh once, see flow below).

### PATCH `accounts/me/` — authenticated

Request: `{"first_name": "New", "last_name": "Name"}` (either field).

- `200` → updated user object.
- `400` if `email`, `role`, `account_status`, `is_staff`, etc. are
  sent. **Email change is not supported** in this API version.

### POST `accounts/password/change/` — authenticated

Request:

```json
{"old_password": "...", "new_password": "...",
 "new_password_confirm": "..."}
```

- `200 {"detail": "Password changed."}`. Refresh sessions on **other**
  devices/families are revoked; the current session keeps working.
  Already-issued access tokens remain valid until expiry.
- `400 validation_error` — wrong current password, mismatch, or weak
  new password.

### POST `accounts/password/reset/` — public, throttled (5/hour/IP)

Request: `{"email": "learner@example.com"}`

- Always `200 {"detail": "If an account with this email exists, a
  password reset link has been sent."}` — identical whether or not
  the account exists. Show this message verbatim; never hint at
  account existence.
- The email link is `<FRONTEND_PASSWORD_RESET_URL>` with `uid` and
  `token` substituted; the app/deep-link handler extracts them and
  calls the confirm endpoint.

### POST `accounts/password/reset/confirm/` — public, throttled

Request:

```json
{"uid": "<from link>", "token": "<from link>",
 "new_password": "...", "new_password_confirm": "..."}
```

- `200 {"detail": "Password has been reset. Sign in again."}` — all
  refresh sessions are revoked; route to sign-in.
- `400 invalid_password_reset_token` — invalid/expired/already-used
  token (24-hour lifetime, single-use).
- `400 validation_error` — mismatch or weak password.

### POST `accounts/email/verify/` — public

Request: `{"uid": "<from link>", "token": "<from link>"}`

- `200` → user object with `email_verified_at` set.
- `400 invalid_email_verification_token` — invalid/expired token
  (48-hour lifetime).
- `400 email_already_verified` — token already used / email already
  verified (single-use).

### POST `accounts/email/verification/resend/` — public, throttled (5/hour/IP)

Request: `{"email": "learner@example.com"}`

- Always `200` with a generic detail message (same for unknown and
  already-verified addresses).

### Existing Day 5 endpoints (unchanged, now JWT-authenticated)

`GET/PATCH accounts/me/profile/`, `GET/PATCH accounts/me/settings/`,
`GET/POST accounts/devices/`, `DELETE accounts/devices/{id}/` — all
require Bearer access token and an active account.

## Token lifecycle (client responsibilities)

| Token | Lifetime | Storage |
|---|---|---|
| Access (JWT, Bearer) | 15 minutes | Memory preferred; if persisted, secure storage only |
| Refresh (JWT, rotating) | 7 days from issue; each refresh issues a new one | **Secure storage only** (Keychain/Keystore via e.g. `flutter_secure_storage`); never plain SharedPreferences, never logged |

- Claims are minimal (`user_id`, `token_type`, `jti`, `family_id`,
  `exp`); do not parse them for authorization decisions — the server
  is authoritative.
- **401 refresh flow (single-flight):** on `401` from an authenticated
  call, perform **one** shared `token/refresh/` call for all queued
  requests, store the new pair, retry the original requests once. If
  refresh fails (`401`/`403`), clear stored tokens and route to
  sign-in without discarding locally queued learning actions (they
  sync after re-login).
- Never retry a refresh with the same token twice: the second use is
  treated as token reuse and revokes the whole session family.
- On logout, call `logout/` (best effort) and always clear local
  tokens, even if the call fails offline.

## Status code summary

`200` ok · `201` registered · `400` validation/invalid reset or
verification token · `401` invalid credentials/token or
unauthenticated · `403` account not active · `429` throttled (back
off; do not retry immediately).
