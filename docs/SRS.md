# Software Requirements Specification (SRS) — Learn English

| Field | Value |
|---|---|
| Document | Software Requirements Specification (SRS) |
| Product | Learn English (working title; final store name TBD) |
| Version | 0.1 — Day 1 specification baseline |
| Status | Draft for owner review; prices, locales, and several policy values are TBD |
| Platforms | Flutter application for Android and iOS |
| Backend | Django + Django REST Framework (DRF), PostgreSQL, Django Admin CMS |
| Development backend | `127.0.0.1:8000` by default in the development environment (configurable; see §2.4 and §4.2) |
| Design system | Material 3, premium visual quality |
| Curriculum | CEFR Pre-A1 foundation track into A1, then A1–C2 |
| Monetization | AdMob advertising, Premium subscriptions, One-Time Purchase packs |
| Prices | TBD — no price in this document is approved |
| Absolute rule | **HomeScreen NEVER displays ads** (BR-ADS-01, §7.1) |

> This SRS states *what* the system shall do and how compliance will be verified. Implementation choices, module boundaries, and engineering standards are specified in [technical_requirements.md](technical_requirements.md). Where the two documents conflict, the conflict shall be raised to the product owner and resolved explicitly; neither document shall be silently ignored.

### Companion documents

| Document | Relationship to this SRS |
|---|---|
| [PRD.md](PRD.md) | Product requirements, personas, MVP scope, success metrics |
| [product_vision.md](product_vision.md) | Vision, positioning, and long-term direction (sibling document) |
| [feature_list.md](feature_list.md) | Feature inventory and prioritization (sibling document) |
| [application_pages.md](application_pages.md) | Page/screen inventory, including HomeScreen (sibling document) |
| [learning_system.md](learning_system.md) | Daily learning, review, and pedagogy design (sibling document) |
| [monetization.md](monetization.md) | Free / Premium / One-Time Purchase tiers and ads policy (sibling document) |
| [technical_requirements.md](technical_requirements.md) | Architecture, backend, frontend, database, security, testing, deployment |
| [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) | Pre-A1–C2 level outcomes and progression rules |

Sibling documents that do not yet exist in the repository are planned deliverables; links to them are forward references, not claims that the content already exists.

### Conventions used in this document

- **Shall** denotes a mandatory requirement. **Should** denotes a strong recommendation that may be waived only with a recorded reason. **May** denotes an allowed option.
- Functional requirements are numbered `FR-001`, `FR-002`, … in §3. Non-functional requirements are numbered `NFR-001`, … in §6. Business rules are numbered `BR-<area>-<nn>` in §7.
- Every major functional requirement carries acceptance criteria (AC) written so that a tester can pass or fail them without guessing.
- "Learner" means an end user of the mobile application. "Staff" means an authorized operator of the Django Admin CMS.
- TBD means the product owner has not decided the value yet. TBD values shall never be replaced by invented production values in code.

---

## 1. Introduction

### 1.1 Purpose

This SRS defines the complete, testable requirements for the Learn English application so that product, design, Flutter development, Django development, content authoring, and QA share one baseline. It exists to prevent three known failure modes:

1. Building screens before learning outcomes, entitlements, and data ownership are defined.
2. Treating monetization (ads, subscriptions, one-time purchases) as an afterthought that later breaks learning flows — in particular, ads appearing on HomeScreen.
3. Shipping content that is plentiful but not sequenced by CEFR level, not reviewed, or not licensed for use.

### 1.2 Scope

**In scope for the product described by this SRS:**

- A Flutter application for Android and iOS with a Material 3 premium UI.
- A Django REST Framework API backed by PostgreSQL.
- A Django Admin–based content management system (CMS) for staff.
- CEFR-aligned learning from a Pre-A1 foundation track through A1, A2, B1, B2, C1, and C2.
- Fifteen content categories (§3.4.2).
- Lessons and exercises covering vocabulary, grammar, listening, speaking, pronunciation, reading, and writing.
- A daily learning system with spaced review.
- Gamification: XP, levels, streaks, badges, goals, and leagues or leaderboards where approved.
- Progress tracking per learner, per course, per category, and per CEFR level.
- Search, bookmarks, and offline downloads of entitled content.
- Push notifications for learning reminders and account events.
- Monetization through AdMob, Premium subscriptions, and One-Time Purchase packs, with server-verified entitlements.
- Internationalization (i18n) and accessibility as first-class requirements, not post-launch additions.
- Security, privacy, testing, and deployment requirements sufficient for a public store release.

**Out of scope unless separately approved:**

- Web, desktop, tablet-optimized, wearable, or TV clients. The Flutter codebase may incidentally compile for other targets, but they are not supported products under this SRS.
- Live human tutoring, live classes, and real-time chat between learners.
- A public social network, user-generated public posts, or public comments.
- Selling physical goods.
- Guaranteeing any examination result (IELTS/TOEFL preparation content shall never promise a score).
- Copyrighted third-party content that is not licensed for this use (see BR-CONTENT-01).

### 1.3 Product priorities

When requirements compete, decisions shall be made in this order:

1. **Content quality** — correct, level-appropriate, reviewed English.
2. **Learning effectiveness** — measurable progress toward CEFR outcomes, retention through review, and honest feedback.
3. **Retention** — daily habit formation without manipulative or deceptive mechanics.
4. Revenue mechanics, provided they never violate rules 1–3 or BR-ADS-01.

A feature that increases short-term revenue while degrading content quality, learning effectiveness, or learner trust shall be rejected or redesigned.

### 1.4 Definitions, acronyms, and abbreviations

| Term | Meaning |
|---|---|
| AC | Acceptance criterion/criteria for a requirement |
| AdMob | Google's mobile advertising platform |
| APNs | Apple Push Notification service |
| ARB | Application Resource Bundle files used for Flutter localization |
| BR | Business rule (§7) |
| CEFR | Common European Framework of Reference for Languages (A1–C2) |
| CMS | Content management system; here, Django Admin with customizations |
| CMS role | A staff permission bundle (Super Admin, Content Editor, Reviewer, Teacher, Support, Analyst) |
| DRF | Django REST Framework |
| Entitlement | A server-side record that a learner may access specific content or features |
| FCM | Firebase Cloud Messaging |
| FR | Functional requirement (§3) |
| HomeScreen | The application's main home page after sign-in/onboarding; the canonical page name used in code, design, and tests |
| JWT | JSON Web Token |
| League | A time-boxed, opt-in cohort ranked by XP (if approved for release) |
| Lesson | A structured learning unit containing one or more exercises |
| NFR | Non-functional requirement (§6) |
| One-Time Purchase (OTP) | A non-recurring purchase that unlocks a defined pack permanently; in this product "OTP" means One-Time Purchase, **not** one-time password |
| Pre-A1 | Foundation track for absolute beginners that leads into A1; not an official CEFR level |
| Premium | The recurring subscription tier |
| Review item | A vocabulary item, grammar point, or exercise scheduled for spaced repetition |
| SRS (document) | This Software Requirements Specification |
| SRS (learning) | Spaced repetition system; always written "spaced repetition" in learner-facing text to avoid ambiguity |
| Streak | Count of consecutive days on which the learner met the defined daily activity rule |
| TBD | To be decided by the product owner |
| Tier | Free, Premium, or One-Time Purchase access level for content/features |
| Unit | A themed group of lessons inside a course/category |
| XP | Experience points awarded for verified learning activity |

### 1.5 References

- IEEE 830 / ISO/IEC/IEEE 29148 practice for SRS structure (adapted).
- CEFR level descriptors (Council of Europe) — summarized for this product in [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md).
- Material Design 3 guidelines (Google).
- Apple App Store Review Guidelines and Google Play Developer Program Policies (current versions at submission time govern).
- WCAG 2.2 (W3C) for accessibility targets (§6.9, §3.14).
- OWASP Mobile Application Security and OWASP ASVS guidance (see [technical_requirements.md](technical_requirements.md)).

