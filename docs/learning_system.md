# Learn English — Learning System

| Field | Value |
|---|---|
| Status | Draft v0.1 — Day 1 specification, for owner review |
| Date | 2026-12-14 |
| Repository | `arakanthanaung11/learn_english` |
| Current baseline | Flutter counter demo only; no learning features implemented yet |
| Platform (Day 1 spec) | Flutter (Android + iOS), Material 3; Django REST API; PostgreSQL; Django Admin for content/operations |
| Scope of this document | How learning works: course selection, CEFR path, lessons, daily system, gamification, analytics, content quality. No code, no lesson content. |
| Companion docs | [PRD.md](PRD.md) · [SRS.md](SRS.md) · [product_vision.md](product_vision.md) · [feature_list.md](feature_list.md) · [application_pages.md](application_pages.md) · [monetization.md](monetization.md) · [technical_requirements.md](technical_requirements.md) · [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) |

> **Priorities, in order:** (1) content quality, (2) learning effectiveness,
> (3) retention. Gamification, ads, and monetization exist to serve these —
> never the reverse. Any mechanic that improves a retention metric while
> harming learning (e.g. rewarding speed over accuracy, punishing absence)
> is rejected by design.
>
> **Original content only.** All examples in this document are generic and
> original. No copyrighted educational content — textbook text, published
> course material, song lyrics, news articles, or exam questions — may be
> reproduced in lessons, exercises, or examples. IELTS Preparation and
> TOEFL Preparation use **original practice material only**: no reproduced
> exam questions, and no claim of affiliation with, or endorsement by, the
> owners of those exams (see §3.4 and [monetization.md](monetization.md)).
>
> **HomeScreen is ad-free.** The HomeScreen — where the daily plan, streak,
> and "continue learning" entry point live — **never displays
> advertisements**, for any tier, in any format. This is business rule
> **BR-ADS-01** in [monetization.md](monetization.md) §1 and is restated
> wherever the daily/home flow is described below (§7, §11).

---

## 1. Purpose and scope

This document specifies the learning system end to end: how a learner finds
a course, where they are placed on the CEFR path, what a lesson contains,
what they do each day, how progress is measured, and how content quality is
protected. It is written so that Flutter client work, Django REST API work,
and content authoring in Django Admin can each derive tasks from it without
re-deciding pedagogy.

In scope:

- Learning-science principles and how each maps to a concrete mechanic (§2).
- Course Selection System over the 15 shared categories (§3).
- CEFR Learning Path, Pre-A1 foundation plus A1–C2, and placement (§4).
- Lesson structure, exercise types, and mastery scoring (§5–§6).
- Daily Learning System: plan generation, goals, streaks, SRS review,
  notifications (§7).
- Gamification System: XP, levels, badges, leagues, challenges (§8).
- Progress tracking and learner analytics (§9).
- Content quality system and the teacher role (§10).
- Acceptance criteria, assumptions, and open questions (§11–§13).

Out of scope (covered elsewhere): pricing and ad placement rules in detail
([monetization.md](monetization.md)), page-by-page UI inventory
([application_pages.md](application_pages.md)), API/data-model contracts
([SRS.md](SRS.md), [technical_requirements.md](technical_requirements.md)),
and the full per-level outcome lists
([CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) — summarized, not
duplicated, in §4).

### 1.1 Shared conventions used throughout

**The 15 categories** (canonical names; used identically in every doc):

1. Everyday Communication
2. Vocabulary Builder
3. Grammar Foundations
4. Listening Comprehension
5. Speaking Fluency
6. Pronunciation Lab
7. Reading Comprehension
8. Writing Workshop
9. Business & Professional English
10. Travel & Survival English
11. Academic English
12. IELTS Preparation
13. TOEFL Preparation
14. Idioms, Phrasal Verbs & Natural Expressions
15. Culture, News & Media English

**Access tiers:** Free / Premium (subscription) / One-Time Purchase packs.
Entitlements per tier are defined in [monetization.md](monetization.md) §3;
this document only describes how locks and unlocks behave pedagogically.

**Levels:** Pre-A1 is a foundation track that feeds A1; the CEFR Learning
Path proper is A1–C2. Level outcomes are owned by
[CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) (Pre-A1–C2); §4 summarizes
them and links there rather than restating every outcome.

**Material 3** is the design system for all learner-facing surfaces;
component-level decisions belong to [application_pages.md](application_pages.md).

---

## 2. Learning-science principles

Five principles drive every mechanic below. Each row states the principle,
what it means in this product, and what we explicitly avoid.

| Principle | In this product | Avoid |
|---|---|---|
| **Spaced repetition** | Vocabulary, phrases, and grammar patterns resurface on an expanding schedule (§7.4) before they are forgotten; review is part of the daily plan, not an optional extra. | One-and-done lessons; massed drilling of the same item in one session counted as "learned". |
| **Retrieval practice** | Exercises ask the learner to recall/produce (type, speak, choose from memory) rather than re-read; hints cost mastery points but never block progress (§6). | Passive exposure counted as mastery; "tap to continue" screens with no recall. |
| **Interleaving** | Daily plans and unit reviews mix skills and topics (e.g. listening + vocabulary + grammar) once basics are introduced; blocked practice is used only for first introduction of a new pattern. | Whole weeks of a single exercise type; reviews sorted so every answer is predictable from the previous one. |
| **Comprehensible input** | Listening/reading material is pitched slightly above the learner's current level with support (transcript toggle, tap-for-meaning, slowed audio); new-item density per lesson is capped (§5.2). | Dumping native-speed, unsupported material on beginners; translating everything so no inference is practiced. |
| **Feedback** | Every exercise gives immediate, specific feedback: correct/incorrect, why, and the correct form; writing/speaking feedback is rubric-based (§5.4). Errors feed the SRS queue. | Bare "wrong, try again" with no explanation; delayed-only feedback; shaming language. |

