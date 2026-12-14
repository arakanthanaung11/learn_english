# Content Versioning Strategy — Learn English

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


## 1. Model

Each `Course` has many `CourseContentVersion` rows; exactly one is
`published` at a time (partial unique index). Units and lessons carry a
`content_version` FK, so a published tree is an immutable snapshot: editing
published content means creating a new draft version, never mutating rows
learners are studying. Exercises/questions/vocabulary referenced by a lesson
follow the same rule through their lesson/version linkage and status
lifecycle.

Lifecycle for every content entity:
`draft → in_review → published → archived` (versions additionally
`superseded`). Only `published` content in the published version is served
to learners or included in offline packs.

## 2. Update flows

- **Lesson/exercise edit:** clone-on-write into the next draft version
  (copy unit/lesson rows with stable slugs, re-point sections/exercises),
  review, publish. Learner progress keyed by lesson identity is preserved by
  slug mapping: progress rows keep referencing the lesson they studied, and
  the service maps completion to the equivalent lesson (same unit+slug) in
  the new version for display/unlock purposes.
- **Audio replacement:** upload a new `MediaAsset`/`AudioAsset`, point the
  draft version at it, publish. Old assets remain until no published version
  or download references them, then lifecycle-expire from object storage.
- **Course restructure (add/remove/reorder lessons):** new version;
  `lessons_total` aggregates recompute; removed lessons keep their progress
  history (PROTECT) but leave the published tree.
- **Rollback:** re-publish the previous version (`supersedes` lineage);
  because versions are immutable, rollback is a pointer change, not a data
  restore. Downloads of the bad version expire via `ContentDownload`.

## 3. Progress preservation guarantees

1. Progress, attempts, review history, and XP reference stable entity IDs and
   record the `content_version` studied; publishing never deletes them.
2. Completion/mastery carry forward by slug equivalence; a learner never
   loses completion because content was edited.
3. If a lesson's substance changes materially, editors flag it in
   `change_summary`; the service may require re-study for mastery while
   keeping historical completion and XP (no XP clawback for content edits).
4. Offline packs pin a version; sync accepts attempts against superseded
   versions and maps them forward, so offline learners are never stranded.

## 4. Publishing workflow (Django Admin CMS)

Author (content_editor) drafts → reviewer (content_reviewer) approves →
publish action validates: license_status publishable, required media present
and approved, answer keys present for auto-graded questions, translations
for launch languages present or fallback accepted, no HomeScreen ad
placement involvement (BR-ADS-01 is structural, not editorial). Every
transition writes `AuditLog`. Scheduled publishing is a Celery Beat job
flipping version status at the appointed time.

## 5. Content migration

Bulk imports (initial catalog, licensed partner content) land as draft
versions with provenance (`source`, `license_status`) and are reviewed like
hand-authored content. Schema migrations and content migrations are separate:
schema via Django migrations (expand-contract), content via versioned import
jobs that are idempotent by slug+version.