### 1.6 Current state of the repository (baseline honesty)

At the time of writing, the repository contains only the default Flutter counter demo: package name `learn_english1`, a single `lib/main.dart`, and one default widget test. **No requirement in this SRS is implemented yet.** In addition:

- `pubspec.yaml` declares 13 third-party dependencies that are currently unused (including both `get` and `provider` for state management). This is recorded as **technical debt to resolve** in [technical_requirements.md](technical_requirements.md); this SRS does not authorize fixing it as part of a documentation task, and no requirement below assumes any of those packages will be kept.
- There is no Django backend, no database, and no CMS in the repository yet. Backend requirements describe a system to be built.
- The development backend address `127.0.0.1:8000` is a *default development value*, not a production address (§2.4).

No fake production implementation shall be presented as satisfying any requirement in this document (BR-DEV-06).

---

## 2. Overall description

### 2.1 Product perspective

Learn English is a new, standalone product composed of three parts:

1. **Mobile client (Flutter, Android + iOS).** Presents HomeScreen, course selection, lessons, daily learning, review, progress, search, bookmarks, downloads, settings, paywalls, and — only where this SRS permits — ads.
2. **Backend API (Django + DRF + PostgreSQL).** Owns identity, authorization, content delivery, progress, gamification state, entitlements, receipt verification, notifications, and analytics events. The client is never the source of truth for entitlements, XP, streaks, or purchases.
3. **Admin CMS (Django Admin).** Staff author, review, approve, publish, archive, and audit content and operational data.

The client shall remain usable for already-downloaded, entitled content when offline (§6.7), and shall synchronize progress when connectivity returns. The backend shall be deployable independently of app-store releases so that content and entitlement fixes do not require a new binary.

```mermaid
flowchart LR
    Learner["Learner (Android / iOS)"] --> App["Flutter app<br/>HomeScreen, lessons, review"]
    App -->|"REST / JSON, versioned"| API["Django + DRF API"]
    API --> DB[("PostgreSQL")]
    API --> Media["Media storage / CDN"]
    Staff["Staff"] --> CMS["Django Admin CMS"]
    CMS --> DB
    App --> AdMob["AdMob (never on HomeScreen)"]
    App --> Stores["Google Play / App Store billing"]
    API -->|"receipt verification"| Stores
    API --> Push["FCM / APNs"]
    Push --> App
```

### 2.2 Product functions (summary)

- Register, sign in, recover access, manage profile and account.
- Onboard with goals, native language, daily target, and a placement check that recommends a starting CEFR level (including Pre-A1).
- Show HomeScreen: continue learning, daily goal, streak, recommended next lesson, categories, and progress summary — with **no ads**.
- Browse and select courses across 15 categories and CEFR levels.
- Complete lessons and exercises with immediate, explanatory feedback.
- Follow a daily learning plan and spaced-repetition review queue.
- Earn XP, maintain streaks, unlock badges, and (if approved) compete in opt-in leagues.
- Track progress by level, category, skill, and time.
- Search content, bookmark items, and download entitled content for offline use.
- Receive optional, controllable notifications.
- Subscribe to Premium or buy One-Time Purchase packs; restore purchases; see clear entitlement state.
- See ads only in approved placements, only for eligible tiers, and never on HomeScreen.
- Staff manage the full content lifecycle in the CMS.

### 2.3 User classes and characteristics

The product serves **seven target learner groups**. Staff classes are listed separately because their permissions and risks differ.

| # | User class | Characteristics | Primary needs | Typical entry level |
|---|---|---|---|---|
| 1 | Absolute beginners | Little or no English; may be new to smartphones or Latin script | Pre-A1 foundation track, audio-first support, native-language scaffolding, very small steps | Pre-A1 → A1 |
| 2 | School and university students | Studying English for coursework; price-sensitive; often on low-end Android devices | Grammar, vocabulary, reading, exam-aligned practice, offline use | A1–B2 |
| 3 | Working professionals | Limited time; English needed for meetings, email, presentations | Business & Professional English, short daily sessions, speaking fluency | A2–C1 |
| 4 | Job seekers, migrants, and travelers | Practical, urgent, situation-based needs | Travel & Survival English, Everyday Communication, pronunciation, offline packs | Pre-A1–B1 |
| 5 | IELTS / TOEFL candidates | Deadline-driven; score-focused; willing to pay for quality | Structured test preparation, timed practice, honest readiness feedback (no score guarantees) | B1–C1 |
| 6 | Advanced and academic learners | Already fluent; want precision, nuance, academic register | Academic English, idioms and natural expressions, C1–C2 depth, writing workshop | B2–C2 |
| 7 | Self-directed lifelong learners | Learning for media, culture, family, or personal interest; retention is fragile | Culture/News/Media English, enjoyable daily habit, gentle gamification | A1–C2 |

**Staff user classes** (CMS; detailed permissions in §3.13 and [technical_requirements.md](technical_requirements.md)):

| Staff class | Summary |
|---|---|
| Super Admin | Full system and role administration; break-glass account |
| Content Editor | Creates and edits draft content and media |
| Reviewer | Approves or rejects content for publication |
| Teacher | Curates learning paths and reviews learner-facing quality |
| Support | Handles account/entitlement support cases with least privilege |
| Analyst | Read-only reporting and metrics |

Design implications that apply to all learner classes:

- Reading level of UI copy shall be plain and translatable.
- Core flows shall work on low-end Android devices and slow networks.
- No learner class shall be required to pay to discover whether the product teaches well; the Free tier shall contain genuinely useful learning (BR-MON-01).

### 2.4 Operating environment

| Area | Requirement |
|---|---|
| Mobile OS | Android and iOS versions supported by the chosen Flutter SDK and store policies at release time; exact minimum versions TBD and recorded before release |
| Client framework | Flutter (Dart), Material 3 |
| Backend runtime | Django + Django REST Framework on a supported Python version |
| Database | PostgreSQL (managed or self-hosted per deployment decision) |
| CMS | Django Admin, staff-only, never publicly linked from the app |
| Development backend | Default base URL `http://127.0.0.1:8000` for local development |
| Configuration | The API base URL **shall be configurable per environment/flavor** (dev / staging / production); no environment URL shall be hardcoded in feature code |
| Android emulator | `127.0.0.1` inside an Android emulator refers to the emulator itself, not the host; the host alias (conventionally `10.0.2.2`) is a documented configuration concern, not a code change |
| Physical device | A physical device cannot reach the developer machine at `127.0.0.1`; developers shall configure the machine's LAN address (or a tunnel) per environment, and cleartext-HTTP exceptions, if any, shall exist only in development builds |
| Production transport | HTTPS only; cleartext traffic disabled in release builds |
| Third parties | AdMob, Google Play Billing, Apple In-App Purchase, FCM/APNs, media storage/CDN |

### 2.5 Design and implementation constraints

- C-1: One Flutter codebase shall serve Android and iOS.
- C-2: The backend shall be Django/DRF/PostgreSQL; a different stack requires an owner-approved change to this SRS.
- C-3: Content management shall be Django Admin–based for the first release; a custom CMS front end is out of scope.
- C-4: The UI shall follow Material 3 with a premium finish; default Flutter demo styling is not acceptable in any release build.
- C-5: HomeScreen shall never display ads (BR-ADS-01) — a constraint on design, code, ad configuration, and QA alike.
- C-6: No secrets, API keys, or signing material shall be committed to the repository or hardcoded in the client (BR-DEV-07).
- C-7: No invented or unlicensed copyrighted content shall be shipped (BR-CONTENT-01). Placeholder content shall be clearly marked and shall never reach production.
- C-8: The existing 13 unused dependencies and the `get`/`provider` duplication are technical debt to resolve before feature work depends on them; exactly one state-management approach shall be chosen (see technical requirements).
- C-9: The project shall remain runnable after every task (BR-DEV-08).

