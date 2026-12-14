# Database Security Strategy — Learn English

> Day 3 — Complete Database ERD & Data Modeling. Design/documentation only:
> no Django models, migrations, or databases were created by this task.
> Companion Day 3 documents: [database_erd.md](database_erd.md) ·
> [database_models_specification.md](database_models_specification.md) ·
> [database_normalization.md](database_normalization.md) ·
> [database_indexing_strategy.md](database_indexing_strategy.md) ·
> [database_business_rules.md](database_business_rules.md) ·
> [content_versioning_strategy.md](content_versioning_strategy.md) ·
> [database_i18n_strategy.md](database_i18n_strategy.md) ·
> [database_security_strategy.md](database_security_strategy.md) ·
> [database_mvp_scope.md](database_mvp_scope.md) ·
> [django_model_guidelines.md](django_model_guidelines.md).
> Day 1/Day 2 basis: [PRD.md](PRD.md) · [SRS.md](SRS.md) ·
> [architecture.md](architecture.md) ·
> [architecture_decisions.md](architecture_decisions.md).
>
> **Canonical registry:** 137 models (131 named in the Day 3 task +
> 6 justified supporting models: Language, CourseSeries, MediaAsset,
> ContentTranslation, AuditLog, MistakeEntry). Model names, counts, and
> MVP/Phase 2/Future classifications are identical in every Day 3 file.
> **BR-ADS-01:** HomeScreen must NEVER display advertisements — enforced
> at schema level in `AdvertisementPlacement` (see
> [database_business_rules.md](database_business_rules.md)).
> **Licensing:** Interchange 5th Edition (Intro, Level 1, 2, 3) and
> IELTS/TOEFL are modeled as catalog/course structure only. Storing or
> reproducing copyrighted textbook/exam text, audio, images, or exercises
> without a proven license is prohibited; `license_status=pending`
> blocks publication. Licensing is unresolved and launch-blocking for
> any branded content.


## 1. Authentication data

Passwords exist only as Django password hashes (Argon2id preferred hasher)
on `User.password`; plaintext is never stored or logged. Refresh tokens are
tracked by `jti`/family in `UserSession` — raw tokens are never persisted.
Rotation with reuse detection revokes the token family (ADR-007). Push
tokens and receipt references are sensitive: stored access-controlled, never
logged, redacted in Admin. Secrets (DB credentials, store keys, AdMob/FCM
keys) live in environment/secret management, never in the database or repo.

## 2. Authorization

Product roles (`UserRole`: student, teacher, admin, content_editor,
content_reviewer, support) plus Django permissions gate every API and Admin
surface. Row-level rules: learners see only their own progress/submissions/
recordings; teacher materials require teacher role + active
`TeacherCourseAccess`; answer keys and model answers are server-only;
community content honors visibility, block/mute, and moderation status.
Entitlement checks are server-side on every gated request (Redis-cached,
invalidated on change). BR-ADS-01 is additionally a DB constraint, so no
role or config can create a HomeScreen placement.

## 3. Privacy and minimization

Collect the minimum: no card details, no precise location, no free-text PII
in analytics properties (allow-listed `LearningEvent.properties`), IP/user
agent only as retention-limited security metadata. `date_of_birth` is stored
only if the age-gate decision requires it. Writing submissions, speaking
recordings, and personal notes are private by default, in private buckets
with signed URLs, and excluded from analytics. Community is opt-in with
private-by-default profiles; leaderboard visibility is user-controlled.
Child-user safety (age gate, consent, ads personalization, community access)
remains an unresolved, launch-blocking decision from Day 1/Day 2 — schema
supports it via privacy settings and role/consent fields, but policy must be
decided before launch.

## 4. Account deletion and retention

Deletion flow (service-orchestrated, audited): revoke sessions and push
tokens → anonymize `User` (email replaced, password unusable, deleted_at/
anonymized_at set) → delete profile/settings/privacy/language rows, private
media (recordings, submissions, avatar), downloads, and community content
per policy → anonymize retained ledgers (`SubscriptionTransaction`,
`XPTransaction`, `AuditLog`) where finance/audit law requires retention →
purge Redis caches. Retention defaults: raw `LearningEvent`/
`AdvertisementEvent` months-scale then aggregate-only; `SyncOperation`
metadata short window; security metadata (IP/UA) shortest; backups rotate
so deleted data ages out. Exact periods are policy decisions recorded with
legal review before launch.

## 5. Database access controls and encryption

TLS everywhere (client→Nginx, app→PostgreSQL/Redis, app→object storage);
encryption at rest for PostgreSQL volumes, Redis persistence, and object
storage buckets. Least-privilege DB roles: application role (no DDL in
production), migration role (CI/deploy only), read-only analytics role,
backup role. No direct production DB access for routine work; break-glass
access is audited. Admin requires staff flag + role, strong passwords, and
2FA for admin/superuser accounts. Signed URLs are short-lived and scoped
per bucket (public-media vs private-media vs teacher-media).

## 6. Backup and recovery

Automated PostgreSQL backups with point-in-time recovery (WAL archiving),
tested restores, and object-storage versioning for media. Backup retention
balanced against deletion/privacy obligations. Recovery objectives and
drill cadence are deployment decisions (Day 2 §N) verified before launch;
a backup that has never been restored is treated as no backup.

## 7. Purchase and entitlement protection

Store receipts verified server-side against Google Play/App Store;
webhooks authenticated and idempotent by store transaction ID; entitlement
grants/revocations audited; receipt replay blocked by uniqueness. AdMob
reward callbacks are verified before `RewardedAdReward` grants. Fraud signals
(reuse, velocity, cap breaches) feed `AuditLog` and account review.
