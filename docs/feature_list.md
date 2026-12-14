# Learn English — Feature List

> **Status:** Day 1 specification (documentation only). No feature described here is
> implemented yet. The current codebase is the stock Flutter counter demo only.
> This document defines *what* will be built; it must not be read as a claim that
> any feature exists today.
>
> **Platforms:** Flutter (Android + iOS) · Django REST Framework API ·
> PostgreSQL · Django Admin as the content-management system (CMS).
> Development backend runs at `127.0.0.1:8000`.
>
> **Design:** Material 3, premium-quality UI.
>
> **Product priorities, in order:** (1) content quality, (2) learning
> effectiveness, (3) learner retention. Monetization never overrides these.
>
> **Levels:** CEFR A1–C2, plus a Pre-A1 foundation track that feeds into A1.
>
> **Tiers:** Free / Premium (subscription) / One-Time Purchase packs.
> All prices are **TBD** — no price in this document is final.

## Related documents

- [PRD.md](PRD.md) — product requirements
- [SRS.md](SRS.md) — software requirements specification
- [product_vision.md](product_vision.md) — vision and positioning
- [application_pages.md](application_pages.md) — page inventory and page specs
- [learning_system.md](learning_system.md) — pedagogy, SRS, gamification detail
- [monetization.md](monetization.md) — ads, premium, and purchase detail
- [technical_requirements.md](technical_requirements.md) — stack and architecture
- [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) — curriculum mapping

---

## 1. Global rules that apply to every feature

These rules are not optional extras; a feature is not "done" until it satisfies
them.

1. **Four UI states, always.** Every feature and page defines and implements
   **loading** (skeleton or progress indicator, never a blank screen),
   **empty** (a helpful explanation plus a next action), **success**, and
   **error** (plain-language message, retry where retry can help, no raw
   stack traces or HTTP codes shown to learners).
2. **Secure authentication.** Passwords are hashed server-side by Django;
   tokens are stored in platform secure storage; auth endpoints are
   rate-limited; sessions can be revoked. No feature may bypass auth checks
   on the server — client-side hiding is not access control.
3. **No fake implementations.** No placeholder buttons that do nothing, no
   hard-coded "sample" progress presented as real data, no mock scores. If a
   capability is not ready, it is not shipped in the UI. Development seed
   content must be clearly generic and must never be presented as finished
   curriculum.
4. **No copyrighted content.** All lessons, texts, dialogues, word lists,
   example sentences, images, and audio must be original or properly
   licensed. Examples in this document are generic and original. No text,
   questions, or media may be copied from textbooks, exam papers, websites,
   or other apps. IELTS/TOEFL preparation teaches skills and formats in
   original material; it never reproduces real or leaked exam content.
5. **HomeScreen never displays advertisements.** See §11.1 — this is a hard
   product rule with its own feature ID and acceptance criteria.
6. **Accessibility by default.** Features must work with screen readers,
   large text, sufficient contrast, and reduced-motion settings (see §14).
7. **Offline honesty.** If content needs a connection and none is available,
   the app says so and offers downloaded content instead of failing silently.
8. **Prices TBD.** Anywhere a price will appear, the value comes from the
   store / backend configuration at runtime; nothing is hard-coded from
   this document.

### Priority and tier legend

| Label | Meaning |
|---|---|
| **MVP** | Required for first public release |
| **Phase 2** | First major update after MVP |
| **Phase 3** | Later expansion; spec'd now so architecture allows it |
| **Free** | Available to all registered learners (some content ad-supported) |
| **Premium** | Requires an active Premium subscription |
| **One-Time** | Unlocked by a one-time purchase pack; owned permanently |
| **Free/Premium** | Core version free; full version Premium |

Feature IDs are stable: `F-01`, `F-02`, … IDs are never reused, even if a
feature is dropped; dropped features are marked *Withdrawn*.

---