### 2.6 Assumptions and dependencies

| # | Assumption / dependency | If false |
|---|---|---|
| A-1 | Learners have an Android or iOS device with intermittent connectivity | Offline requirements (§6.7) become more, not less, important |
| A-2 | Content can be authored/reviewed by qualified English editors | Launch scope must shrink; quality priority (§1.3) forbids filler |
| A-3 | AdMob, Play Billing, and App Store IAP accounts will be provisioned by the owner | Monetization requirements cannot be verified end-to-end |
| A-4 | FCM/APNs credentials will be provisioned | Notification requirements degrade to in-app reminders only |
| A-5 | Initial UI locales are English plus Burmese (assumption, TBD by owner) | i18n architecture (§3.14) must still support adding locales without rework |
| A-6 | Prices, subscription periods, and pack contents are TBD | Paywall copy shall use store-provided localized prices only |
| A-7 | The owner will confirm minimum OS versions, age rating, and target countries before release | Privacy/age-gating requirements (§6.6) cannot be finalized |
| A-8 | A single backend deployment serves both platforms | Platform-specific entitlement rules still apply per store |

---

## 3. Functional requirements

Requirements are grouped by capability. Within each group, IDs are stable: a retired requirement shall be marked "Withdrawn" rather than renumbered, so tests and traceability (§8) never silently change meaning.

### 3.1 Authentication and account

**FR-001 — Registration.** The system shall allow a learner to create an account with email and password, and shall support any additional sign-in providers the owner approves (e.g., Google/Apple) without changing account identity rules.
- AC: Valid registration creates exactly one account and signs the learner in or directs them to verification, per policy.
- AC: Duplicate email, weak password, and malformed email produce specific, localized, non-technical errors; no account is created.
- AC: Passwords are never stored or logged in plaintext.

**FR-002 — Sign-in and session.** The system shall authenticate learners and maintain a secure session with expiry and refresh behavior defined in the technical requirements.
- AC: Correct credentials sign in; incorrect credentials fail with a generic message that does not reveal whether the email exists.
- AC: An expired/revoked session returns the learner to sign-in without losing locally saved, unsynchronized progress.
- AC: Repeated failed attempts are rate-limited.

**FR-003 — Password recovery.** The system shall provide a password-reset flow via a time-limited, single-use mechanism delivered to the account email.
- AC: Reset links/tokens expire, are single-use, and invalidate other sessions per policy.
- AC: The response to a reset request does not reveal account existence.

**FR-004 — Email verification.** The system should verify email ownership before enabling purchases, account recovery changes, or other sensitive actions, per owner policy (TBD).
- AC: Unverified state is visible in the app with a resend action.
- AC: Verification state is enforced server-side, not only in UI.

**FR-005 — Profile.** The learner shall be able to view and edit profile fields: display name, avatar (optional), native language, learning goal, target CEFR level, daily goal, and notification preferences.
- AC: Edits validate, save to the backend, and reflect on HomeScreen.
- AC: Profile data of one learner is never visible to another learner except explicitly public gamification fields (display name/avatar) in opt-in leagues.

**FR-006 — Account deletion and data export.** The learner shall be able to delete their account from within the app and request an export of their personal data, as required by store policy and privacy law.
- AC: Deletion requires re-authentication, explains consequences (including subscription handling), and completes or schedules deletion server-side within the stated period.
- AC: After deletion, sign-in fails and personal data is removed or anonymized per §6.6; legally required records (e.g., transactions) are retained only as permitted.

**FR-007 — Guest / preview mode (decision TBD).** If guest mode is approved, a guest shall be able to sample Free content, and progress shall merge into the account on registration.
- AC: Guest state never grants Premium or pack entitlements.
- AC: Merge conflicts resolve deterministically and are tested.

**FR-008 — Authorization.** Every API operation shall enforce authentication and per-object authorization server-side.
- AC: A learner cannot read or modify another learner's progress, bookmarks, entitlements, or profile by guessing IDs (tested).
- AC: Staff permissions are enforced in the CMS and API, not by hiding links.

### 3.2 Onboarding and placement

**FR-009 — Onboarding flow.** First launch shall present a short onboarding: welcome, native language, learning goal (mapped to the seven user classes), daily time goal, and placement choice.
- AC: Onboarding is skippable where safe and resumable if interrupted.
- AC: Choices persist to the profile and shape HomeScreen recommendations.

**FR-010 — Placement check.** The system shall offer a placement check that recommends a starting point: Pre-A1, A1, A2, B1, B2, C1, or C2.
- AC: The result is a recommendation; the learner may override it.
- AC: Placement never locks a learner out of Free content at other levels.
- AC: Placement items are reviewed content (BR-CONTENT-02), and the scoring rule is documented and testable.

**FR-011 — Pre-A1 foundation track.** Absolute beginners shall be offered the Pre-A1 foundation track that leads into A1 (alphabet, sounds, numbers, greetings, survival phrases, listening basics).
- AC: Completing Pre-A1 recommends the A1 entry point; skipping is allowed.
- AC: Pre-A1 is labeled as a foundation track, not an official CEFR level.

**FR-012 — Daily goal setting.** The learner shall set a daily goal (e.g., minutes or XP; exact units TBD) during onboarding and may change it later.
- AC: Goal changes apply from the next day boundary in the learner's timezone unless the product defines otherwise in writing.

**FR-013 — Permissions priming.** Notification and microphone permissions shall be requested in context with an explanation, never as an unexplained cold prompt on first launch.
- AC: Denial leaves the app fully usable; settings explain how to re-enable.

### 3.3 HomeScreen

HomeScreen is the canonical name of the main home page in design, code, analytics, and tests. Page-level detail lives in [application_pages.md](application_pages.md); the binding requirements are here.

**FR-014 — HomeScreen content.** After sign-in and onboarding, the app shall open on HomeScreen showing, at minimum: greeting/profile entry, daily goal progress, streak, "continue learning" (next recommended lesson), daily learning/review entry, the 15 categories or a curated subset with a path to all, and a progress summary.
- AC: Each element reflects real server/local state; no placeholder numbers ship in production.
- AC: Loading, empty, success, and error states exist for every data-driven section (BR-DEV-04).

**FR-015 — HomeScreen has no ads.** HomeScreen shall never display advertising of any format — banner, interstitial, rewarded, native, app-open, or house ads styled as third-party ads — for any tier, in any environment, including after returning from background.
- AC: See BR-ADS-01 (§7.1) for the full rule, acceptance criterion, and mandatory automated regression test.

**FR-016 — Continue learning.** HomeScreen shall offer one clear primary action that resumes the learner's current path at the correct lesson.
- AC: After completing a lesson, the action advances; after finishing a course, it recommends the next course/level.
- AC: If the next lesson requires an entitlement the learner lacks, the paywall explanation is shown instead of a dead end.

**FR-017 — HomeScreen personalization.** Recommendations shall consider CEFR level, goal, category interests, review due count, and recent activity.
- AC: A brand-new learner sees a sensible default path, not an empty screen.
- AC: Recommendation logic is deterministic enough to test with fixed fixtures.

**FR-018 — Navigation.** HomeScreen shall provide persistent, labeled navigation to Learn/Courses, Daily/Review, Progress, and Profile/ Settings (exact tab set TBD in application_pages.md).
- AC: Navigation is fully operable with screen readers and large text.
- AC: Deep links and notification taps land on the correct page and back-stack behavior is defined and tested.

### 3.4 Course selection and catalog

**FR-019 — Category catalog.** The system shall present exactly these 15 categories as the top-level catalog taxonomy:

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

- AC: Category names match this list verbatim in English UI and CMS; renaming requires an SRS change.
- AC: Every published course belongs to at least one category; orphan published content is impossible in the CMS.