Supporting stances:

- **Mastery over coverage.** Advancement requires demonstrated recall
  (§4.4, §6), not merely screens viewed. Learners may always revisit
  completed material; revisiting is never penalized.
- **Low-stakes failure.** Mistakes reduce a score, never remove earned XP,
  streaks, or access. There is no "lives/hearts" system that blocks
  learning after errors — that conflicts with priority (2).
- **Autonomy.** Learners choose goals, categories, daily target, and
  whether to join leagues (§8.5) or receive notifications (§7.5). The
  system recommends; it does not coerce.
- **Honest level claims.** In-app levels are course stages aligned to CEFR
  descriptors. The app must not claim a learner "is B1" (or an IELTS/TOEFL
  score) from in-app quizzes alone; see §4.5 and §9.3.

---

## 3. Course Selection System

### 3.1 Catalog model

- A **course** is a sequenced set of units; a **unit** is a themed set of
  lessons; a **lesson** is the atomic completable item (§5). Every course
  belongs to exactly one of the 15 categories (§1.1), declares a CEFR level
  range (e.g. A2–B1), a primary skill focus, an estimated total duration,
  and an access tier (Free / Premium / One-Time Purchase pack).
- The CEFR Learning Path (§4) is presented as the default "core course";
  category courses (e.g. Travel & Survival English) are complementary
  tracks that can be taken in parallel. Progress in any course feeds the
  same SRS queue, XP, and daily plan (§7) — there is one learner model,
  not one per course.
- Catalog data is authored/managed in Django Admin and served via the
  Django REST API; the client never hard-codes the catalog.

### 3.2 Browsing: by category, goal, and level

Learners can enter the catalog three ways, all landing on the same filtered
course list:

1. **By category** — the 15 categories as a browsable grid/list, each with
   course count, level range covered, and free/premium mix.
2. **By goal** — plain-language goals mapped to category + level filters,
   e.g. "Speak confidently every day" → Everyday Communication + Speaking
   Fluency; "Prepare for an English exam" → IELTS/TOEFL Preparation;
   "Use English at work" → Business & Professional English. Goal wording is
   original and must not imply guaranteed outcomes.
3. **By level** — Pre-A1, A1, A2, B1, B2, C1, C2 chips; defaulted to the
   learner's placed/current level (§4.5) but freely changeable.

**Filters** (combinable, clearable, with result count): category, CEFR
level, skill (listening/speaking/reading/writing/vocabulary/grammar/
pronunciation), access tier (Free / Premium / One-Time Purchase), duration
(short <2 h, medium 2–8 h, long >8 h — planning bands, TBD), and
"downloaded for offline" where applicable. Sort options: recommended
(default, §3.5), level ascending, shortest first, newest. Empty states
explain which filter to relax; they never dead-end into a paywall.

### 3.3 Course detail page

Each course detail view shows, before enrollment:

- Title, category, CEFR level range, primary skills, lesson/unit count,
  estimated hours, and access tier with lock state (§3.6).
- "What you will be able to do" — original can-do statements aligned to
  [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) outcome IDs, summarized.
- Unit/lesson outline (titles visible even when locked, so learners can
  judge value; locked lesson *content* is not readable).
- Prerequisites (e.g. "Assumes A1 core path or equivalent placement").
- Sample/preview lesson where the tier allows it (§3.6).
- For IELTS/TOEFL Preparation: the original-material disclaimer (§3.4),
  visible before purchase/enrollment, not buried in settings.

### 3.4 Exam-preparation courses (IELTS / TOEFL)

- All practice material is **original**, written for this app in the
  general format of timed skills practice. **No reproduced exam questions**,
  passages, or recordings from any real or published practice test.
- **No affiliation claim**: the app is not affiliated with, endorsed by, or
  approved by the owners of the IELTS or TOEFL exams, and course copy must
  say so plainly. Trademark names are used only descriptively to indicate
  the exam learners are preparing for.
- In-app scores are practice indicators only and must be labeled as such;
  they are not predicted official band/score results (§9.3).

### 3.5 Enrollment, switching, and recommendations

- **Enrollment** is one tap from course detail; a learner may be enrolled
  in multiple courses, with one designated **active course** driving the
  HomeScreen "continue" card and the new-content portion of the daily plan.
- **Switching** the active course is free and lossless: progress, SRS items,
  and XP are retained per course and globally. Un-enrolling hides a course
  from "My courses" but deletes nothing; re-enrolling restores state.
  Switching is never paywalled and never resets a streak.
