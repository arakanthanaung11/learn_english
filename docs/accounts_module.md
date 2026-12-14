# Accounts Module — User Management Foundation (Day 5)

> Implemented Day 5. JWT authentication, registration/login flows,
> email verification, and password reset are **Day 6** — not implemented
> here and not claimed to work. Current API auth is Day 4 session auth.

## User model

- `apps.accounts.User`, configured as `AUTH_USER_MODEL = "accounts.User"`
  before the first accounts migration.
- Base classes: `AbstractBaseUser` + `PermissionsMixin` (Day 3 spec,
  not `AbstractUser`). **Email is the login identifier**
  (`USERNAME_FIELD = "email"`, `REQUIRED_FIELDS = []`); there is no
  username field.
- UUID primary key; `email` unique and normalized to lowercase, with a
  `Lower(email)` unique constraint so uniqueness is case-insensitive
  on PostgreSQL and SQLite alike.
- Passwords are only ever Django hashes (`set_password`); plaintext is
  never stored. `first_name`/`last_name` are optional profile-ish
  fields; learner-facing identity lives in `UserProfile.display_name`.
- `account_status`: `active` / `inactive` / `suspended` /
  `pending_verification`. It is authoritative; `is_active` mirrors it
  (`active` ⇔ `is_active=True`) and incoherent combinations are
  rejected in `clean()`. Transitions go through
  `services.set_account_status`.
- Also: `is_staff` (Admin gate, not a product role), `is_superuser`
  (break-glass), `email_verified_at`, `date_joined`, `last_login`
  (Django field; Day 3 `last_login_at` semantics), soft-delete markers
  `deleted_at`/`anonymized_at`, `created_at`/`updated_at`.

## User manager

`apps.accounts.managers.UserManager`:

- `create_user(email, password=None, **extra)` — requires email,
  normalizes/lowercases it, hashes the password, defaults
  `is_staff=is_superuser=False`.
- `create_superuser(email, password=None, **extra)` — forces/requires
  `is_staff=True` and `is_superuser=True`; invalid combinations raise
  `ValidationError`. `createsuperuser --noinput` works with
  `DJANGO_SUPERUSER_EMAIL` / `DJANGO_SUPERUSER_PASSWORD`.

Every newly created user (manager, admin, shell, superuser) is
provisioned by a `post_save` receiver calling
`services.ensure_user_defaults`: `UserProfile`, `UserSettings`, and an
active `student` `UserRole` (plus `admin` role for superusers).
Provisioning is idempotent. Note: `bulk_create` bypasses signals —
call `ensure_user_defaults` explicitly after bulk inserts.

## Roles

One role system: the `UserRole` model (many assignments per user;
`student`, `teacher`, `admin`, `content_editor`, `content_reviewer`,
`support`). Unique constraint: one **active** assignment per
(user, role) (`revoked_at IS NULL`); revocation sets `revoked_at`
(audit history is kept, rows are not deleted). `granted_by` records
the granting admin (null for the default student role).

- Product roles complement Django permissions; they do not replace
  them. Admin-site access still requires `is_staff`/superuser.
- Users cannot grant themselves any role. `services.assign_role` /
  `revoke_role` require a staff/superuser actor; the API exposes roles
  read-only. Teacher access is granted only by authorized staff
  (admin or service layer).
- Permissions: `apps.accounts.permissions.IsActiveAccount`,
  `has_role(role)` factory, `IsTeacherOrAdmin` (teacher/admin role or
  staff). This supersedes the Day 4 `apps.core` group placeholder for
  teacher-resource protection.

## User profile

`UserProfile` (OneToOne, related name `profile`): `display_name`,
`avatar` (object-storage key/URL reference only until `MediaAsset`
lands — never a media blob), `bio`, `date_of_birth` (optional,
private, **never serialized**; collected only if the age-gate
decision requires it), `country_code` (ISO alpha-2), `native_language`
/ `learning_language` (language codes, validated; `Language` FK
arrives with the content apps), `current_cefr_level` (default `A0` =
Pre-A1 foundation) and `target_cefr_level` (choices
A0/A1/A2/B1/B2/C1/C2; target ≥ current enforced),
`placement_completed_at`, `timezone` (default `UTC`).

