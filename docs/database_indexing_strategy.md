# Database Indexing Strategy — Learn English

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


## 1. Principles

- Every PK is indexed by definition; Django creates indexes for FK columns —
  keep them, they serve joins and cascade checks.
- Add an index only for a named query pattern below. No speculative indexes:
  each one taxes writes on high-volume tables.
- Prefer composite indexes whose leftmost columns match equality filters and
  whose last column matches the sort/range column.
- Verify with `EXPLAIN ANALYZE` on production-like data before adding more;
  review `pg_stat_user_indexes` quarterly and drop unused indexes.

## 2. Core query patterns and their indexes

| Query pattern | Index |
|---|---|
| Login by email (case-insensitive) | Unique on `lower(email)` (CITEXT alternative) |
| Refresh-token lookup/revocation | Unique `UserSession.refresh_token_jti`; `(user, revoked_at)` |
| Catalog: published courses by category/level/tier | `Course(status, category, cefr_from, access_tier, sort_order)` |
| Course tree load (units/lessons in order) | `Unit(course, sort_order)`, `Lesson(unit, sort_order)` |
| Enrollment/resume list | `CourseEnrollment(user, status, last_accessed_at DESC)` |
| Due review queue | `ReviewSchedule(user, state, due_at)` — the hottest learner query |
| Vocabulary search/dedup | `Vocabulary(normalized_lemma)`, trigram GIN on `lemma` when search ships |
| Lesson vocabulary / story vocabulary | FK indexes + unique pairs |
| Attempt history per user/exercise | `ExerciseAttempt(user, submitted_at DESC)`, `(exercise, submitted_at)` |
| Progress screens | Unique `(user, lesson)`, `(user, course)`, `(user, unit)` |
| Daily plan fetch | Partial unique active plan + `DailyLearningTask(plan, sort_order)` |
| XP balance/history, duplicate check | Unique `idempotency_key`; `XPTransaction(user, created_at DESC)` |
| Entitlement check on gated request | `UserEntitlement(user, entitlement, expires_at)` (+ Redis cache) |
| Subscription expiry sweep | `Subscription(status, current_period_end)` |
| Ad cap counting | `AdvertisementEvent(user, placement, occurred_at)`, `RewardedAdReward(user, granted_at)` |
| Notification inbox | `Notification(user, read_at, created_at DESC)` |
| Push token lookup | Unique `PushNotificationToken.token`; `(user, is_active)` |
| Sync dedup / checkpoint | Unique `SyncOperation.client_operation_uuid`; unique `(user, device, scope)` |
| Analytics aggregation | `LearningEvent(event_name, occurred_at)`, `(user, occurred_at)` |
| Moderation queue | `CommunityReport(status, reason, created_at)` |
| Teacher resource access | `TeacherCourseAccess(teacher, course)` partial unique active |

## 3. Unique and partial indexes

Natural-key uniques are listed per model in the specification. Partial
indexes (`WHERE ...`) implement one-active rules without blocking history:
active `UserRole`, published `CourseContentVersion` per course, active
`DailyLearningPlan`, active `UserLearningGoal` per type, active
`TeacherCourseAccess`, non-dropped `CourseEnrollment`, published
`Vocabulary` natural key.

## 4. Pagination

- Learner-facing lists (attempts, notifications, events, feed): **keyset
  (cursor) pagination** on `(created_at, id)` — stable under inserts and
  O(page) at any depth. The API cursor is opaque (Day 2 §E.4).
- Admin/catalog lists with small, bounded sets: offset pagination is
  acceptable with a maximum page size.
- Never paginate with unbounded `LIMIT` or count exact totals on
  high-volume tables in request paths; use cached/estimated counts.

## 5. High-volume tables

Expected growth order: `LearningEvent`, `AdvertisementEvent`,
`ReviewAnswer`, `ExerciseAttemptAnswer`, `ExerciseAttempt`, `XPTransaction`,
`UserLearningActivity`, `NotificationDelivery`, `SyncOperation`.
Mitigations, in order: correct composite indexes; keyset pagination;
retention windows for raw events (aggregates kept); monthly range
partitioning for `LearningEvent`/`AdvertisementEvent` when a single table
exceeds roughly 50–100M rows or vacuum/index maintenance becomes painful —
partition by `occurred_at`, keep the PK/unique strategy partition-aware
(idempotency uniques must include the partition key or move to a dedup
table; decide at that time with load data). Read replicas and materialized
views serve analytics before any sharding is considered; no capacity claim
is made without load testing (Day 2 §K).

## 6. Query-pattern rules for developers

- `select_related`/`prefetch_related` for every list serializer; N+1 is a
  review blocker. Course-tree and lesson payloads are cached in Redis/CDN
  by content version, not re-queried per learner.
- Entitlement and placement-policy reads are Redis-cached with short TTLs
  and explicit invalidation on purchase/revocation/policy change.
- Aggregations run in Celery, never in request/response cycles.
- Slow-query log threshold reviewed weekly in production; new indexes ship
  with `CONCURRENTLY` migrations (see
  [django_model_guidelines.md](django_model_guidelines.md)).