- **Recommendations** ("Recommended for you") are rule-based at launch
  (no opaque ML required): placed level + stated goal + categories with
  recent activity + unfinished enrolled courses, in that priority order.
  Each recommendation shows a one-line reason ("Matches your A2 level and
  travel goal"). Recommendations must not recommend locked content without
  labeling its tier, and must not use dark patterns (fake scarcity,
  countdowns) — see paywall rules in [monetization.md](monetization.md) §7.
- Onboarding asks goal + self-assessed level (or placement, §4.5) and uses
  the answers only for initial recommendation and routing; both are
  editable later in profile/settings.

### 3.6 Free vs premium locks (learning behavior)

Entitlement definitions live in [monetization.md](monetization.md) §3.
Pedagogical rules for locks:

- Locked courses/lessons are **visible but not enterable**, with a clear
  tier badge (Premium / pack name) — never disguised as free.
- At least the first lesson (or a dedicated preview) of a locked course is
  playable free where content allows, so learners can judge quality before
  paying. Preview completion earns XP and feeds SRS like any lesson.
- Hitting a lock mid-path offers: continue with free content at the same
  level (always available — the core CEFR path must remain completable in
  some free form per level, exact split TBD), view Premium, or view the
  relevant one-time pack. It never blocks review of already-learned items:
  **SRS review of earned items is never locked** (§7.4).
- If a subscription lapses, previously completed lessons stay completed,
  SRS items stay reviewable, and progress/XP/streak are untouched; only
  new locked content closes. See grace/refund handling in
  [monetization.md](monetization.md) §6.

---

## 4. CEFR Learning Path (Pre-A1 foundation, A1–C2)

The core path is a single sequenced spine through the levels. Full
outcomes by skill, vocabulary/grammar spines, and exit criteria per level
are owned by [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md); the summaries
below are deliberately short and link there. Hours are **planning
assumptions** for content production and learner expectations — cumulative
guided-learning estimates, not promises; individual pacing varies widely.

### 4.1 Level summaries

| Level | Descriptor summary | Outcomes by skill (summary) | Typical units (examples, original) | Est. cumulative hours* |
|---|---|---|---|---|
| **Pre-A1** (foundation) | First words and survival phrases; heavy first-language support. | Listening: recognize greetings/numbers. Speaking: introduce self, name objects. Reading: signs, labels. Writing: copy/write name and simple words. | Greetings; Numbers & time; Family & home; Food basics | 30–60 |
| **A1** Beginner | Simple everyday communication about self and immediate surroundings. | Listening: slow, clear speech on familiar topics. Speaking: simple questions/answers, routines. Reading: short notices, messages. Writing: short sentences, forms. | Daily routines; Shopping; Directions; Weather & plans | 90–100 |
| **A2** Elementary | Routine tasks and familiar topics; simple past/future. | Listening: main points of short announcements. Speaking: describe experiences, make arrangements. Reading: short articles, emails. Writing: connected paragraphs, simple letters. | Travel basics; Health & appointments; Work & school; Stories in the past | 180–200 |
| **B1** Intermediate | Independent user: travel, work, opinions with reasons. | Listening: main points of clear standard speech. Speaking: narrate, explain plans, handle problems. Reading: straightforward factual texts. Writing: essays/letters with linked ideas. | Opinions & discussion; Media & technology; Jobs & interviews; Environment | 350–400 |
| **B2** Upper-intermediate | Fluent interaction; abstract and technical topics in own field. | Listening: extended argument, most media. Speaking: fluent, spontaneous, detailed viewpoints. Reading: articles/reports with stance. Writing: clear detailed text, pros/cons. | Business communication; Science & society; Culture & arts; Debate skills | 500–600 |
| **C1** Advanced | Flexible, effective academic/professional use; implicit meaning. | Listening: long, unstructured speech. Speaking: fluent, precise, well-structured. Reading: long complex texts. Writing: well-structured complex subjects. | Academic writing; Professional negotiation; Critical reading; Nuance & register | 700–800 |
| **C2** Mastery | Near-native precision, nuance, and register control. | Listening: virtually everything, incl. idiom. Speaking: precise shades of meaning. Reading: all forms incl. abstract/literary. Writing: complex reports/articles with style. | Advanced idiom & rhetoric; Specialized domains; Editing & precision | 1,000–1,200 |

\* Planning assumption only, consistent with
[CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) §2. Per-level incremental
hours are the difference between successive rows.

### 4.2 Entry criteria

- **Pre-A1:** none — open to every new learner.
- **A1:** Pre-A1 exit met (§4.3), **or** placement routing to A1 (§4.5),
  **or** learner self-selection with a soft warning (never a hard block;
  autonomy, §2).
- **A2–C2:** previous level exit met, or placement routing, or
  self-selection with soft warning. Category courses may state their own
  prerequisites (§3.3) but use the same soft-warning pattern.

### 4.3 Exit criteria and mastery threshold

A level is complete when **all** of the following hold:

1. Every core-path unit in the level is complete, with each lesson at
   least "completed" and the level's lessons averaging the mastery
   threshold in §6 (lesson mastery ≥80% by default).
2. A **level check** — a mixed, interleaved review sampling that level's
   outcome IDs across skills — is passed at ≥80% (threshold TBD after
   piloting; stored as server-side config, not hard-coded in the client).
3. No SRS item from the level is in a "struggling" state (repeated lapses)
   without at least one successful re-review; struggling items are
   surfaced in the daily plan rather than blocking silently.

Exit is recorded as "completed the A2 course stage" — not as certification
of CEFR attainment (§2, §9.3). Certificates, if offered, are TBD
([monetization.md](monetization.md) §3).

### 4.4 Unlock and progression rules

- Within the core path, units unlock sequentially: completing a unit's
  lessons unlocks the next unit. Completed lessons remain freely
  replayable forever.
- A lesson below mastery threshold still counts as completed for unlocking
  (no hard block), but is flagged "review recommended", its items enter
  SRS at a shorter interval, and the daily plan prioritizes it. This
  preserves momentum while protecting retention.
- **Level skipping:** placement (§4.5) may route a learner past whole
  levels; skipped levels' content remains browsable and playable, and
  their vocabulary can optionally be seeded into SRS as "already known"
  (learner confirms; never auto-failed later).
- Category courses unlock by their own unit sequence and do not gate the
  core path, nor vice versa.

### 4.5 Placement test design

Purpose: route a new (or returning) learner to the right starting point —
Pre-A1 foundation included — in one short sitting. It is a course-placement
aid, not a CEFR exam, and copy must say so.

- **Format:** adaptive, sectioned. Sections: vocabulary/grammar
  (selected-response + typed recall), listening (short original clips with
  comprehension items), reading (short original passages), and optional
  speaking/writing prompts where the platform supports scoring (otherwise
  self-assessment items, clearly labeled). No reproduced exam questions.
- **Adaptivity:** start at the learner's self-assessed level (default A1
  band); item difficulty steps up after correct streaks and down after
  errors, converging on a level estimate per skill. Target length
  15–25 items / ~10 minutes (TBD after piloting); a progress indicator and
  "stop and start at Pre-A1 instead" exit are always visible.
