# Database i18n Strategy — Learn English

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


## 1. Two different problems

- **UI localization** (buttons, labels, system messages): Flutter ARB files
  in the app, not the database. The DB stores only the user's chosen
  `ui_language`.
- **Learning-content localization** (course/lesson titles, instructions,
  grammar explanations, vocabulary meanings): database content, designed
  below. English is the base/target language; Myanmar is the first
  explanation language; future languages are data (`Language` rows), never
  new tables per language.

## 2. Storage pattern

Base-language (English) text lives on the content row itself
(`Course.title`, `Lesson.title`, `ExerciseInstruction.instruction_text`,
`GrammarRule.explanation`, ...). Translations live in one generic
`ContentTranslation` table keyed by (content_type, content_id, field_name,
language) with lifecycle status and `source_text_hash` for staleness
detection. Vocabulary is the exception: `VocabularyTranslation` is dedicated
because translations attach to senses (`VocabularyDefinition`), not just the
entry. UI strings never enter either table.

Why not JSONB-per-field or a column per language: JSONB translations cannot
be uniquely constrained, lifecycle-managed, or queried per language cleanly;
per-language columns require migrations for every new language and duplicate
the course tree. The translation-table pattern adds one join, served by the
unique index and Redis/CDN caching of published catalog payloads.

## 3. Fallback and serving rules

1. Requested explanation language, if a `published` translation exists.
2. That language's `fallback_language` chain (`Language.fallback_language`).
3. Base English text.
Stale translations (source hash mismatch) are served only if no better
option exists and are queued for re-translation; editors see staleness in
Admin. Offline packs bundle base text + the learner's explanation language
only, keeping pack size bounded.

## 4. What is translated, what is not

Translated: catalog titles/descriptions, lesson/section titles and
instructional body, exercise instructions, grammar explanations and common
mistakes, vocabulary meanings/examples glosses, dialogue/story glosses,
achievement/challenge text, notification templates.
Not translated: the English learning material itself (passages, dialogue
lines, example sentences stay English — they are the subject), answer keys,
user-generated content, proper names of licensed series.

## 5. Language registry and preferences

`Language` rows carry BCP-47 code, RTL flag, UI/content support flags, and
fallback. `UserLanguagePreference` stores UI language, explanation language,
and target language separately — a learner may use an English UI with Myanmar
explanations. Adding a language = seed a `Language` row, translate content,
ship ARB files; no schema change.