**FR-020 — CEFR filtering and path.** Courses and lessons shall be tagged Pre-A1, A1, A2, B1, B2, C1, or C2, and the catalog shall let learners filter/browse by level and see the recommended path upward.
- AC: Level tags follow [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) outcomes; a lesson's tag is set at review, not guessed by the client.
- AC: Locked-by-level is advisory only; entitlement locks (FR-021) are the only hard locks.

**FR-021 — Tier visibility.** Every course, unit, lesson, and pack shall declare its tier: Free, Premium, or One-Time Purchase.
- AC: The catalog shows tier badges before the learner taps.
- AC: Entitlement is checked server-side on content delivery; hiding UI is not enforcement.

**FR-022 — Course detail.** A course page shall show description, CEFR level, category, lesson list with completion state, estimated time, tier, and download availability.
- AC: Completed/in-progress/not-started states are accurate after offline work and sync.

**FR-023 — Enrollment / my learning.** Starting a course shall enroll the learner so it appears in their learning list and HomeScreen recommendations.
- AC: Enrollment is idempotent; unenrolling does not delete progress history unless the learner explicitly resets it.

**FR-024 — Catalog freshness.** Published CMS changes shall reach clients without an app update, within a defined cache window.
- AC: Unpublishing content removes it from sale/browse promptly and handles already-downloaded copies per BR-CONTENT-03.

### 3.5 Lessons and exercises

**FR-025 — Lesson player.** The system shall present lessons as a sequence of exercises with progress indication, the ability to exit safely, and resume of an interrupted lesson.
- AC: Exiting mid-lesson preserves answered state per defined policy.
- AC: The player works offline for downloaded lessons.

**FR-026 — Exercise types.** The system shall support, at minimum, these exercise types across the catalog: multiple choice, fill in the blank, matching, ordering/word bank, listening comprehension (audio + question), reading comprehension (passage + questions), speaking prompt with recording/playback, pronunciation practice, writing prompt with model answer or rubric feedback, and vocabulary flashcards.
- AC: Each type has defined correct/incorrect/partial feedback rules.
- AC: New exercise types require content-schema, CMS, client, and test changes together; the client shall gracefully skip or message on unknown types from newer content versions.

**FR-027 — Immediate explanatory feedback.** After each answer, the system shall show whether it was correct and a brief explanation or correct form, not merely a score.
- AC: Explanations are authored/reviewed content, localized where content localization applies.
- AC: Feedback never shames the learner; copy follows tone guidelines.

**FR-028 — Audio.** Listening, speaking, and pronunciation content shall include quality audio with play/pause, replay, and speed control where pedagogically appropriate.
- AC: Audio has transcripts/captions (§3.15); missing audio is a content defect that blocks publication.
- AC: Audio failures show a retry state, not a stuck lesson.

**FR-029 — Speaking and pronunciation.** Speaking exercises shall record the learner (with permission), play back their attempt, and provide the defined feedback (self-compare, model audio, or automated scoring only if validated).
- AC: No automated pronunciation score ships without accuracy validation across accents; unvalidated scoring is a fake implementation (BR-DEV-06).
- AC: Recordings are private by default and deletable.

**FR-030 — Writing.** Writing exercises shall accept typed input, provide word count and guidance, and give model answers/rubrics or validated automated feedback.
- AC: Drafts autosave locally; submitting offline queues for sync.

**FR-031 — Lesson completion and scoring.** Completing a lesson shall record score/accuracy, time, XP earned, mistakes for review, and unlock the next step.
- AC: XP is computed/verified server-side; replaying a lesson follows the anti-farming rule (BR-GAME-02).
- AC: Completion is recorded exactly once even with retries/offline sync (idempotency).

**FR-032 — Mistake review.** Incorrect answers shall be collected into a mistake-review flow and fed into spaced repetition (FR-037).
- AC: The learner can retry mistakes immediately after the lesson.

**FR-033 — Content integrity in lessons.** Lesson content shall be versioned; a learner mid-lesson shall not have questions change under them due to a CMS edit.
- AC: Content version is recorded with progress (see technical requirements, ContentVersion).

**FR-034 — Lesson states.** Every lesson surface shall implement loading, empty, success, and error states, including "content unavailable," "entitlement required," and "download required."
- AC: No infinite spinner: every load resolves to content, empty, or an actionable error with retry.

### 3.6 Daily learning and review

**FR-035 — Daily plan.** The system shall generate a daily learning plan from the learner's path, goal, level, and due reviews.
- AC: The plan is achievable within the daily goal and explains why each item is included (new, review, weak skill).
- AC: Completing the plan marks the day complete for streak purposes per BR-GAME-01.

**FR-036 — Daily challenge / word of the day (optional).** If shipped, a daily challenge or word/phrase of the day shall be real reviewed content, identical in quality bar to lessons.
- AC: It never blocks the core daily plan and never carries ads on HomeScreen (FR-015).

**FR-037 — Spaced repetition review.** Vocabulary and other review items shall be scheduled with a documented spaced-repetition algorithm (intervals, ease/grade handling, lapse behavior).
- AC: Due items surface on HomeScreen count and in the review queue.
- AC: Grades (again/hard/good/easy or equivalent) update scheduling deterministically and are unit-tested.
- AC: Review works offline; grades sync without duplication.

**FR-038 — Weak-skill focus.** The system shall identify weak skills/ categories from recent accuracy and offer targeted practice.
- AC: Claims about weakness are based on a minimum sample size; otherwise the UI says more practice is needed.

**FR-039 — Study reminders in daily system.** The daily system shall integrate with notification preferences (FR-056) and quiet hours.
- AC: A learner who already met today's goal does not receive a "you haven't studied" reminder.

**FR-040 — Calendar/history.** The learner shall see study history (days active, minutes/XP, lessons) for at least the current and previous month.
- AC: History matches server records after sync; timezone handling is explicit and tested around midnight and travel.

### 3.7 Gamification

**FR-041 — XP and levels.** Verified learning activity shall award XP by published rules; cumulative XP shall map to learner levels.
- AC: XP rules are documented in [learning_system.md](learning_system.md) / [monetization.md](monetization.md) and enforced server-side.
- AC: XP cannot be bought directly and cannot be earned from ads.

**FR-042 — Streaks.** The system shall track daily streaks with a clear day-boundary rule, streak display on HomeScreen, and any streak-freeze/repair mechanic explicitly defined before release.
- AC: Timezone changes and offline completion do not falsely break or extend streaks (tested).
- AC: Streak loss messaging is encouraging, never punitive or deceptive.

**FR-043 — Badges/achievements.** Milestones (lessons, streaks, category mastery, level completion) shall award badges with clear criteria.
- AC: Badge criteria are visible before earning; earned badges persist across devices.

**FR-044 — Goals and quests.** Daily/weekly goals or quests may be offered; they shall reward learning activity only.
- AC: No quest requires watching ads, paying, or inviting friends to complete core learning.

**FR-045 — Leagues/leaderboards (opt-in).** If shipped, leagues shall be opt-in, cohort-based, and privacy-respecting (display name/avatar only).
- AC: Opting out removes the learner from public ranking promptly.
- AC: Anti-cheating rules (XP caps, anomaly review) are defined; minors are excluded or specially protected per §6.6.

**FR-046 — Gamification integrity.** Gamification state shall be server-authoritative and resilient to client tampering, clock changes, and replayed requests.
- AC: Forged XP/streak submissions are rejected or ignored and logged.

### 3.8 Progress tracking

**FR-047 — Progress dashboard.** The learner shall see overall progress: CEFR level progress, category progress, skill breakdown, XP, streak, lessons completed, and time studied.
- AC: Every number is traceable to underlying records; no vanity metrics with invented values.

**FR-048 — Level progression.** The system shall show progress toward the next CEFR level and what remains (units/lessons/outcomes).
- AC: "Level complete" requires the defined outcome coverage, not merely opening lessons.

**FR-049 — Skill breakdown.** Progress shall be separable by listening, speaking, reading, writing, vocabulary, grammar, and pronunciation where data exists.
- AC: Skills with no data show an honest empty state.