- **Scoring:** per-skill level estimate plus an overall routing level =
  the median skill level, capped so no skill is routed more than one level
  above its estimate (a strong reader with weak listening starts where
  listening can keep up, with skill courses recommended to balance).
- **Routing:** below A1 threshold → Pre-A1 foundation track; otherwise the
  routed level's first unit, with earlier levels open for browsing.
  Results screen explains the routing in plain language and offers
  "start one level lower/higher" overrides.
- **No ads, no paywall** anywhere in placement (forbidden surface,
  [monetization.md](monetization.md) §5.1); placement is free for all tiers.
- **Retake policy:** retake allowed after a cooldown (proposed 30 days,
  TBD) or after completing a level; retaking never deletes progress, XP,
  or SRS history — it only re-routes the recommended starting point, and
  the learner confirms before anything changes.
- **Integrity:** item bank is server-side (Django/PostgreSQL), items are
  sampled so retakes differ; answers are scored server-side. Placement
  results are stored with timestamp and item-set version for calibration
  (§10.4).

---

## 5. Lesson structure and exercise types

### 5.1 Standard lesson anatomy

A lesson targets 5–10 minutes (TBD by level; shorter at Pre-A1/A1) and
follows a consistent arc so learners always know where they are:

1. **Warm-up retrieval** (30–60 s): 2–3 SRS items due from earlier lessons.
2. **Introduction:** new items presented with audio, meaning support
   (first-language gloss at lower levels, fading as level rises — fade
   point TBD), and one original example each.
3. **Guided practice:** recognition → recall → production, in that order.
4. **Skill task:** one listening, reading, speaking, or writing task using
   the new items in context (comprehensible input, §2).
5. **Check:** short mixed quiz sampling the lesson's outcome IDs.
6. **Summary:** score, mastery state (§6), new items added to SRS, XP
   earned, and the next recommended step. No advertisement is shown during
   a lesson or its check; any post-lesson ad rules for the free tier are in
   [monetization.md](monetization.md) §5.1, and the HomeScreen the learner
   returns to is always ad-free (BR-ADS-01).

### 5.2 Content density guardrails

- New vocabulary/phrases per lesson: proposed cap ~5–8 at Pre-A1/A1,
  rising with level (exact caps TBD, enforced in Django Admin validation,
  §10.1).
- One new grammar pattern per lesson at lower levels; patterns recycle in
  later lessons before new ones stack.
- Every lesson declares outcome IDs
  ([CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) §1) and a CEFR level
  tag; untagged content cannot publish (§10.3).

### 5.3 Exercise types

| Type | Skill | Retrieval mode | Notes |
|---|---|---|---|
| Multiple choice (meaning/context) | Vocab/grammar/reading | Recognition | Distractors must be plausible and original; position randomized. |
| Typed recall (word/phrase) | Vocabulary/writing | Recall | Tolerant matching: case/punctuation-insensitive; spelling feedback distinguishes typo from wrong word. |
| Sentence building (word order) | Grammar/writing | Production | Tiles plus optional typing at higher levels. |
| Fill-in-the-blank (cloze) | Grammar/vocabulary | Recall in context | One target per blank at lower levels. |
| Listening: choose what you heard | Listening/pronunciation | Recognition | Original recorded/TTS audio; replay allowed, replay count not penalized. |
| Listening comprehension Q&A | Listening | Comprehension | Transcript available after answering, not before (toggle for accessibility, §9.4). |
| Reading comprehension Q&A | Reading | Comprehension | Original passages only; tap-for-meaning on selected words. |
| Matching pairs | Vocabulary | Recognition | Warm-up/review use; low mastery weight (§6). |
| Speak-and-repeat / read aloud | Pronunciation/speaking | Production | Speech scoring TBD; until reliable, scored as completion + self-check, never fake precision. |
| Guided speaking prompt | Speaking fluency | Production | Timed response to an original prompt; rubric feedback where available (§5.4). |
| Short writing task | Writing | Production | Sentence→paragraph by level; rubric feedback (§5.4). |
| Error correction | Grammar/writing | Analysis | "Find and fix the mistake" with explanation. |
| Flashcard review (SRS) | Vocabulary/phrases | Recall + self-grade | Feeds §7.4 scheduling. |

New exercise types require a mastery-weight and SRS-mapping decision (§6)
before shipping; an exercise that cannot be scored cannot gate progression.

### 5.4 Feedback rules

- Immediate per-item feedback: correct/incorrect, the correct form, and a
  one-line original explanation ("Use *went* for finished past time").
- Speaking/writing feedback is rubric-based (e.g. task completion,
  vocabulary range, grammar accuracy, fluency/pronunciation) with the
  rubric visible to the learner. Automated scores are labeled as
  automated; teacher review, where offered, is labeled as teacher review
  (§10.5). No score is presented with more precision than the method
  supports.
- Feedback language is encouraging and specific; never shaming, never
  comparative ("others did better") outside opt-in leagues (§8.5).

## 6. Mastery scoring

- Each exercise attempt produces a 0–1 item score; lesson score is the
  weighted mean, weights by retrieval mode: production > recall >
  recognition > matching (exact weights TBD, server-side config).
- **Hints** reduce the item score (proposed: hint use caps item at 0.5)
  but never zero it and never block completion.
