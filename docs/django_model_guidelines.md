# Django Model Guidelines — Learn English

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


## 1. Naming

- Models: singular PascalCase (`UserLessonProgress`); tables default
  `app_model` lowercase. Fields: snake_case; FK fields named for the target
  (`course`, not `course_id` — Django adds `_id` for the column).
- Booleans read as predicates (`is_active`, `is_downloadable`); timestamps end
  in `_at`, dates in `_on`/`_date`; money fields carry `currency_code`
  alongside. Choice values are lowercase snake_case strings, stable forever
  once shipped (add, never rename, without a data migration).

## 2. Identity, timestamps, soft deletion

- `id = UUIDField(primary_key=True, default=uuid4, editable=False)` on every
  model (core abstract base). UUIDs are the public IDs; no sequential IDs are
  exposed. Client offline IDs are separate idempotency fields.
- `created_at`/`updated_at` from the core base; append-only ledgers omit
  `updated_at` and block update/delete in managers/admin.
- Soft deletion only where the specification lists `deleted_at` (User,
  CommunityPost, PostComment). Content archives by status; ledgers never
  delete. Default managers exclude soft-deleted rows; explicit
  `all_objects` for moderation/audit.

## 3. Relationships

- `on_delete`: CASCADE for owned children, PROTECT for content/history
  references, SET_NULL only for genuinely optional references. Every FK/O2O
  declares `related_name` (plural for FK, singular for O2O) and, where the
  reverse is never queried, `related_query_name` discipline still applies.
- M2M only with a through model when the join carries data (enrollment-like,
  ordering, status); plain M2M for pure tagging/entitlement-plan mapping.
- Cross-app FKs use string references (`"courses.Course"`) to avoid import
  cycles. App dependency direction follows Day 2 tiers: `core` ← `accounts`
  ← content apps ← progress/review/gamification ← monetization/notifications;
  `analytics` reads via selectors and never writes product state. The model
  registry in [database_models_specification.md](database_models_specification.md)
  maps every model to its owning app; moving a model between apps requires an
  ADR update.

## 4. Constraints and validation

- DB constraints first: unique, partial unique, check constraints for ranges
  and exactly-one-target rules, exclusion constraints if scheduling overlaps
  ever need them. Name every constraint (`uniq_...`, `chk_...`).
- Model `clean()` for single-row cross-field rules; serializers for input
  shape; services for cross-row/transactional rules (mastery, XP caps,
  entitlement grants, sync conflict resolution). Views never contain business
  rules. JSONField payloads validate against a versioned schema in services.
- Indexes follow [database_indexing_strategy.md](database_indexing_strategy.md):
  named, query-pattern-justified, added concurrently in production.

## 5. Migrations

- One logical change per migration; expand-contract for renames/type changes
  (add new → backfill → switch reads → drop old across deploys).
- Data migrations are idempotent and reversible where feasible; large
  backfills run as batched Celery jobs, not migration-blocking updates.
- Index creation in production uses `AddIndexConcurrently` with
  `atomic = False`. Never edit a shipped migration. Migration tests run in
  CI against a production-like schema snapshot.

## 6. Admin configuration

- Every content model registers in Django Admin with list filters on status/
  CEFR/tier/license, search on slug/title, and readonly audit fields.
  Publication actions enforce the licensing and completeness gates from
  [content_versioning_strategy.md](content_versioning_strategy.md).
- Ledger/audit models are read-only in Admin. Teacher-resource and answer-key
  admin is restricted to admin/reviewer roles. PII fields are masked for
  support role. Bulk actions that bypass service rules are prohibited.

## 7. Circular-dependency avoidance

String FK references, services importing models (never the reverse), signals
only for cache invalidation (business flows call services explicitly),
`core` containing no domain imports, and shared enums/constants in `core`
only when truly cross-domain (CEFR levels, tier codes). If two apps need each
other's models, the dependency is redesigned through `core` or an event/
service interface — circular imports are a review blocker.