## 2. Account & Onboarding

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-01 | Splash and session restore | MVP | Free |
| F-02 | Onboarding carousel (value, method, goal-setting) | MVP | Free |
| F-03 | UI language selection (interface language ≠ learning language) | MVP | Free |
| F-04 | Registration (email + password) | MVP | Free |
| F-05 | Login (email + password) | MVP | Free |
| F-06 | Forgot / reset password via email link | MVP | Free |
| F-07 | Email verification | MVP | Free |
| F-08 | Social sign-in (Google / Apple) | Phase 2 | Free |
| F-09 | Placement test (adaptive, CEFR-estimating) | MVP | Free |
| F-10 | Placement result and recommended starting level | MVP | Free |
| F-11 | Goal setting (reason for learning, daily goal minutes/XP) | MVP | Free |
| F-12 | Guest / try-before-register mode | Phase 2 | Free |
| F-13 | Profile (name, avatar, level, streak, XP) | MVP | Free |
| F-14 | Edit profile | MVP | Free |
| F-15 | Account deletion (in-app, complete) | MVP | Free |
| F-16 | Session management (sign out, sign out everywhere) | MVP | Free |
| F-17 | Re-take placement test / change level manually | Phase 2 | Free |

### Acceptance criteria (major features)

**F-04 / F-05 — Registration and login**

- Invalid email format and weak passwords are rejected with specific,
  plain-language messages before any network call.