**FR-050 — Progress sync and recovery.** Progress shall sync across the learner's devices and survive reinstall after sign-in.
- AC: Conflict resolution (offline on two devices) is deterministic, documented, and tested; no silent progress loss.

### 3.9 Search, bookmarks, and downloads

**FR-051 — Search.** The learner shall search courses, lessons, and vocabulary by keyword, with filters for category, CEFR level, and tier.
- AC: Search handles empty queries, no results, offline (downloaded scope labeled), and Burmese/English input per i18n scope.
- AC: Results respect entitlements in labeling; locked results explain how to unlock.

**FR-052 — Bookmarks.** The learner shall bookmark lessons, vocabulary, and phrases and manage them in one place.
- AC: Bookmarks sync across devices and work offline once saved.

**FR-053 — Downloads.** Entitled content shall be downloadable for offline use, with size shown before download and storage management (delete, total usage).
- AC: Downloads respect entitlement expiry (e.g., lapsed Premium) per BR-MON-04 without deleting learner progress.
- AC: Partial/failed downloads resume or fail cleanly with retry.

**FR-054 — Offline learning.** Downloaded lessons, review queue, and bookmarks shall function offline; actions queue for sync.
- AC: The app clearly indicates offline state and what will sync.
- AC: Sync failures surface with retry; data is not silently dropped.

**FR-055 — Vocabulary notebook.** Saved vocabulary shall be reviewable as flashcards and included in spaced repetition.
- AC: Each item shows meaning, example, audio where available, and source lesson.

### 3.10 Notifications

**FR-056 — Notification preferences.** The learner shall control notification categories (daily reminder, streak, review due, new content, offers) independently, with quiet hours.
- AC: Preferences are honored server-side before sending.
- AC: Marketing notifications require explicit opt-in where law/store policy demands it.

**FR-057 — Push delivery.** The system shall send push notifications via FCM (Android) and APNs (iOS) for opted-in categories.
- AC: Tapping a notification deep-links to the relevant page.
- AC: Invalid tokens are pruned; sends are logged without personal content in payloads beyond necessity.

**FR-058 — Notification quality.** Notifications shall be truthful, timely, and non-deceptive (no fake urgency, no "your streak dies in 5 minutes" unless literally true and approved).
- AC: Copy is reviewed; frequency caps are enforced.

**FR-059 — In-app announcements.** Important service/content announcements shall be available in-app for learners who disable push.
- AC: Announcements are dismissible and never masquerade as system alerts.

### 3.11 Monetization and entitlements

Tier definitions are detailed in [monetization.md](monetization.md); binding requirements are here. Prices are TBD and shall come from the stores' localized pricing at runtime.

**FR-060 — Free tier.** The Free tier shall provide genuinely useful learning: onboarding/placement, HomeScreen, a defined set of Free courses/lessons across levels, daily learning, review, progress, and gamification basics.
- AC: A Free learner can make real CEFR progress without paying.
- AC: Free limits, if any (e.g., hearts/energy), require explicit owner approval and are documented before implementation.

**FR-061 — Premium subscription.** Premium shall unlock the defined Premium catalog/features for the subscription period, sold through Google Play Billing and Apple IAP.
- AC: Purchase, renewal, cancellation, grace period, billing retry, refund, and expiry states are handled and reflected in entitlements.
- AC: Paywall shows store-localized price, period, renewal terms, cancellation path, and restore action, per store rules.

**FR-062 — One-Time Purchase packs.** Defined packs (e.g., IELTS pack, Travel pack, Business pack — contents TBD) shall be purchasable once and owned permanently for the account.
- AC: Pack contents are listed before purchase; ownership survives reinstall and device change after sign-in/restore.
- AC: A pack already owned, or included in active Premium, is never sold again without a clear warning.

**FR-063 — Entitlement service.** Entitlements shall be granted, checked, and revoked server-side based on verified store receipts/ notifications, never on client claims alone.
- AC: Receipt verification happens server-side for both stores (technical requirements §7).
- AC: Entitlement changes propagate to clients within a defined window and on next launch/foreground refresh.

**FR-064 — Restore purchases.** The learner shall be able to restore purchases on both platforms and see the result.
- AC: Restore never duplicates entitlements and explains account-mismatch cases.

**FR-065 — Paywall integrity.** Paywalls shall be honest: no fake discounts, no hidden renewal, no pre-checked add-ons, no blocking HomeScreen access, and a clear close affordance.
- AC: Paywall copy/prices pass store-policy review checklist before release.

**FR-066 — Purchase support.** Learners shall find purchase history, subscription management links (store), and support contact in-app.
- AC: Support staff can view entitlement state in the CMS with least privilege and audit logging; manual grants require a reason.

### 3.12 Advertising

**FR-067 — Ad eligibility.** Ads may be shown only to tiers/segments defined in [monetization.md](monetization.md) (expected: Free tier; Premium is ad-free unless the owner decides otherwise in writing).
- AC: Entitlement change to Premium stops ads within the defined window without an app restart requirement beyond foreground refresh.

**FR-068 — Approved placements only.** Ads shall appear only in placements on an explicit allow-list (e.g., after lesson completion, in defined browse surfaces). Every placement requires product approval and a placement ID.
- AC: A placement not on the allow-list cannot render an ad; the allow-list is enforced in code structure, not by convention alone.
- AC: **HomeScreen is permanently excluded** (FR-015, BR-ADS-01).

**FR-069 — Ad formats and frequency.** Formats (banner/interstitial/ rewarded/native) and frequency caps shall be defined per placement.
- AC: Interstitials never interrupt an exercise, a recording, a purchase, or account deletion.
- AC: Rewarded ads, if used, grant only defined non-XP benefits and never gate core learning required for CEFR progress.

**FR-070 — Ad quality and safety.** Ad content shall comply with AdMob policies, age rating, and category blocks configured by the owner; ads shall be clearly distinguishable from learning content.
- AC: No ad mimics app UI, lesson answers, or system dialogs.
- AC: Ad load failure leaves layout stable with no blank hole that blocks content.

**FR-071 — Consent and privacy for ads.** Where required (e.g., EEA/UK), consent shall be collected before personalized ads, using a certified consent flow; non-consent still allows app use.
- AC: Consent state is stored, changeable in settings, and honored by the ad SDK configuration.

### 3.13 Admin CMS

**FR-072 — Content management.** Staff shall create, edit, and organize categories, courses, units, lessons, exercises, questions, options, vocabulary, and media in Django Admin.
- AC: Required fields, CEFR tag, tier, and category are enforced by validation before publication.

**FR-073 — Content lifecycle.** Content shall move through draft → in review → approved → published → archived, with role-gated transitions.
- AC: Only published content is visible to learners; archived content follows BR-CONTENT-03.
- AC: An editor cannot approve their own content if separation of duties is enabled (owner decision, default recommended).

**FR-074 — Roles and permissions.** The CMS shall implement Super Admin, Content Editor, Reviewer, Teacher, Support, and Analyst roles with least-privilege permissions.
- AC: Permission matrix is documented and tested; Analyst is read-only.

**FR-075 — Bulk import and media.** Staff shall bulk-import structured content (e.g., vocabulary sets) with validation reports, and manage audio/images with metadata (alt text, transcript, license/source).
- AC: Failed import rows are reported without partial silent corruption.

**FR-076 — Preview.** Staff shall preview content as learners will see it (including tier and level labeling) before publication.
- AC: Preview does not create learner progress or entitlements.

**FR-077 — Audit log.** CMS create/update/publish/entitlement actions shall be audit-logged with actor, time, and change summary.
- AC: Audit logs are tamper-resistant to ordinary staff roles and retained per §6.6.

**FR-078 — Operational views.** Authorized staff shall view learner support data (account, entitlement, progress summary) and aggregate analytics without accessing passwords or unnecessary personal data.
- AC: Personal-data access is role-gated and logged.

