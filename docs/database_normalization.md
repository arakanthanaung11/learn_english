# Database Normalization — Learn English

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


## 1. Normal forms as applied here

### 1NF — atomic values, no repeating groups
Every column holds one value. Lists that are queried, joined, or constrained
are rows, not arrays: question options (`QuestionOption`), vocabulary tags
(M2M), dialogue lines, story sections, entitlements per plan. JSONField is
reserved for genuinely document-shaped data whose inner fields are never
joined or filtered relationally (exercise rendering `config`, achievement
`criteria`, derived `section_scores`, event `properties` with an allow-list).
If a JSON key starts being filtered in queries, it is promoted to a column or
table by migration — that is the standing rule.

### 2NF — no partial dependency on part of a key
All tables use a single-column UUID surrogate PK, so partial dependency on a
composite key cannot occur structurally. Natural composite uniqueness is
expressed as unique constraints (e.g. `UserVocabulary(user, vocabulary)`,
`LessonVocabulary(lesson, vocabulary)`, `ReviewStatistics(user, stat_date)`),
and every non-key attribute depends on the whole entity, not on one side of
those pairs: a learner's mastery lives on `UserVocabulary`, never on
`Vocabulary`; lesson ordering of a word lives on `LessonVocabulary`, never on
`Vocabulary`.

### 3NF — no transitive dependency
Facts are stored once, in the table they describe:
- Course title/category/level facts live on `Course`/`CourseCategory`/
  `CourseLevel`; `Unit` and `Lesson` reference them, never copy titles.
- Speaker identity lives on `AudioSpeaker`; `DialogueSpeaker` adds only the
  character role in one dialogue.
- Media file facts (object key, size, checksum, license) live on
  `MediaAsset`; domain tables hold only the FK.
- Plan pricing/product IDs live on `SubscriptionPlan`; `Subscription` stores
  store state, not copied prices. Transaction amounts live on
  `SubscriptionTransaction` because they are historical facts of that event.
- Language names/codes live on `Language`; preferences store FKs.
- User identity (email, password hash) lives on `User`; profile, settings,
  privacy, and language preferences are separate 1:1 tables so each can evolve
  and be permissioned independently.

## 2. Where denormalization is justified (and controlled)

Denormalization is allowed only as a *rebuildable cache* with a named source
of truth and a reconciliation job. MVP keeps this list short:

| Denormalized data | Source of truth | Reconciliation |
|---|---|---|
| `UserCourseProgress`, `UserUnitProgress` counters/percent | `UserLessonProgress` | Recompute on lesson completion; nightly Celery reconciliation |
| `UserExerciseProgress` best score/count | `ExerciseAttempt` | Update in attempt-grading transaction; rebuildable |
| `LearningStatistics`, `ReviewStatistics`, `UserActivitySummary` daily aggregates | Activity/attempt/review history | Nightly aggregation; late offline sync re-aggregates affected dates |
| `VocabularyReview.next_review_at` mirror | `ReviewSchedule.due_at` | Written in the same transaction as schedule change |
| `XPTransaction.balance_after` | Sum of ledger entries | Verified by ledger audit job; entry itself is immutable |
| `LeagueMembership.season_xp`, `LeaderboardSnapshot` | `XPTransaction` in window | Periodic Celery materialization; disposable |
| `CommunityPost.like_count/comment_count` | `PostReaction`/`PostComment` | Counter updates + periodic recount |
| `ReadingPassage.word_count`, `WritingSubmission.word_count` | Body text | Derived on save |
| `CourseAnalytics`, `ContentAnalytics` | Events/attempts | Daily aggregation |

Rules: caches never accept direct user writes; every cache names its rebuild
path; a cache disagreeing with its source of truth is a bug in the writer,
fixed by reconciliation, never by editing history.

## 3. Duplicate prevention

- Unique constraints on natural keys (slug, code, product IDs, token JTI,
  idempotency keys, client UUIDs) — see
  [database_models_specification.md](database_models_specification.md).
- Partial unique constraints for "one active X" rules (active role, active
  published content version, active daily plan, active goal per type).
- Idempotency keys on every offline/retryable write (attempts, review
  answers, sync operations, XP awards, rewarded-ad rewards, receipts).
- Content dedup via `MediaAsset.checksum_sha256` and
  `Vocabulary(normalized_lemma, part_of_speech, entry_type)`.
- Translations unique per (content, field, language); stale detection via
  `source_text_hash`.

## 4. Integrity maintenance

Foreign keys with deliberate `on_delete` (PROTECT for content/history, CASCADE
for owned children, SET_NULL for optional references), check constraints for
ranges and exactly-one-target rules, unique constraints above, and service-layer
validation for cross-row rules (level ordering, prerequisite cycles, mastery
thresholds). Detail: [database_business_rules.md](database_business_rules.md).
Transactions wrap multi-table writes (attempt + answers + progress + XP;
receipt + subscription + entitlement; review answer + schedule + state).