- **Retries** within a lesson: first attempt counts for mastery; retries
  are for learning and can raise the lesson to at most the mastery
  threshold, not above it — mastery must reflect unaided recall.
- **Mastery states:** Not started → In progress → Completed (<80%) →
  Mastered (≥80%). Threshold is the §4.3 default, configurable per level.
- Item-level results (correct, hinted, lapsed) update SRS scheduling
  (§7.4) and the learner model (§9.1) immediately; scores are computed
  server-side (Django) so client tampering cannot fabricate mastery.
- Speed is never part of mastery. Timed modes, if any, are optional
  challenges (§8.6) and do not affect level progression.

---

## 7. Daily Learning System

The daily system answers one question on the HomeScreen: *"What should I
do today, and how long will it take?"* The HomeScreen shows today's plan,
streak, daily-goal progress, and the continue-learning entry point — and,
per **BR-ADS-01**, **never displays advertisements** (no format, no
placeholder, any tier; [monetization.md](monetization.md) §1). The daily
flow must be completable start-to-finish without encountering an ad on the
HomeScreen or inside any exercise.

### 7.1 Daily plan generation

Generated server-side (Django) each local day, cached for offline use, and
regenerated if the learner changes goal/active course. **Inputs:**

- Placed/current CEFR level and per-skill estimates (§9.1).
- Active course and next uncompleted lessons; enrolled courses.
- SRS due queue: count, ages, lapse history (§7.4).
- Daily goal (minutes/XP, §7.2) and typical session length/time of day.
- Recent performance: lessons below mastery, struggling items, skill
  balance over the last 7 days (interleaving, §2).
- Tier entitlements (locked content is never placed in the plan as if
  playable; a locked recommendation may appear only as a clearly labeled
  optional card, never as a required task).

**Plan composition (default mix, tunable server-side):**

| Slot | Share of goal | Source |
|---|---|---|
| Review (SRS due items) | ~40% | Due queue, oldest/most-lapsed first, capped (§7.4) |
| New lesson(s) | ~40% | Active course next lessons |
| Skill practice | ~20% | Weakest/recently neglected skill at current level |

Rules: review never exceeds the whole plan (new learning must remain
possible); if the due queue is empty, its share flows to new lessons; if
the learner is behind (large backlog), the plan says so honestly and
offers a catch-up mode rather than silently dropping items. Completing
the plan is celebrated; exceeding it is allowed and earns XP under the
same caps (§8.2). The plan is a recommendation — any lesson remains
startable directly from the catalog.

### 7.2 Daily goals

- Learner chooses a daily goal in **minutes** (proposed options 5 / 10 /
  15 / 20 / 30) with an equivalent XP target shown alongside (conversion
  TBD; XP is earned per §8.2, minutes are measured active learning time).
- Default suggestion: 10 minutes. Goal is changeable anytime; changes
  apply from the next day and never retroactively break a streak.
- Goal completion = reaching either the minute target or the XP target,
  whichever first (both are shown; neither is hidden).
- Rest days: learner may schedule planned rest days (e.g. weekends) that
  do not break streaks (§7.3). Learning on a rest day still earns XP.

### 7.3 Streaks and streak freeze

- A **streak day** = daily goal met, or any completed lesson/review
  session on a scheduled rest day is not required. Streak counts
  consecutive local-calendar days; timezone is the device's, with a
  grace window around midnight (proposed: activity before 04:00 local
  counts for the previous day if that day was unmet — TBD).
- **Streak freeze:** learners earn/hold freezes (proposed: 1 free freeze
  replenished weekly; additional freezes via rewards/premium TBD in
  [monetization.md](monetization.md)) that automatically cover a missed
  day, with a clear notice. Freezes are never sold in a way that pressures
  purchase at the moment of loss (no "your streak dies in 10 minutes"
  dark pattern).
- Streak loss is communicated neutrally ("Streak restarted — Day 1") with
  longest-streak preserved in profile. No XP, progress, or access is ever
  removed for missing days.

### 7.4 Review scheduling (SRS)

- Every vocabulary item, phrase, and grammar pattern the learner has met
  becomes an SRS card with state: new → learning → review → (lapsed →
  relearning). Cards are created from lessons, previews, and saved words.
- **Algorithm choice:** SM-2 (simple, well-understood, easy to implement
  in Django/PostgreSQL) vs FSRS (better retention prediction, more
  parameters, needs review-history data to fit). **Decision criteria:**
  implementation risk, data volume needed, explainability to learners,
  and measured retention in pilot. Launch decision TBD; the data model
  must store full review history (timestamp, grade, interval) so either
  algorithm — and a later migration — is possible without data loss.
- **Grading:** 4-point self/derived grade (Again / Hard / Good / Easy);
  exercise-derived grades map from item score + hint use (§6), flashcard
  grades are learner-reported after recall attempt.
- **Intervals (initial, SM-2-style):** learning steps minutes→1 day;
  review intervals expand multiplicatively (ease factor, floor/ceiling
  TBD); a lapse resets to a short relearning step without deleting the
  card's history. Maximum interval capped (proposed 180 days, TBD).
- **Due queue caps:** daily review cap tied to daily goal (proposed:
  reviews in plan ≤ ~2× goal minutes worth of cards; hard cap TBD).
  Overflow rolls to tomorrow ordered by overdue-ness and lapse count;
  the learner sees the true backlog count, never a hidden one.
- Review is **never paywalled for already-earned items** and never
  interrupted by ads; free-tier limits, if any, apply only to *new*
  content volume ([monetization.md](monetization.md) §3).

### 7.5 Notifications

- **Opt-in only**, requested after first value moment (first lesson
  completed), with per-type toggles in settings. Declining is one tap and
  is never re-asked more than once per app version (TBD).