### 3.14 Internationalization (i18n)

**FR-079 — UI localization.** All learner-facing UI strings shall be externalized for localization (Flutter ARB); no hardcoded UI strings in widgets.
- AC: Adding a locale requires translation files and content decisions, not code restructuring.
- AC: Initial locales: English plus Burmese as an explicit assumption (TBD by owner); untranslated strings fall back safely and are reported in CI.

**FR-080 — Locale formatting.** Dates, numbers, plurals, and currencies shall format per locale; store prices use store localization.
- AC: Pluralization rules are correct for each shipped locale (tested with representative counts).

**FR-081 — RTL readiness.** Layouts shall support right-to-left locales without broken navigation, even if no RTL locale ships first.
- AC: Directional icons, padding, and progress indicators mirror correctly in RTL test builds.

**FR-082 — Content localization.** Learning content localization (explanations, translations of vocabulary) shall be modeled separately from UI localization, per native language where offered.
- AC: English target content remains English; scaffolding language is labeled and can be reduced as level rises.

### 3.15 Accessibility

**FR-083 — Accessibility target.** The app shall target WCAG 2.2 AA for mobile surfaces (contrast, target size, labels, focus order).
- AC: Automated checks plus manual screen-reader passes (TalkBack, VoiceOver) gate release (§6.9).

**FR-084 — Screen readers and semantics.** All interactive elements shall have meaningful labels/roles; images shall have alt text or be marked decorative.
- AC: A learner can complete onboarding, a lesson, and review with a screen reader.

**FR-085 — Text scaling and display.** The app shall respect system text scaling up to the defined maximum without clipping critical actions, and support light/dark themes with sufficient contrast.
- AC: HomeScreen, lesson player, and paywall pass large-text checks.

**FR-086 — Audio accessibility.** Listening content shall provide transcripts/captions; speaking exercises shall offer non-audio alternatives where feasible.
- AC: Captions/transcripts are CMS-required fields for audio content.

---

## 4. External interface requirements

### 4.1 User interface

- EI-UI-01: Material 3 design system with a defined color, typography, spacing, elevation, and motion language; premium finish is a release criterion, reviewed against design references in [application_pages.md](application_pages.md).
- EI-UI-02: Every data-driven surface implements loading, empty, success, and error states (BR-DEV-04). Skeleton/shimmer loading is permitted only where it does not misrepresent content.
- EI-UI-03: Primary actions are reachable one-handed on typical phones; destructive actions require confirmation.
- EI-UI-04: The UI shall never display raw server errors, stack traces, or unlocalized keys to learners.
- EI-UI-05: HomeScreen layout follows FR-014–FR-018 and contains no ad slot, ad placeholder, or reserved ad space (BR-ADS-01).

### 4.2 API interface (client ↔ backend)

- EI-API-01: REST over HTTPS with JSON request/response bodies in production; HTTP only for local development at the configured dev address (default `127.0.0.1:8000`).
- EI-API-02: The API shall be versioned (e.g., `/api/v1/…`); breaking changes require a new version and a deprecation window supporting older app versions still in the stores.
- EI-API-03: Errors shall use one documented envelope (code, message, field errors, request ID) defined in the technical requirements.
- EI-API-04: List endpoints shall paginate; filtering/ordering parameters shall be documented per endpoint.
- EI-API-05: Mutations that can be retried (progress, XP, purchases) shall be idempotent or carry idempotency keys.
- EI-API-06: The client base URL is configuration per environment/flavor, never a hardcoded literal in feature code (§2.4). Android-emulator host aliasing and physical-device LAN addressing are configuration concerns documented for developers.
- EI-API-07: The API shall authenticate requests, authorize per object, rate-limit abusive traffic, and log request IDs for support.

### 4.3 Advertising interface (AdMob)

- EI-AD-01: AdMob is the ad network; app/ad-unit IDs are configuration (test IDs in development, production IDs only in release builds), never committed secrets.
- EI-AD-02: Ad requests shall include required consent/age signals and shall not include learner personal data beyond AdMob's permitted signals.
- EI-AD-03: The integration shall expose placement IDs matching the FR-068 allow-list; there shall be no HomeScreen ad unit, placement, or code path.
- EI-AD-04: Ad SDK initialization shall not block first frame or HomeScreen rendering.

### 4.4 Store billing interfaces

- EI-BILL-01: Google Play Billing for Android subscriptions and one-time products; Apple In-App Purchase (StoreKit) for iOS.
- EI-BILL-02: Product IDs, prices, and offers are configured in the stores and fetched at runtime; the app shall not hardcode prices.
- EI-BILL-03: Purchases are verified server-side; store server notifications (RTDN / App Store Server Notifications) update entitlements for renewals, refunds, and revocations.
- EI-BILL-04: The app shall handle pending, deferred, and failed purchase states without granting or denying entitlements incorrectly.

### 4.5 Push notification interfaces

- EI-PUSH-01: FCM for Android and APNs for iOS, with device-token registration, refresh, and pruning.
- EI-PUSH-02: Payloads carry deep-link targets and minimal data; sensitive content stays behind authentication.
- EI-PUSH-03: The backend is the sender; the client never sends pushes to other learners.

### 4.6 Media storage and delivery

- EI-MEDIA-01: Audio/images are stored in object storage and delivered via CDN (or equivalent) with cache headers; the database stores metadata and references, not large binaries.
- EI-MEDIA-02: Media URLs for entitled content shall not be trivially guessable/public if the content is paid; signed or otherwise protected delivery is defined in the technical requirements.
- EI-MEDIA-03: Media has defined formats/bitrates balancing quality and low-bandwidth learners; downloads show size before fetching.

### 4.7 Analytics and crash reporting interfaces

- EI-AN-01: Product analytics and crash reporting tools (selection TBD) shall collect only defined events, respect consent/opt-out, and never log passwords, tokens, recordings, or free-text writing.
- EI-AN-02: Events needed to evaluate content quality, learning effectiveness, and retention (§1.3) are defined before launch.

---

## 5. System features by release expectation

This section prevents scope ambiguity. Detailed MVP scope is owned by [PRD.md](PRD.md); if this summary and the PRD disagree, the owner resolves the conflict explicitly.

| Capability | MVP expectation | Later |
|---|---|---|
| Auth, profile, onboarding, placement | Required | Social sign-in if approved |
| HomeScreen (no ads) | Required | Richer personalization |
| 15 categories, CEFR Pre-A1–C2 structure | Required structure; content depth per PRD | Deeper C1/C2 and exam content |
| Lessons/exercises core types | Required subset | Advanced speaking scoring if validated |
| Daily plan + spaced repetition | Required | Adaptive difficulty tuning |
| XP, streaks, badges | Required | Leagues/quests if approved |
| Progress dashboard | Required | Detailed analytics for learners |
| Search, bookmarks, downloads, offline | Required | Full offline catalog sync |
| Notifications | Required (opt-in) | Smarter send-time optimization |
| Free / Premium / One-Time Purchase | Required before monetized launch | Bundles, offers, family plans if approved |
| AdMob (approved placements only) | Required if Free tier is ad-supported | Rewarded formats if approved |
| Django Admin CMS lifecycle | Required | Custom CMS UI only if justified |
| i18n (EN + Burmese assumption) | Architecture + initial locales TBD | Additional locales |
| Accessibility WCAG 2.2 AA target | Required | External audit |

---

## 6. Non-functional requirements

### 6.1 Performance

- NFR-001: Cold start to interactive HomeScreen (signed-in, mid-range device, warm backend) should be ≤ 2.5 s at p75; measured on the device matrix in the technical requirements.
- NFR-002: HomeScreen sections shall render progressively; no section blocks the whole screen on a slow request.
- NFR-003: API read endpoints for catalog/home should respond p95 ≤ 500 ms server-side under expected load, excluding media transfer.
- NFR-004: Lesson transitions and answer feedback shall feel instant (< 100 ms local response) for downloaded/cached content.
- NFR-005: The app shall remain usable on low-end Android devices and 3G-class connections for core flows, with image/audio sizes budgeted in the technical requirements.
- NFR-006: Scrolling lists (catalog, search) shall maintain smooth frame rates without jank attributable to image decoding or layout.