- Wrong credentials show one generic error ("Email or password is
  incorrect") that does not reveal whether the account exists.
- Repeated failed logins are rate-limited server-side; the UI explains the
  wait instead of spinning.
- Loading state disables the submit button (no duplicate submissions);
  network failure offers retry and preserves typed input (except password
  fields, which are cleared on failure).
- After login, the learner lands on HomeScreen with their real progress —
  never demo data.

**F-07 — Email verification**

- Unverified accounts can learn, but purchases and account-recovery changes
  require a verified email (final policy: see Open Questions).
- Resend is rate-limited; the UI shows when resend becomes available.
- Expired or already-used verification links land on a clear error state
  with a "send a new link" action.

**F-09 / F-10 — Placement test**

- The test adapts difficulty based on answers and stops once the CEFR
  estimate (Pre-A1, A1, A2, B1, B2, C1, C2) is confident or a maximum
  question count is reached.
- Learners may skip the test and start at Pre-A1/A1; skipping is presented
  as a normal choice, not a failure.
- The result screen explains what the level means, shows the recommended
  course/path, and lets the learner accept or choose a different level.
- Placement items are original content authored in the CMS; no item is
  copied from any published test.
- Interrupted tests (app closed, connection lost) resume or restart
  cleanly — never a half-saved result presented as final.

**F-15 — Account deletion**

- Deletion is reachable in-app without contacting support, requires
  re-authentication, explains exactly what is deleted, and is honoured
  server-side (personal data removed or anonymised per policy).
- Active subscriptions are explained (deletion does not cancel a store
  subscription; the learner is told how to cancel) before confirmation.

---

## 3. Learning Content & the 15 Categories

Content is authored in Django Admin (CMS), stored in PostgreSQL, and served
by the Django REST API. The catalogue has **exactly 15 categories**. Adding,
removing, merging, or renaming a category is a product decision that must be
recorded here and in [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) before
implementation.

### 3.1 Category taxonomy

| # | Category | Purpose | Example content types (generic, original) | CEFR range | Main skills | Gating sketch |
|---|---|---|---|---|---|---|
| 1 | Everyday Communication | Handle daily-life situations with confidence | Short dialogues (shopping, introductions, appointments), functional phrases, role-play prompts | Pre-A1–B2 | Speaking, listening, vocabulary | Core free; advanced scenario packs Premium |
| 2 | Vocabulary Builder | Grow and retain useful words systematically | Themed word sets, flashcards, example sentences, collocation drills | Pre-A1–C2 | Vocabulary, reading | Starter sets free; full library Premium; themed packs One-Time |
| 3 | Grammar Foundations | Understand and use grammar accurately | Rule explanations with original examples, gap-fill, sentence building, error correction | A1–C1 | Grammar, writing | Core free; advanced units Premium |
| 4 | Listening Comprehension | Understand spoken English at natural speed | Short audio dialogues/monologues with questions, dictation, transcript study | A1–C2 | Listening | Sample lessons free; full library Premium |
| 5 | Speaking Fluency | Speak more, hesitate less | Guided speaking prompts, shadowing, timed responses, conversation starters | A1–C2 | Speaking, pronunciation | Prompts free; feedback features Premium (Phase 2+) |
| 6 | Pronunciation Lab | Sound clear and be understood | Sound-by-sound drills, minimal pairs, word stress, intonation patterns | Pre-A1–C1 | Pronunciation, listening | Basics free; full lab Premium |
| 7 | Reading Comprehension | Read faster and understand more | Short original articles/stories with questions, skimming/scanning drills | A1–C2 | Reading, vocabulary | Sample texts free; full library Premium |
| 8 | Writing Workshop | Write clearly for real purposes | Guided paragraphs, emails/messages, sentence combining, editing exercises | A2–C2 | Writing, grammar | Guided basics free; feedback/rubrics Premium (Phase 2+) |
| 9 | Business & Professional English | Communicate at work | Meeting phrases, email writing, presentations, interviews, workplace vocabulary | B1–C2 | Speaking, writing, listening | Intro free; full course Premium; industry packs One-Time |
| 10 | Travel & Survival English | Get by anywhere in English | Airport/hotel/restaurant dialogues, directions, emergencies, essential phrases | Pre-A1–B1 | Speaking, listening | Essentials free; full pack One-Time or Premium |
| 11 | Academic English | Succeed in study contexts | Lecture listening, academic vocabulary, essay structure, note-taking | B1–C2 | Reading, writing, listening | Intro free; full course Premium |
| 12 | IELTS Preparation | Build IELTS skills with original practice material | Skill drills for listening/reading/writing/speaking formats, strategy lessons, mock-style practice (original items only) | B1–C2 | All four skills | Strategy intro free; full prep Premium and/or One-Time pack |
| 13 | TOEFL Preparation | Build TOEFL skills with original practice material | Skill drills for reading/listening/speaking/writing formats, strategy lessons, mock-style practice (original items only) | B1–C2 | All four skills | Strategy intro free; full prep Premium and/or One-Time pack |
| 14 | Idioms, Phrasal Verbs & Natural Expressions | Sound natural, understand natives | Idiom sets with original example dialogues, phrasal-verb drills, register notes | B1–C2 | Vocabulary, speaking, listening | Sample sets free; full library Premium; themed packs One-Time |
| 15 | Culture, News & Media English | Understand English in the real world | Original short explainers on customs/media, headline reading, discussion prompts | B1–C2 | Reading, listening, speaking | Sample lessons free; full library Premium |

Notes on the taxonomy:

- **Pre-A1** is a foundation track (alphabet/sounds, first words, survival
  phrases) that feeds into A1; it appears in categories 1, 2, 6, and 10
  above and as the start of the main learning path.
- Every category must declare its CEFR range per course/unit in the CMS;
  the app never guesses a level.
- Gating in the table is a *sketch*. The binding rules live in
  [monetization.md](monetization.md); the client always asks the server
  what the learner may access.

### 3.2 Content features

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-18 | Category browse (all 15 categories, with level filters) | MVP | Free |
| F-19 | Course catalogue within a category | MVP | Free to browse |
| F-20 | Course detail (syllabus, level, skills, outcomes, gating) | MVP | Free to view |
| F-21 | Learning path / unit map (sequenced units and lessons) | MVP | Free/Premium |
| F-22 | CEFR level filter and "right for my level" recommendation | MVP | Free |
| F-23 | Skill filter (listening / speaking / reading / writing / grammar / vocabulary / pronunciation) | Phase 2 | Free |
| F-24 | Content versioning and updates from CMS (no app update needed) | MVP | — (platform) |
| F-25 | Content quality workflow (draft → review → published) in CMS | MVP | — (admin) |
| F-26 | Audio playback for lessons (play/pause, speed control, transcript) | MVP | Free/Premium |
| F-27 | Downloadable lesson media for offline use | Phase 2 | Premium (see §8) |
| F-28 | New-content badges ("New", "Updated") driven by CMS dates | Phase 2 | Free |

### Acceptance criteria (major features)

**F-18 / F-19 / F-20 — Browse and course detail**

- All 15 categories are listed with correct names; a category with no
  published content shows an honest empty state ("Coming soon" only if
  genuinely planned) rather than fake courses.
- Locked (Premium/One-Time) content is clearly labelled *before* the
  learner taps into it; tapping locked content explains the options
  (subscribe, buy pack, or keep learning free) without a dead end.
- Loading uses skeletons; a failed catalogue load shows error + retry and
  does not clear previously loaded content.

**F-21 — Learning path**

- The path shows completed, current, and upcoming units; locked-by-sequence
  and locked-by-tier are visually distinct and explained.
- Progress shown on the path always matches server progress after sync;
  offline completions reconcile without double-counting XP.

---

## 4. Lesson & Exercise Engine

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-29 | Lesson player (teach → practice → check flow) | MVP | Free/Premium |
| F-30 | Exercise player (one exercise at a time, immediate feedback) | MVP | Free/Premium |
| F-31 | Multiple choice (text and image options) | MVP | Free/Premium |
| F-32 | Gap-fill / cloze (type or choose the missing word) | MVP | Free/Premium |
| F-33 | Matching pairs (word ↔ meaning/image) | MVP | Free/Premium |
| F-34 | Sentence building (order the words) | MVP | Free/Premium |
| F-35 | Listening questions (audio + comprehension check) | MVP | Free/Premium |
| F-36 | Dictation (type what you hear) | Phase 2 | Premium |
| F-37 | Flashcard review (know / don't know, feeds SRS) | MVP | Free/Premium |
| F-38 | Speaking prompt (record and play back own voice) | MVP | Free/Premium |
| F-39 | Speech recognition scoring of spoken answers | Phase 2 | Premium |
| F-40 | Pronunciation drill (listen, repeat, compare) | MVP | Free/Premium |
| F-41 | Reading passage with questions | MVP | Free/Premium |
| F-42 | Guided writing (prompt, word bank, model answer after attempt) | MVP | Free/Premium |
| F-43 | Writing feedback (rubric-based; automated or human) | Phase 3 | Premium |
| F-44 | Error correction (find and fix the mistake) | Phase 2 | Free/Premium |
| F-45 | True/false and yes/no comprehension checks | MVP | Free/Premium |
| F-46 | Timed challenge mode (optional, never required to progress) | Phase 2 | Free/Premium |
| F-47 | Hints (limited, explained; hint use recorded for analytics) | MVP | Free |
| F-48 | Explanations after every answer (why right/wrong) | MVP | Free |
| F-49 | Lesson result screen (score, XP, new words, next step) | MVP | Free |
| F-50 | Resume an interrupted lesson where the learner left off | MVP | Free |
| F-51 | Hearts/lives or mistake limits | Phase 2 | Free — *decision required; see Open Questions* |
| F-52 | Skip / "I already know this" with a check question | Phase 2 | Free |

### Acceptance criteria (major features)

**F-29 / F-30 — Lesson and exercise players**

- **No advertisements of any format appear inside the lesson or exercise
  player** (see §11); focus screens are ad-free for every tier.
- Every exercise gives immediate, specific feedback with an explanation
  (F-48); "Wrong" alone is never sufficient.
- Progress within a lesson is visible; leaving mid-lesson asks to confirm
  and preserves progress for resume (F-50).
- Audio exercises handle missing/failed audio with a clear error and a
  retry; a lesson never becomes impossible because one asset failed.
- Answers are checked server-side where feasible so progress/XP cannot be
  fabricated by a modified client; offline answers queue and sync.

**F-49 — Lesson result**

- Shows score, XP earned, words learned/reviewed, streak effect, and one
  clear next action (next lesson, review, or home).
- Result numbers match what was recorded on the server; if sync is
  pending, the screen says so instead of presenting unsynced numbers as
  final.

---

## 5. Daily Learning & Review (SRS)

Summary only — the full model (intervals, grading, daily-plan generation)
lives in [learning_system.md](learning_system.md).

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-53 | Daily plan (today's lessons, review, and goal in one list) | MVP | Free |
| F-54 | Daily goal (minutes and/or XP, learner-adjustable) | MVP | Free |
| F-55 | Spaced repetition review queue (due items) | MVP | Free/Premium |
| F-56 | Review session player (mixed exercise types) | MVP | Free/Premium |
| F-57 | Vocabulary list (all learned words, mastery state) | MVP | Free |
| F-58 | Word detail (meaning, examples, audio, mastery, notes) | MVP | Free/Premium |
| F-59 | Add own words / personal word list | Phase 2 | Free/Premium |
| F-60 | Review reminders tied to due count | MVP | Free |
| F-61 | Weak-area detection (skills/topics needing work) | Phase 2 | Premium |
| F-62 | Catch-up / gentle restart after missed days | MVP | Free |
| F-63 | Weekly learning summary | Phase 2 | Free |

### Acceptance criteria

**F-53 — Daily plan**

- The plan is generated from the learner's level, path position, due
  reviews, and daily goal; it is completable in roughly the goal time.
- Completed tasks check off immediately; the plan never shows tasks the
  learner cannot access without labelling the tier required.
- Empty state (everything done) celebrates completion and suggests an
  optional extra — it never invents fake tasks.

**F-55 / F-56 — SRS review**

- Due counts on HomeScreen, Daily Plan, and Review agree with each other
  and with the server after sync.
- Grading an item reschedules it per the SRS model in
  [learning_system.md](learning_system.md); "again" items reappear in the
  same session.
- A review session with zero due items shows an empty state with the next
  due time, not an error.

---

## 6. Gamification

Summary only — rules, balancing, and anti-gaming measures live in
[learning_system.md](learning_system.md).

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-64 | XP for lessons, reviews, and daily goals | MVP | Free |
| F-65 | Levels / ranks derived from XP | MVP | Free |
| F-66 | Daily streak with calendar view | MVP | Free |
| F-67 | Streak freeze / repair (earned or purchased) | Phase 2 | Free/Premium |
| F-68 | Achievements / badges (milestones, skills, consistency) | MVP | Free |
| F-69 | Daily quests / challenges | Phase 2 | Free |
| F-70 | Leaderboards / leagues (weekly, level-banded) | Phase 2 | Free |
| F-71 | Certificates of completion (course/level) | Phase 3 | Premium |
| F-72 | Avatar / profile customisation rewards | Phase 3 | Free/Premium |

### Acceptance criteria

**F-64–F-66 — XP, levels, streak**

- XP is awarded once per genuine completion; replaying a finished lesson
  awards reduced or no XP (exact rule in learning_system.md) so XP cannot
  be farmed.
- Streak uses the learner's local timezone; travelling across timezones
  must not silently break or double-count a streak.
- Streak loss is communicated kindly with a restart path (F-62); the app
  never uses shame-based messaging.

**F-68 — Achievements**

- Every badge states how it is earned; locked badges show progress toward
  unlocking where measurable.
- Badge unlocks are recorded server-side and survive reinstall/login.

---

## 7. Progress & Analytics (for the learner)

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-73 | Progress dashboard (XP, streak, level, goal history) | MVP | Free |
| F-74 | Skill breakdown (listening/speaking/reading/writing/grammar/vocabulary) | MVP | Free/Premium |
| F-75 | CEFR progress indicator (current level, progress to next) | MVP | Free |
| F-76 | Study-time and activity history (charts) | Phase 2 | Free/Premium |
| F-77 | Vocabulary mastery statistics | MVP | Free |
| F-78 | Course completion tracking | MVP | Free |
| F-79 | Insights and recommendations ("practice listening next") | Phase 2 | Premium |
| F-80 | Export progress report (PDF/share) | Phase 3 | Premium |

### Acceptance criteria

**F-73–F-75 — Dashboard and CEFR indicator**

- All numbers are real, server-backed learner data; a brand-new learner
  sees honest zeroes and a "start your first lesson" empty state.
- Charts have text equivalents for screen readers and do not rely on
  colour alone.
- The CEFR indicator explains it is an estimate based on completed
  content and checks, not an official certification.

---

## 8. Search, Bookmarks, Downloads & Offline

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-81 | Search across courses, lessons, and words | MVP | Free |
| F-82 | Search filters (category, CEFR level, skill, tier) | Phase 2 | Free |
| F-83 | Recent searches and suggested searches | Phase 2 | Free |
| F-84 | Bookmarks / favourites (lessons, words, courses) | MVP | Free/Premium |
| F-85 | Offline downloads (lessons/courses with media) | Phase 2 | Premium |
| F-86 | Download manager (storage used, delete, Wi-Fi-only option) | Phase 2 | Premium |
| F-87 | Offline learning with queued sync (progress, XP, SRS) | Phase 2 | Premium |
| F-88 | Dictionary lookup (word search with examples and audio) | Phase 2 | Free/Premium |

### Acceptance criteria

**F-81 — Search**

- Search covers published content only; locked results are labelled with
  their tier, not hidden silently.
- No-results state suggests spelling checks and popular categories.
- Search works with partial words; results show category and CEFR level.

**F-85–F-87 — Offline**

- Downloaded content is listed with size; deleting frees space and is
  confirmed.
- Offline progress syncs on reconnect without loss or double XP; sync
  conflicts resolve in favour of genuine completions and are logged.
- If a subscription lapses, downloaded Premium content behaviour follows
  the policy in [monetization.md](monetization.md) and is explained to
  the learner in advance — content never vanishes without notice.

---

## 9. Notifications

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-89 | Daily learning reminder (learner-chosen time) | MVP | Free |
| F-90 | Review-due reminder | MVP | Free |
| F-91 | Streak-at-risk reminder (opt-in, capped frequency) | Phase 2 | Free |
| F-92 | New content / course announcements | Phase 2 | Free |
| F-93 | Notifications inbox (in-app history) | Phase 2 | Free |
| F-94 | Notification preferences (per type, quiet hours) | MVP | Free |
| F-95 | Achievement / league result notifications | Phase 2 | Free |

### Acceptance criteria

- Permission is requested in context (after the learner sees the value),
  never as a cold prompt on first launch.
- Every notification type can be turned off; turning off all notifications
  is respected immediately.
- Notifications deep-link to the relevant screen (e.g. review reminder →
  Review Session) and handle signed-out/expired sessions gracefully.
- Copy is encouraging, never guilt-based; frequency is capped (exact caps
  in [learning_system.md](learning_system.md)).

---

## 10. Social & Leaderboards

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-96 | Weekly league / leaderboard (level-banded, opt-out) | Phase 2 | Free |
| F-97 | Friends (add by username/invite link) | Phase 3 | Free |
| F-98 | Friend progress comparison (opt-in sharing) | Phase 3 | Free |
| F-99 | Share achievement / streak (image or link) | Phase 2 | Free |
| F-100 | Community / discussion features | Phase 3 | Free — *moderation plan required before build* |
| F-101 | Report / block user (required if any social surface ships) | Phase 3 | Free |

### Acceptance criteria

- Leaderboards show display names/avatars only — never email addresses or
  other personal data.
- Learners can opt out of leaderboards entirely and disappear from them.
- XP used for ranking follows the same anti-farming rules as F-64.

---

## 11. Monetization & Advertising

Summary only — pricing (TBD), packaging, and store rules live in
[monetization.md](monetization.md). Revenue model: AdMob advertising for
Free learners, Premium subscription, and One-Time Purchase packs.

### 11.1 Hard rule: HomeScreen never displays advertisements

**F-102 — HomeScreen is permanently ad-free (MVP, all tiers; business rule BR-ADS-01).**

- The HomeScreen **never** displays advertisements — for Free, Premium, or
  One-Time Purchase learners, at any time, in any release.
- This covers **every** AdMob format: no banner, no interstitial, no
  native ad, no rewarded ad, and no app-open ad presented over or from
  the HomeScreen.
- There is **no ad placeholder space** reserved in the HomeScreen layout;
  the layout must not shift or leave a gap "where an ad would go."
- A first-party Premium upsell card may appear on HomeScreen only under
  the rules in [application_pages.md](application_pages.md) (dismissible,
  frequency-capped); it is a product promotion, **not** an advertisement,
  and must never be filled by an ad network.
- **Acceptance criteria:** automated UI tests assert no ad view exists in
  the HomeScreen widget tree for a Free account; manual QA checks cold
  start, tab return, and post-lesson return to HomeScreen; any regression
  is a release-blocking bug.

### 11.2 Monetization features

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-103 | Premium subscription (monthly/annual; prices TBD) | MVP | Premium |
| F-104 | Free trial (if offered; length TBD) | Phase 2 | Premium |
| F-105 | One-Time Purchase packs (category/topic packs; prices TBD) | Phase 2 | One-Time |
| F-106 | Paywall / subscription plans page | MVP | Free to view |
| F-107 | One-Time Purchase store | Phase 2 | Free to view |
| F-108 | Store checkout (Google Play / App Store sheets) | MVP | — |
| F-109 | Restore purchases | MVP | Free |
| F-110 | Purchase history | MVP | Free |
| F-111 | Entitlement check (server-verified, cached with grace period) | MVP | — |
| F-112 | Manage subscription (deep link to store settings) | MVP | Premium |
| F-113 | Promo codes / offers (store-supported mechanisms only) | Phase 3 | — |
| F-114 | Family / group plans | Phase 3 | Premium |

### 11.3 Advertising features and placement rules (summary)

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-102 | **HomeScreen ad-free guarantee** (see §11.1) | MVP | All |
| F-115 | AdMob banner on allowed browse/list screens only | MVP | Free only |
| F-116 | AdMob interstitial at natural breaks only (never mid-lesson) | MVP | Free only |
| F-117 | Rewarded ads for optional bonuses (e.g. streak freeze, extra hint) | Phase 2 | Free only |
| F-118 | Native ads in allowed list feeds | Phase 3 | Free only |
| F-119 | Ad consent flow (UMP/GDPR where required) and ad settings | MVP | Free |
| F-120 | Frequency caps and cooldowns for interstitials | MVP | Free |
| F-121 | Premium = completely ad-free everywhere | MVP | Premium |
| F-122 | Ad failure fallback (collapse space; never block learning) | MVP | Free |

**Placement rules (summary; binding detail in monetization.md):**

- **Never on HomeScreen** (F-102) — no format, no exceptions.
- Never on authentication pages (login, register, password reset, email
  verification), placement test, paywall/checkout/purchase pages, or
  account-deletion flow.
- Never inside the Lesson Player, Exercise Player, Review Session, or
  other focus screens; interstitials only at natural breaks (e.g. after a
  lesson result is dismissed), subject to caps (F-120).
- Premium learners see no ads anywhere (F-121). One-Time Purchase pack
  owners still see ads outside their purchased content unless policy in
  monetization.md states otherwise (open question).
- Ads never cover content, never mimic app UI or lesson answers, and are
  always labelled as ads by the network.
- If an ad fails to load, its space collapses (F-122); the learner is
  never shown a blank box or blocked from continuing.

### Acceptance criteria (major features)

**F-103 / F-106 — Premium and paywall**

- The paywall states price (from the store, TBD until launch), billing
  period, renewal and cancellation terms before purchase; no dark
  patterns, no fake countdowns, no pre-ticked upsells.
- Purchase success immediately unlocks Premium and removes all ads;
  purchase failure/cancellation leaves the account unchanged with a clear
  message.
- Entitlements are verified server-side (F-111); a modified client cannot
  grant itself Premium.

**F-109 — Restore purchases**

- Restore works on a fresh install and on a second device signed into the
  same store account, and reports honestly when nothing is found.

---

## 12. Teacher / Admin Features (Django Admin CMS)

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-123 | CMS: categories (exactly 15), courses, units, lessons CRUD | MVP | Admin |
| F-124 | CMS: exercise authoring for every exercise type (F-31–F-45) | MVP | Admin |
| F-125 | CMS: media upload (audio/images) with validation | MVP | Admin |
| F-126 | CMS: CEFR/skill/category tagging and ordering | MVP | Admin |
| F-127 | CMS: draft → review → publish workflow with audit trail | MVP | Admin |
| F-128 | CMS: placement-test item bank management | MVP | Admin |
| F-129 | CMS: vocabulary/word bank with examples and audio | MVP | Admin |
| F-130 | Admin: user management (view, disable, support actions) | MVP | Admin |
| F-131 | Admin: entitlement/grant management (support, refunds) | Phase 2 | Admin |
| F-132 | Admin: content quality reports (error rates per exercise) | Phase 2 | Admin |
| F-133 | Admin: learner analytics aggregates (privacy-respecting) | Phase 2 | Admin |
| F-134 | Admin: notification campaign sending | Phase 2 | Admin |
| F-135 | Teacher accounts / class management | Phase 3 | — *separate spec required* |
| F-136 | Content import/export (structured format, validated) | Phase 2 | Admin |

### Acceptance criteria

- Only staff accounts with appropriate Django permissions can access the
  CMS; every publish action is attributable to an account (F-127).
- Invalid content (missing answer key, missing audio, untagged CEFR
  level) cannot be published; validation errors name the exact field.
- Unpublishing content does not corrupt learner progress that references
  it; affected learners see a graceful state.

---

## 13. Settings, Accessibility & Internationalisation

| ID | Feature | Priority | Tier |
|---|---|---|---|
| F-137 | Settings hub (account, learning, notifications, appearance) | MVP | Free |
| F-138 | Appearance: light / dark / system theme (Material 3) | MVP | Free |
| F-139 | UI language selection and localisation framework | MVP | Free |
| F-140 | Text size and display options | MVP | Free |
| F-141 | Screen-reader support (labels, focus order, announcements) | MVP | Free |
| F-142 | Reduced motion / animation toggle | MVP | Free |
| F-143 | Audio settings (autoplay, playback speed default, sound effects) | MVP | Free |
| F-144 | Daily goal and reminder settings | MVP | Free |
| F-145 | Privacy settings (analytics opt-out where required, ad consent) | MVP | Free |
| F-146 | Help & support (FAQ, contact) | MVP | Free |
| F-147 | Terms of Service, Privacy Policy, About (in-app) | MVP | Free |
| F-148 | Data export (learner's own data) | Phase 3 | Free |
| F-149 | High-contrast and colour-blind-safe palettes | Phase 2 | Free |
| F-150 | Left-to-right / right-to-left layout readiness for UI languages | Phase 2 | Free |

### Acceptance criteria

- Settings changes apply immediately, persist across restarts, and sync to
  the account where they are account-level preferences.
- Core flows (onboarding, lesson, review, purchase) are fully operable
  with a screen reader and at maximum system text size without clipped or
  overlapping content.
- No information is conveyed by colour alone (correct/incorrect also uses
  icons/text).
- UI strings are externalised for localisation from day one; adding a UI
  language must not require code changes to screens.

---

## 14. Feature × Tier Matrix (summary)

| Capability | Free | Premium | One-Time Purchase |
|---|---|---|---|
| Account, placement test, daily plan, streak, XP, badges | ✅ | ✅ | ✅ (as Free + owned packs) |
| Core lessons across the 15 categories (starter/core units) | ✅ (ad-supported outside focus screens) | ✅ | ✅ |
| Full course library, all units | ❌ (samples only) | ✅ | Only packs owned |
| Themed/category packs (e.g. Travel, IELTS prep) | ❌ | ✅ (included) | ✅ (owned permanently) |
| SRS review of learned words | ✅ | ✅ | ✅ |
| Vocabulary list / word detail | ✅ core | ✅ full | ✅ for owned content |
| Offline downloads | ❌ | ✅ | Owned packs (policy TBD) |
| Speaking recording & playback | ✅ | ✅ | ✅ |
| Speech-recognition scoring (Phase 2) | ❌ | ✅ | ❌ |
| Writing feedback (Phase 3) | ❌ | ✅ | ❌ |
| Advanced analytics & insights | Basic | ✅ full | Basic |
| Leaderboards / leagues (Phase 2) | ✅ | ✅ | ✅ |
| Advertisements | Yes, allowed screens only — **never HomeScreen**, never auth/paywall/focus screens | **None anywhere** | Yes outside owned content (policy TBD) — **never HomeScreen** |
| Certificates (Phase 3) | ❌ | ✅ | ❌ |

Prices for Premium and every One-Time Purchase pack are **TBD** and will be
set in [monetization.md](monetization.md) and the stores, not in code.

---

## 15. Assumptions

1. One learner account per person; child accounts / parental controls are
   out of scope until a dedicated spec exists.
2. Content is authored by the team (or contracted writers) in Django
   Admin; there is no user-generated lesson content in MVP–Phase 2.
3. Audio is recorded or generated under licence and hosted by us; the app
   streams it and (Phase 2) downloads it for Premium offline use.
4. The dev backend at `127.0.0.1:8000` is for development only; production
   hosting, domains, and store accounts are separate decisions.
5. English is the learning language; UI localisation (F-139) covers the
   interface, not translated lesson content, in MVP.
6. Store billing (Google Play / App Store) is the only payment rail for
   Premium and packs in MVP.

## 16. Open Questions

1. Final Premium price points and trial length (TBD); which packs exist at
   launch and their prices (TBD)?
2. Do One-Time Purchase owners see ads inside content they own? (Assumed:
   no ads inside owned packs; ads elsewhere for non-Premium.)
3. Hearts/lives (F-51): include, or keep mistakes consequence-free to
   protect learning effectiveness and retention?
4. Email verification gating: which actions require a verified email?
5. Guest mode (F-12): allow learning before registration, and how is guest
   progress merged on sign-up?
6. Which UI languages ship in MVP, and in what order do others follow?
7. Speech recognition (F-39) and writing feedback (F-43): build, buy, or
   partner — and what accuracy bar must they meet before charging for them?
8. Leaderboard identity: real names, display names, or anonymous handles
   by default?
9. Offline downloads for One-Time packs vs Premium-only (F-85)?
10. Minimum supported Android/iOS versions and device performance floor?

---

*End of feature list. Page-level detail for every feature above is in
[application_pages.md](application_pages.md).*