- **Types:** daily-plan reminder (at learner-chosen time), streak-at-risk
  (only if goal unmet by evening and streak ≥3 days), review-due summary
  (folded into the daily reminder by default, not separate), achievement/
  league results (opt-in separately), teacher/content updates (rare).
- **Timing:** learner-chosen reminder time; **quiet hours** default
  22:00–07:00 local, learner-adjustable; nothing sends inside quiet hours.
- **Anti-spam caps:** max 1 learning reminder/day, max 3 notifications/day
  total, no notification on a day the goal is already met, automatic
  back-off after 3 ignored reminders (proposed), and instant respect of
  OS-level permission revocation. Notification copy is original, honest,
  and never guilt-based ("Your streak is disappointed in you" is banned).

### 7.6 Offline behavior (learning view)

Downloaded lessons/reviews (tier rules in
[monetization.md](monetization.md) §3) must be fully completable offline;
results queue and sync to Django on reconnect, with server-side scoring
reconciled then (§6). Streak/goal credit uses local completion time, not
sync time.

---

## 8. Gamification System

Gamification serves retention in service of learning (§2). Every mechanic
below is subordinate to the anti-farming and fairness rules in §8.7–§8.8.

### 8.1 Design rules

- Reward **learning behaviors**: completing lessons, recalling correctly,
  reviewing on schedule, finishing the daily plan, returning after a gap.
- Never reward raw time-in-app, ad watching as a learning substitute
  (rewarded-ad value exchange is bounded in
  [monetization.md](monetization.md) §5.4), or social pressure.
- All gamification is **opt-out-able** (§8.8) without losing learning
  features, progress, or access.

### 8.2 XP rules

Proposed earning table (values TBD, server-side config; client displays,
server awards):

| Action | XP (proposed) | Cap / condition |
|---|---|---|
| Complete a lesson (first time) | 10 | Once per lesson |
| Lesson mastered (≥80%, first time) | +5 bonus | Once per lesson |
| Replay a completed lesson | 2 | Max 3 replays/day earn XP |
| SRS review session (per 10 cards) | 5 | Daily review XP cap TBD |
| Daily plan completed | 10 | Once/day |
| Daily goal met | 5 | Once/day |
| Level check passed | 25 | Once per level |
| Placement completed | 10 | Once per placement |
| Writing/speaking task submitted | 8 | Daily cap TBD; quality bonus only from rubric, not length |
| Challenge/quest completed | 10–50 | Per §8.6; no repeat farming |
| Comeback bonus (return after ≥3 days away, complete plan) | 10 | Once per return; encourages return, never punishes absence |

**Earning caps & anti-farming:** total XP/day soft cap (proposed 200,
TBD) after which learning continues but XP pauses with a clear message;
identical repeated actions decay to zero; XP is computed server-side from
scored attempts (§6), so tapping through, scripting, or replay loops
cannot manufacture XP. XP is never removed for errors, absence, or
subscription lapse, and XP cannot be bought.

### 8.3 Learner levels

- XP accumulates into learner levels (Level 1, 2, 3, …) with a published
  XP-per-level curve (proposed: gently increasing, TBD). Learner level is
  a motivation marker only — it is **not** a CEFR level and UI copy must
  never confuse the two ("Level 12 learner · A2 course stage").
- Level-up is celebrated in-app; it unlocks cosmetics/badges only, never
  learning content (content unlocks by mastery/tier, §4.4/§3.6).

### 8.4 Badges

Badge catalog examples (original names; full catalog TBD). Each badge has
a visible criterion, progress indicator, and earned date; no hidden
badges that require spending.

| Badge (example) | Criterion (example) |
|---|---|
| First Steps | Complete first lesson |
| Week of Words | 7-day streak |
| Review Regular | Complete SRS reviews on 10 different days |
| Listening Ear | Complete 25 listening exercises |
| Brave Speaker | Submit 10 speaking tasks |
| Word Collector | 500 SRS cards in review state |
| Level Climber | Complete a CEFR course stage (§4.3) |
| Comeback Kid | Return after ≥7 days and complete a daily plan |
| Explorer | Complete lessons in 5 different categories |
| Exam Ready (practice) | Complete an IELTS/TOEFL practice course — labeled practice, §3.4 |

### 8.5 Leagues and leaderboards

- **Weekly cohorts:** opt-in learners are grouped into small cohorts
  (proposed ~30) of similar recent activity; ranking is by XP earned that
  week under the same caps (§8.2), resetting weekly. Promotion/relegation
  between league tiers (e.g. Bronze→Silver→Gold, names TBD) is cosmetic.
- Display names are learner-chosen pseudonyms; no real names, photos, or
  location required. Learners can leave/hide leagues anytime (§8.8);
  leaving never affects XP, streak, or progress.
- **Fairness:** premium and free learners earn XP at identical rates for
  identical learning; premium buys content/convenience, never leaderboard
  advantage. Cohort matching must not systematically pit new learners
  against veterans.

### 8.6 Challenges and quests