### 6.2 Scalability

- NFR-007: The backend shall scale horizontally (stateless API workers) behind a load balancer; no learner state lives only in a single process.
- NFR-008: Database design shall support growth in learners, content, progress rows, and review items with indexing defined in the technical requirements; known hot queries are load-tested before marketing pushes.
- NFR-009: Media delivery scales via CDN/object storage, not the API servers.

### 6.3 Availability and reliability

- NFR-010: Production API availability target is 99.5% monthly for launch, reviewed upward after launch (owner to confirm).
- NFR-011: Deploys shall not require app updates and shall support rollback; database migrations follow the policy in the technical requirements.
- NFR-012: Backups with point-in-time recovery and tested restores are required before public launch.
- NFR-013: Third-party outages (AdMob, stores, push) shall degrade gracefully: learning continues, purchases reconcile later, ads fail closed to empty space outside HomeScreen.

### 6.4 Offline behavior

- NFR-014: Downloaded entitled lessons, review, and bookmarks work fully offline; progress/XP/streak inputs queue and sync idempotently.
- NFR-015: Entitlement checks offline use a cached, time-bounded entitlement snapshot; expiry behavior is defined and never deletes progress.
- NFR-016: The app shall not require connectivity to open, view HomeScreen (cached), or continue a downloaded lesson.

### 6.5 Security (summary)

Full requirements: [technical_requirements.md](technical_requirements.md) §7.

- NFR-017: TLS everywhere in production; secure token storage on device; no secrets in the repository or client binary.
- NFR-018: Authentication, authorization, rate limiting, input validation, and OWASP-aligned controls on every endpoint.
- NFR-019: Server-side receipt verification; client purchase claims are never trusted.
- NFR-020: Staff access uses strong authentication (MFA for privileged roles), least privilege, and audit logging.
- NFR-021: Dependencies are kept patched; known critical vulnerabilities block release.

### 6.6 Privacy and compliance

- NFR-022: Collect the minimum personal data needed; document purpose and retention for each category; honor access/export/deletion (FR-006).
- NFR-023: GDPR and CCPA/CPRA obligations shall be met for learners in scope: lawful basis/consent, privacy notice, data-subject rights, processor agreements, and consent for ads/analytics where required.
- NFR-024: Age gating: the owner shall set the target age rating and minimum age before launch. If children are in scope, COPPA (and equivalents) requirements apply, including parental consent, restricted ads/data collection, and league/social restrictions. If children are out of scope, age screening and store declarations shall say so honestly. **This decision is TBD and blocks launch sign-off.**
- NFR-025: Store privacy labels (App Privacy, Data Safety) shall match actual SDK/data behavior and be re-checked on every SDK change.
- NFR-026: Learner recordings and writing are private by default, encrypted in transit, access-controlled, and deletable.

### 6.7 Maintainability

- NFR-027: Modular architecture with separated UI, business-logic, and data layers on the client, and bounded Django apps on the backend (technical requirements).
- NFR-028: Automated tests for important features; CI gates for analysis, tests, and builds; the project is runnable after every task (BR-DEV-08).
- NFR-029: Documentation (this SRS, technical requirements, PRD, curriculum map) is updated in the same change that alters behavior.

### 6.8 Portability and compatibility

- NFR-030: One Flutter codebase for Android/iOS; platform differences are isolated behind interfaces (billing, push, ads).
- NFR-031: The API supports the range of app versions in the stores via versioning/deprecation policy (EI-API-02).
- NFR-032: Content is portable: structured export of courses/lessons/ vocabulary exists for backup and migration.

### 6.9 Accessibility and i18n quality

- NFR-033: WCAG 2.2 AA target verified by automated checks and manual TalkBack/VoiceOver passes on core flows.
- NFR-034: Shipped locales have complete UI strings, correct plurals, and reviewed translations; machine translation alone is not sufficient for learner-facing instructional copy.

### 6.10 Observability

- NFR-035: Structured logs, error tracking, uptime/latency metrics, and alerting exist for production; logs exclude secrets and unnecessary personal data.
- NFR-036: Business-critical funnels (signup, placement, first lesson, purchase, entitlement grant) are measurable without invasive tracking.

---

## 7. Business rules

### 7.1 Advertising rules

**BR-ADS-01 — HomeScreen NEVER displays ads.** HomeScreen shall not display, preload-and-show, overlay, or reserve space for any advertisement — banner, interstitial, rewarded, native, app-open, or house/promotional creative presented as an ad — for any learner, tier, locale, experiment, or environment, at any time, including first launch, return from background, notification entry, and deep-link entry.

- Rationale: HomeScreen is the learner's daily starting point and the product's trust surface; ads there damage retention and violate an explicit owner instruction.
- Acceptance criterion: With ads fully enabled for a Free-tier test account, an automated UI/integration test that opens HomeScreen via every entry path (cold start, tab navigation, back navigation, deep link, notification tap, resume from background) finds **no ad widget, ad SDK view, ad placeholder, or reserved ad space** in the HomeScreen widget tree, and no ad impression is logged for HomeScreen.
- Automated test requirement: A named regression test (e.g., `home_screen_never_shows_ads`) shall exist in the Flutter test suite, run in CI on every change, and block merge/release on failure. The test shall use a fake/test ad configuration that would render ads on approved placements, proving the absence on HomeScreen is structural, not a loading failure. Deleting or skipping this test requires explicit owner approval recorded in the change.
- Enforcement: No ad unit, placement ID, or ad-loading code path shall exist for HomeScreen (EI-AD-03, FR-068). Code review shall reject any change introducing one.

**BR-ADS-02 — Approved placements only.** Ads render only at FR-068 allow-listed placements, within frequency caps, and never interrupt exercises, recording, purchases, sign-in, or deletion.

**BR-ADS-03 — Premium is ad-free** unless the owner changes this rule in writing and updates [monetization.md](monetization.md) and store copy before release.

**BR-ADS-04 — No XP or progress for ads.** Watching ads never awards XP, streak credit, badges, or CEFR progress.

### 7.2 Monetization rules

**BR-MON-01 — Free means useful.** The Free tier teaches real English (FR-060); it is not a demo that withholds all value.

**BR-MON-02 — Server-verified entitlements.** No entitlement exists without server verification of a store transaction or an audited manual grant with a reason (FR-063, FR-066).

**BR-MON-03 — Honest pricing.** Prices, periods, trials, and discounts come from the stores; copy never invents a price or a fake deadline. Prices are TBD until configured in the stores.

**BR-MON-04 — Expiry without punishment.** When Premium lapses, Premium content locks for new access, but progress, bookmarks, vocabulary, and history remain; downloads follow FR-053.

**BR-MON-05 — No double-selling.** Owned packs and Premium-included content are labeled as owned/included (FR-062).

### 7.3 Content rules

**BR-CONTENT-01 — No unlicensed copyrighted content.** Text, audio, images, exam passages, and lyrics shall be original, licensed, or public-domain with source recorded in the CMS. Invented "exam-style" content shall be labeled as practice material, never as real past papers.

**BR-CONTENT-02 — Reviewed before published.** Nothing reaches learners without the FR-073 lifecycle; correctness of English, answers, CEFR tag, tier, and media is checked at review.

**BR-CONTENT-03 — Unpublish/archive handling.** Removing content stops new access promptly; learners who bought a pack containing it retain access or receive a defined remedy; progress records remain valid.

**BR-CONTENT-04 — No score guarantees.** IELTS/TOEFL content describes preparation, never promised band scores or pass outcomes.

### 7.4 Gamification and learning rules