## User settings

`UserSettings` (OneToOne, related name `settings`): `app_language`
and `conversation_language` (`en`/`my` initially; adding a language
is a choice-list + migration change), `theme_mode`
(system/light/dark — canonical over a separate dark-mode boolean),
`notification_enabled`, `daily_reminder_enabled`, `sound_enabled`,
`haptics_enabled`, `auto_play_audio`, `audio_speed` (0.50–2.00),
`daily_goal_minutes` (default 10, check constraint 1–240),
`gamification_opt_in`, `reduced_motion`.

The server only stores the language preference: the Flutter client
switches UI language locally from bundled translations, with no
internet connection required.

## User device

`UserDevice` (FK user, related name `devices`): client-generated
`device_id` UUID (Day 3 `device_uuid`), unique per (user, device_id);
`platform` (android/ios/web/desktop/other), `device_name`,
`app_version`, `os_version`, `push_notification_token` (write-only via
API, never returned, cleared on deactivation; encryption at rest is
future hardening), `is_active`, `last_seen_at`, `trusted_at`.
Registration is an upsert: re-registering the same device reactivates
and updates it instead of duplicating. This feeds the future
notification system (`PushNotificationToken` remains a later model).

## Account status enforcement

All accounts endpoints require `IsAuthenticated` **and**
`IsActiveAccount`: suspended, inactive, and pending-verification
users receive 403 from protected endpoints whatever credential they
present. Day 6 JWT issuance/refresh must apply the same rule at
login/refresh so tokens are never minted for non-active accounts.
No moderation system is implemented today; status changes are a
staff/service operation.

## API endpoints

Base: `/api/v1/accounts/` (session auth today; JWT Day 6). Errors use
the shared envelope `{"error": {"code", "message", "details"}}`.

| Endpoint | Method | Behavior |
|---|---|---|
| `me/` | GET | Safe current user: id, email, names, roles (read-only), account_status (read-only), verification/join/last-login, nested profile + settings. No password hash, no `is_staff`/`is_superuser`. |
| `me/profile/` | PATCH | Update own permitted profile fields. Privilege fields in the payload are ignored. |
| `me/settings/` | GET, PATCH | Read/update own settings. |
| `devices/` | POST | Register device → 201; re-register/reactivate same `device_id` → 200. Push token accepted write-only. |
| `devices/` | GET | Own devices only (paginated), tokens never included. |
| `devices/{id}/` | DELETE | Deactivate own device → 204, token cleared. Another user's device → 404. |

Ownership is structural: every query is scoped to `request.user`;
there is no endpoint that reads or modifies another user's data.

## Validation rules

Email required/unique case-insensitive; CEFR choices + target ≥
current; country/language code formats; settings language choices;
daily goal 1–240 and audio speed 0.50–2.00 (validators **and** DB
check constraints); device platform choices; account-status/is_active
coherence. Serializers validate all input; read-only fields cannot be
written through the API.

## Database relationships

`User` 1:1 `UserProfile`, 1:1 `UserSettings`, 1:N `UserRole`
(+ `granted_by` self-FK, SET_NULL), 1:N `UserDevice`. Profile,
settings, roles, and devices cascade-delete with the user; account
deletion policy (soft-delete/anonymization) is designed in Day 3 and
implemented in a later day. Migration: `accounts.0001_initial`.

Pending Day 3 accounts models (not created Day 5): `UserSession`
(Day 6 JWT), `UserLanguagePreference`, `UserPrivacySettings`.

## Security considerations

Secure password hashing only; server-side permission and ownership
checks on every endpoint; privilege-escalation fields
(`is_staff`, `is_superuser`, role, account_status) are not writable
via API (tested); push tokens write-only and masked in Admin
(`set`/`—`); password hashes never displayed (Admin uses Django's
secure password-change forms); private profile data (date of birth)
never serialized; role grants require staff actors. Remaining work:
JWT + revocation (Day 6), email verification, password reset,
rate-limit tuning, push-token encryption at rest, child-safety /
age-gate decisions (launch-blocking, Day 1–Day 3).