- **Daily quests** (e.g. "Review 20 cards", "Finish one listening
  lesson") drawn from the learner's actual plan — quests must point at
  useful learning, not busywork. Max 3/day (TBD).
- **Weekly/monthly challenges** (e.g. "5-day streak this week", category
  exploration) with badge/XP rewards under §8.2 caps.
- **Rewards** are cosmetic or convenience (badges, streak freezes §7.3,
  profile flair). Rewards never gate core learning content and are never
  randomized paid loot mechanics.

### 8.7 Anti-abuse and cheating

- Server-side scoring/XP (§6, §8.2); client-reported scores are advisory.
- Rate limits and anomaly checks: impossibly fast completions, replay
  loops, multi-account XP transfer (XP is non-transferable by design).
- League integrity: flagged accounts are removed from cohorts pending
  review; penalties affect gamification standing only, never learning
  access or earned progress, and are appealable via support.
- No mechanic rewards creating accounts, inviting under false pretenses,
  or watching ads beyond the bounded rewarded-ad rules in
  [monetization.md](monetization.md) §5.4.

### 8.8 Opt-out

Settings toggles: hide leagues/leaderboards, hide badges/XP displays,
disable challenge notifications. Opting out changes presentation and
social features only; underlying progress, SRS, and streak tracking for
the learner's own daily plan continue unless the learner also disables
reminders (§7.5).

---

## 9. Progress tracking and learner analytics

### 9.1 Learner model (server-side, PostgreSQL)

Per learner: placed level + per-skill estimates with confidence, course
enrollments and per-lesson mastery states, SRS card states and full review
history, daily goal/plan/streak state, XP/level/badges, and error patterns
by outcome ID. The model updates from scored attempts only (§6).

### 9.2 Learner-facing progress

- HomeScreen: today's plan, goal progress, streak, continue card —
  ad-free always (BR-ADS-01).
- Progress view: CEFR course stage and unit map, per-skill bars (with
  "estimate" labeling), words/phrases learned and due, study calendar,
  XP/level, badges, longest streak.
- Weekly summary (in-app; notification only if opted in): minutes, lessons,
  review retention rate, one suggested focus. Summaries describe the
  learner's own data only; no peer comparison outside opt-in leagues.

### 9.3 Honesty rules for analytics

- Skill/CEFR displays are labeled course-stage estimates; IELTS/TOEFL
  practice scores are labeled practice indicators (§3.4). No predicted
  official scores, no certification claims.
- Retention/accuracy figures show their basis ("based on your last 100
  reviews") and are hidden until enough data exists.

### 9.4 Accessibility in learning flows

Material 3 components with scalable text, sufficient contrast, captions/
transcripts for audio (available without penalty, §5.3), no color-only
correct/incorrect signaling, and full function without audio (visual
alternatives) and without microphone (speaking tasks skippable with an
equivalent non-speaking path that does not block progression).

### 9.5 Product analytics (privacy-respecting)

Aggregate, anonymized funnel/retention/content-quality metrics (lesson
completion, item difficulty, lapse rates) to improve content (§10.4).
No sale of learner data; no ad-targeting profiles built from learning
behavior. Consent and data handling follow
[monetization.md](monetization.md) §5.5 and
[technical_requirements.md](technical_requirements.md).

---

## 10. Content quality system

Content quality is priority (1). This section is the contract content must
meet before any learner sees it; authoring happens in Django Admin with
role-based permissions (§10.5).

### 10.1 Authoring standards

- **Original material only.** Every text, dialogue, passage, example, and
  exercise is written for this app. No copied textbook/course/exam/news
  content; no lyrics; no paraphrase-close-enough-to-infringe. Authors
  attest originality per item; sources for factual claims are recorded.
- Each lesson declares: category (one of the 15), CEFR level, outcome IDs,
  target items within density caps (§5.2), exercise set with answer keys
  and explanations (§5.4), audio script/recording, and first-language
  support where the level requires it.
- Language standard: clear, natural, internationally intelligible English;
  variety (e.g. US/UK spelling) chosen per course and applied consistently
  (choice TBD); potentially sensitive examples reviewed for cultural
  appropriateness for the target learners.
- IELTS/TOEFL Preparation content additionally follows §3.4: original
  practice material, no reproduced questions, no affiliation claim.

### 10.2 Review workflow (summary)

Draft (author) → language review (accuracy/naturalness) → pedagogy review
(level fit, outcome coverage, exercise quality) → audio check → publish.
No author publishes their own unreviewed work. Published content is
versioned; corrections create a new version so learner history and item
statistics remain interpretable. Urgent error fixes can unpublish an item
immediately without breaking in-progress lessons (item is swapped/skipped
gracefully).

### 10.3 CEFR tagging

Every lesson, exercise, SRS card template, and placement item carries a
CEFR level tag and at least one outcome ID from
[CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md). Django Admin validation
blocks publishing untagged content. Coverage reports (outcomes × lessons)
are reviewed before a level is declared complete.

### 10.4 Difficulty calibration

- Item statistics (facility, discrimination, lapse rate, hint rate) are
  reviewed after sufficient attempts (threshold TBD); items far outside
  their tagged level are re-tagged, revised, or retired.
- Placement item bank is calibrated separately (§4.5); routing accuracy is
  checked against subsequent lesson performance.
- Calibration changes are versioned and never retroactively alter a
  learner's earned mastery/XP.

### 10.5 Teacher role in the learning system

- **Content teachers/authors:** create and review content in Django Admin
  under §10.1–§10.2; roles separate author, reviewer, and publisher.
- **Feedback teachers (where offered):** review speaking/writing
  submissions against the published rubric (§5.4), with turnaround targets
  and tier availability TBD in [monetization.md](monetization.md) §3.
  Teacher feedback is labeled as such; automated feedback is never passed
  off as teacher feedback.
- **Learner support:** teachers/moderators triage report-error submissions
  (§10.6) and content questions; they cannot see learners' payment data or
  alter XP/mastery except through a logged correction process.
- Teacher accounts are staff accounts in Django Admin, never shared
  learner accounts; all content actions are audit-logged.

### 10.6 Learner feedback and report-error

Every lesson/exercise has a "Report a problem" action (wrong answer,
unclear explanation, audio issue, typo, other) with optional comment.
Reports queue in Django Admin with item version attached; confirmed errors
are fixed under §10.2 and, where an error affected scoring, affected
attempts are corrected (mastery/XP adjusted upward only). Learners who
reported a confirmed error get a thank-you notice (and optionally a badge,
§8.4 — never XP farming via reports).

---

## 11. Acceptance criteria (major systems)

Each criterion is testable against the built app/API; IDs are referenced
from [SRS.md](SRS.md) and [feature_list.md](feature_list.md).

**Course selection**
- [ ] AC-CS-01: Catalog browsable by each of the 15 categories, by goal,
  and by level (Pre-A1–C2), with combinable filters and clear empty states.
- [ ] AC-CS-02: Course detail shows level range, outcomes summary, outline,
  tier/lock state, and (for IELTS/TOEFL) the original-material disclaimer
  before enrollment/purchase.
- [ ] AC-CS-03: Enroll, switch active course, un-enroll/re-enroll with zero
  loss of progress, SRS items, XP, or streak.
- [ ] AC-CS-04: Locked content is labeled, preview lesson playable where
  offered, and SRS review of earned items is never locked.

**CEFR path and placement**
- [ ] AC-CEFR-01: Core path sequences Pre-A1 → A1 → … → C2 with unit
  unlock, replay, and below-mastery "review recommended" behavior (§4.4).
- [ ] AC-CEFR-02: Level completion requires units complete + level check
  ≥ threshold + struggling-item rule (§4.3); copy says "course stage",
  never certification.
- [ ] AC-PLACE-01: Adaptive placement routes to Pre-A1 or the correct
  level band, explains routing, allows ±1 level override, is free, and
  shows no ads/paywall.
- [ ] AC-PLACE-02: Retake respects cooldown and never deletes progress.

**Lessons and mastery**
- [ ] AC-LESSON-01: Lessons follow §5.1 anatomy; every exercise gives
  immediate explanatory feedback; no ads during lessons/checks.
- [ ] AC-MASTERY-01: Mastery scoring follows §6 (hint cap, retry cap,
  server-side computation, speed excluded).

**Daily system**
- [ ] AC-DAILY-01: Daily plan generated from §7.1 inputs with review/new/
  skill mix; locked content never appears as a required task.
- [ ] AC-DAILY-02: **HomeScreen displays no advertisements in any format,
  for any tier, including no empty ad placeholder (BR-ADS-01,
  [monetization.md](monetization.md) §1)** — verified for Free, Premium,
  and One-Time Purchase accounts, online and offline.
- [ ] AC-DAILY-03: Daily goal (minutes/XP), rest days, streak, and streak
  freeze behave per §7.2–§7.3 across timezone/midnight boundaries.
- [ ] AC-SRS-01: SRS scheduling, grading, due-queue caps, and backlog
  display follow §7.4; review history is fully stored for algorithm
  migration.
- [ ] AC-NOTIF-01: Notifications are opt-in, respect quiet hours and caps,
  and never send after goal completion (§7.5).

**Gamification**
- [ ] AC-GAME-01: XP earning/caps/anti-farming per §8.2; XP cannot be
  bought, transferred, or removed for absence/errors.
- [ ] AC-GAME-02: Badges, weekly league cohorts, and quests per
  §8.4–§8.6; free and premium earn XP at identical rates.
- [ ] AC-GAME-03: Full opt-out of leagues/badges/challenges without
  losing learning features (§8.8).

**Progress, content quality, teachers**
- [ ] AC-PROG-01: Progress views label estimates honestly (§9.3); weekly
  summary uses only the learner's own data.
- [ ] AC-CONTENT-01: Untagged (CEFR/outcome) or unreviewed content cannot
  publish; report-error flow queues, fixes, and corrects scoring (§10).
- [ ] AC-TEACHER-01: Author/reviewer/publisher roles are separated and
  audit-logged; teacher vs automated feedback is always labeled (§10.5).

## 12. Assumptions

- A1: Day 1 stack is Flutter (Android+iOS, Material 3) + Django REST +
  PostgreSQL + Django Admin; current repo is a Flutter counter demo, so
  everything here is specification, not description of built behavior.
- A2: Learners are primarily self-directed; first-language support is
  needed at Pre-A1/A1 and fades with level (fade point TBD).
- A3: Hours, XP values, caps, thresholds, and intervals marked TBD/proposed
  are planning assumptions to be tuned by pilot data, stored as server
  config where noted.
- A4: Speech recognition/scoring quality is unproven; speaking tasks ship
  with completion/self-check scoring until rubric scoring is reliable.
- A5: Content is produced original, in-house or commissioned with rights
  assigned; no licensed third-party course content is assumed.
- A6: Companion docs ([SRS.md](SRS.md), [product_vision.md](product_vision.md),
  [feature_list.md](feature_list.md), [application_pages.md](application_pages.md),
  [technical_requirements.md](technical_requirements.md)) are being written
  in parallel; cross-references assume their planned scope.

## 13. Open questions

- Q1: SRS algorithm — SM-2 vs FSRS at launch (§7.4 decision criteria)?
- Q2: Mastery/level-check thresholds after piloting (§4.3, §6)?
- Q3: Free-tier content split per level and daily caps — decided with
  [monetization.md](monetization.md) §3, must keep core path completable.
- Q4: English variety (US/UK/mixed-by-course) and first-language fade point?
- Q5: Speaking/writing feedback: automated, teacher, or hybrid — and tier
  availability/turnaround (§10.5)?
- Q6: Certificates for course-stage completion — offered or not, wording?
- Q7: League cohort size, tier names, and minor-safety rules if younger
  learners are admitted (see age/consent in
  [monetization.md](monetization.md) §5.5)?
- Q8: Notification defaults (reminder time, back-off) after pilot data?