**BR-GAME-01 — Streak day rule.** A streak day is a calendar day in the learner's timezone on which the defined minimum learning activity is completed and recorded; the exact minimum is defined in [learning_system.md](learning_system.md) before implementation.

**BR-GAME-02 — Anti-farming.** Repeating completed easy content yields diminishing or zero additional XP per published rules; XP reflects learning, not tapping.

**BR-GAME-03 — No dark patterns.** Gamification and paywalls shall not use deception, fake urgency, confirm-shaming, or hidden costs.

**BR-LEARN-01 — Placement advises, never imprisons.** Learners may study above/below their recommended level within their entitlements (FR-010, FR-020).

**BR-LEARN-02 — Honest feedback.** Scores, readiness indicators, and weak-skill claims reflect real data with stated sample limits (FR-038).

### 7.5 Development rules (binding on every task)

These rules govern how this SRS is implemented. They are requirements on the development process, verified in code review and CI.

- **BR-DEV-01 — Inspect before changing.** Read the existing code, architecture, and docs before modifying anything.
- **BR-DEV-02 — Follow existing architecture.** Extend established patterns; propose architecture changes explicitly instead of improvising per feature.
- **BR-DEV-03 — Never rewrite unrelated files; never remove working features without approval.** Changes are scoped to the task.
- **BR-DEV-04 — States everywhere.** Every data-driven surface implements loading, empty, success, and error states.
- **BR-DEV-05 — Layer separation.** UI, business logic, and data access are separate layers; widgets do not call APIs or databases directly.
- **BR-DEV-06 — No fake production implementations.** No mocked data, stubbed entitlements, invented scores, or placeholder content in production paths. Test doubles live in tests only.
- **BR-DEV-07 — No hardcoded secrets.** No API keys, passwords, or signing material in code or repository; configuration comes from environment/flavor config and secret stores.
- **BR-DEV-08 — Runnable after every task.** The project builds and runs, analysis passes, and relevant tests pass before a task is called done; errors are fixed, not deferred silently.
- **BR-DEV-09 — Tests for important features.** Auth, entitlements, ads placement (BR-ADS-01), progress/XP/streak, sync, and purchases require automated tests.
- **BR-DEV-10 — Secure by default.** Authentication and authorization are enforced server-side on every operation (FR-008); proper error handling never leaks internals to learners.
- **BR-DEV-11 — Modular, maintainable, testable.** Small modules with clear interfaces; dependencies are added deliberately — the current 13 unused dependencies are debt to remove or justify, not a pattern to continue.

---

## 8. Requirement traceability matrix

The owner's Day 1 specification contained 24 tasks. Each maps to the document(s) and section(s) that specify it. "This SRS" sections are given as §n; sibling documents are linked.

| # | Day 1 task | Specified in |
|---|---|---|
| 1 | Vision | [product_vision.md](product_vision.md); [PRD.md](PRD.md) §2; this SRS §1.1–§1.3 |
| 2 | Target users | This SRS §2.3 (seven user classes); [PRD.md](PRD.md) §4 |
| 3 | Core features | This SRS §2.2, §3, §5; [feature_list.md](feature_list.md) |
| 4 | 15 categories | This SRS §3.4 (FR-019); [feature_list.md](feature_list.md) |
| 5 | Pages | [application_pages.md](application_pages.md); this SRS §3.3, §4.1 |
| 6 | HomeScreen layout | This SRS §3.3 (FR-014–FR-018), §4.1; [application_pages.md](application_pages.md) |
| 7 | Course selection | This SRS §3.4 (FR-019–FR-024) |
| 8 | CEFR path | This SRS §3.2 (FR-010, FR-011), §3.4 (FR-020), §3.8 (FR-048); [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) |
| 9 | Daily system | This SRS §3.6 (FR-035–FR-040); [learning_system.md](learning_system.md) |
| 10 | Gamification | This SRS §3.7 (FR-041–FR-046), §7.4; [learning_system.md](learning_system.md) |
| 11 | Free / Premium / One-Time Purchase | This SRS §3.11 (FR-060–FR-066), §7.2; [monetization.md](monetization.md) |
| 12 | Ads | This SRS §3.12 (FR-067–FR-071), §4.3, §7.1; [monetization.md](monetization.md) |
| 13 | HomeScreen no ads | This SRS §7.1 BR-ADS-01, §3.3 FR-015, §3.12 FR-068 |
| 14 | Django backend | This SRS §2.1, §2.4, §4.2; [technical_requirements.md](technical_requirements.md) §3 |
| 15 | Flutter frontend | This SRS §2.4, §4.1; [technical_requirements.md](technical_requirements.md) §4 |
| 16 | Database | This SRS §2.1, §6.2; [technical_requirements.md](technical_requirements.md) §5 |
| 17 | Admin CMS | This SRS §3.13 (FR-072–FR-078); [technical_requirements.md](technical_requirements.md) §6 |
| 18 | Security | This SRS §6.5, §6.6, FR-008; [technical_requirements.md](technical_requirements.md) §7 |
| 19 | Testing | This SRS §6.7, BR-DEV-09, BR-ADS-01 test; [technical_requirements.md](technical_requirements.md) §8 |
| 20 | i18n | This SRS §3.14 (FR-079–FR-082); [technical_requirements.md](technical_requirements.md) §9 |
| 21 | Accessibility | This SRS §3.15 (FR-083–FR-086), §6.9; [technical_requirements.md](technical_requirements.md) §10 |
| 22 | Deployment | This SRS §6.3, §6.10; [technical_requirements.md](technical_requirements.md) §11 |
| 23 | MVP | This SRS §5; [PRD.md](PRD.md) §9 (phased scope) |
| 24 | Future | This SRS §1.2 (out of scope), §5 (later column), §9; [PRD.md](PRD.md) §10; [product_vision.md](product_vision.md) |

Traceability rule: a future change to any Day 1 decision shall update every mapped section in the same change, or record why it does not.

---

## 9. Assumptions, open questions, and future scope

### 9.1 Open questions for the owner (blocking where marked)

| # | Question | Blocks |
|---|---|---|
| Q-1 | Final product/store name and package/bundle IDs | Store setup, branding |
| Q-2 | Prices, subscription periods, trial policy, pack contents | Paywall, store config (BR-MON-03) |
| Q-3 | Minimum Android/iOS versions and target countries | Device matrix, compliance |
| Q-4 | Age rating / minimum age; are children in scope? (NFR-024) | **Launch sign-off**, ads, privacy |
| Q-5 | Initial locales — confirm English + Burmese assumption | Translation, content scaffolding |
| Q-6 | Guest mode yes/no (FR-007); social sign-in providers | Auth implementation |
| Q-7 | Leagues/leaderboards and quests in MVP or later? | Gamification scope |
| Q-8 | Rewarded ads yes/no; exact ad placements and caps | FR-068 allow-list |
| Q-9 | Speaking feedback: self-compare only, or validated scoring? | FR-029, vendor choice |
| Q-10 | Hosting choice and budget for backend/media | Deployment design |
| Q-11 | Analytics/crash-reporting vendors and consent model | EI-AN-01, privacy labels |
| Q-12 | Content volume per category/level for launch | Authoring plan, MVP date |

### 9.2 Future scope (not requirements until approved)

- Additional locales and native-language scaffolding.
- Deeper C1/C2, academic, and exam-preparation catalogs.
- Validated automated speaking/writing feedback.
- Teacher/classroom features, assignments, and reporting.
- Web companion for account/content management.
- Bundles, family plans, regional pricing experiments — only with honest-pricing rules (BR-MON-03) intact.

### 9.3 Document control

- Changes to FR/NFR/BR IDs follow §3's stability rule: never renumber; withdraw explicitly.
- Each release shall record which SRS version it implements.
- Acceptance of this SRS by the owner converts TBD items into tracked decisions; unresolved TBDs remain visible in §9.1 and shall not be filled by developer invention.
