# Database Business Rules — Learn English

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


## Enforcement layers

**DB** = database constraint/index (cannot be bypassed). **Django** = model/
serializer validation. **Service** = service-layer transaction logic.
A rule is placed at the lowest layer that can express it correctly.

## 1. Identity, roles, enrollment

- Email unique case-insensitively (DB). Passwords only as Django hashes
  (Django). Student role granted at registration; teacher/admin/editor/
  reviewer/support roles granted by admins and audited (Service + AuditLog).
- One active assignment per (user, role) (DB partial unique). Revocation sets
  `revoked_at`; history is kept.
- Enrollment: one non-dropped enrollment per (user, course) (DB partial
  unique). Premium/one-time courses require a matching `UserEntitlement`
  before enrollment or lesson access (Service). Prerequisites warn or block
  per `CoursePrerequisite.is_required`; cycles are rejected (Service).
- Course names/levels are data (`Course`, `CourseLevel`, `CourseSeries`);
  application logic must never branch on a course name or level code.

## 2. Content publication and licensing

- Learner-visible content must be `published` in the course's single
  published `CourseContentVersion` (DB partial unique + Service).
- Publication requires `license_status` in {original, licensed,
  not_applicable} on Course/Lesson/Assessment/Story/Dialogue/ReadingPassage/
  AudioAsset/MediaAsset/TeacherResource. `pending` blocks publication (DB
  check where feasible + Service gate in Admin workflow).
- **Interchange rule:** Interchange 5th Edition Intro/Level 1/2/3 may be
  represented as `CourseSeries` + `Course` + `CourseLevel` structure with
  CEFR mapping. No Interchange textbook text, audio, images, or exercises
  may be stored or served without a proven license recorded in
  `CourseSeries.license_reference`. Until then, any such course contains
  only original material and must not imply endorsement. Same rule for
  IELTS/TOEFL: original practice material only, no reproduced exam content,
  no affiliation claim.
- Answer keys (`QuestionAnswer`, `WritingExercise.model_answer`,
  `AnswerKey`) are never serialized to student clients before submission
  (Service/serializer allow-lists + tests).

## 3. Progression and completion

- Lesson completion requires its required exercises submitted; mastery is
  best score ≥ 80% (Day 1) (Service). `UserLessonProgress` is the source of
  truth; unit/course aggregates are reconciled caches.
- Unlocking follows unit/lesson `sort_order` and prerequisite rules;
  placement may unlock a starting band without marking skipped lessons
  complete (Service).
- Progress references content by stable lesson/exercise IDs and records
  `content_version`; content updates never delete progress (PROTECT FKs).

## 4. Attempts and assessments

- One row per attempt; `client_attempt_uuid` unique makes offline retries
  safe (DB). Submitted attempts are immutable; re-attempts are new rows.
- Scores are computed server-side from `QuestionAnswer`; client-sent scores
  are ignored (Service). One answer row per (attempt, question) (DB unique).
- Assessment pass/fail uses `pass_score_percent`; placement produces a CEFR
  estimate and recommendation, never a pass/fail. Timed assessments expire
  server-side (`status=expired`), not by client clock.

## 5. Vocabulary and SRS

- `UserVocabulary` unique per (user, vocabulary) (DB). Adding a word creates
  its `VocabularyReview` state + `ReviewSchedule` in one transaction.
- Every review appends an immutable `ReviewAnswer` (unique
  `client_answer_uuid`) and updates schedule/state atomically; the same
  offline answer applied twice is a no-op (DB + Service).
- The SRS algorithm (SM-2 vs FSRS, ADR-020) is a service behind an
  interface; schema stores grade, intervals, due times, and versioned
  algorithm state so algorithms can migrate with history intact.
- Missed items feed `MistakeEntry`; resolution requires a subsequent correct
  review/attempt (Service).

## 6. Gamification

- XP is an append-only ledger. `idempotency_key` unique (DB) prevents
  duplicate XP for the same completed activity — e.g.
  `lesson_complete:{user_id}:{lesson_id}` for first completion, attempt-UUID
  keys for repeatable awards with daily caps (Service).
- Balances/levels derive from the ledger; adjustments are reversal entries,
  never edits. Streak day boundaries use the user's timezone; freezes are
  consumed explicitly and recorded. League XP counts only ledger entries in
  the season window; leaderboard visibility honors privacy settings.

## 7. Subscription, entitlement, advertising

- Premium access is decided only by server-validated `UserEntitlement`
  windows (Service + Redis cache). Client purchase claims create a
  `PurchaseReceipt` in `pending`; entitlement is granted only after store
  verification. Receipt replay across accounts is blocked by unique
  (store, receipt_reference) (DB).
- Store webhooks/notifications are processed idempotently by unique
  `store_transaction_id` (DB). Refund/revocation revokes entitlement;
  expiry/grace follows store state in `Subscription`.
- No payment card details are stored anywhere. Amounts/currency are
  store-reported facts on `SubscriptionTransaction`.
- **BR-ADS-01 (DB):** `AdvertisementPlacement` check constraint
  `screen <> 'home_screen'` and placement keys may not target HomeScreen.
  Premium tiers are ad-free (`eligible_tiers`); frequency caps and rewarded
  reward caps are enforced in Service with `AdvertisementEvent`/
  `RewardedAdReward` counting; one reward per reward-earned event (DB
  one-to-one) plus unique idempotency key.

## 8. Teacher access

- `TeacherResource`, `LessonPlan`, and `AnswerKey` are visible only to users
  holding teacher/admin roles and, where course-scoped, an active
  `TeacherCourseAccess` (Service row-level checks + Admin permissions).
  Student serializers never include these models. Media for teacher
  resources lives in a restricted bucket with signed URLs issued only after
  the same check.

## 9. Community moderation

- Community is opt-in (`community_opt_in`), age/consent-gated per the
  unresolved child-safety decision, and moderated: reports create a queue,
  `ModerationAction` records every decision, content soft-deletes for audit.
  Rate limits, block/mute (`UserFollow.status`), and child-safety report
  priority are Service rules. No open unmoderated feed (Day 1 NG5).

## 10. Offline sync

- Every offline write carries a client UUID; `SyncOperation` receipt +
  domain idempotency keys make replays no-ops (DB). Conflicts resolve per
  data type (Day 2 §I.4): attempts/review answers are append-only (no
  conflict), progress takes max/best, settings last-writer-wins with device
  timestamp validation, entitlements are server-wins always.
- Downloaded content expires with entitlement/content version
  (`ContentDownload.expires_at`); expired packs are unusable offline.

## 11. Deletion

- Account deletion: revoke sessions/tokens, anonymize `User` PII, delete or
  anonymize profile/settings/privacy/language rows, private submissions and
  recordings, and community content per policy; retain financial/audit
  ledgers in anonymized form where legally required. Full design:
  [database_security_strategy.md](database_security_strategy.md).
- Content deletion is archival, not row deletion, while progress, attempts,
  or entitlements reference it (PROTECT FKs).
