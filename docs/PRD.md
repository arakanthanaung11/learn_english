# Learn English — Product Requirements Document (PRD)

| Field | Value |
|---|---|
| Status | Draft v0.1 — for owner review |
| Date | 2026-12-14 |
| Repository | `arakanthanaung11/learn_english` |
| Baseline inspected | `main` @ `21b2fe5` ("hh"), clean working tree before this change |
| Platform focus | Android first (Flutter codebase) |
| Scope of this document | PRD, MVP scope, personas, assumptions, risks only. No app code is changed by this task. |

> **How to read this document:** Anything marked **Assumption** is a working
> hypothesis, not a validated fact. Each assumption in §8 has a validation
> method. Decisions the owner still needs to make are collected in §10.

---

## 1. Problem statement

Beginner English learners who speak Burmese often have study material that is
either (a) entirely in English, so explanations are hard to follow at beginner
level, (b) scattered across PDFs, videos, and social-media posts with no
progress tracking, or (c) dependent on a constant internet connection and/or a
paid account. *(Assumption A1 — to be validated with target users.)*

There is currently no product in this repository that addresses this: as of the
baseline commit, `lib/` contains only the default Flutter counter demo
(`lib/main.dart`, title "Flutter Demo"), and no English-learning feature
exists yet.

## 2. Product vision

A simple, offline-first Android app that helps Burmese-speaking beginners learn
practical English in short daily sessions: small lessons with Burmese
explanations, listen-and-repeat audio, quick quizzes, and visible progress —
usable without an account and without continuous internet.

## 3. Goals and non-goals

### 3.1 Goals (MVP)

1. A first-time user can open the app and start a first lesson in under
   1 minute, with no sign-up.
2. Lessons work fully offline once the app is installed (bundled content).
3. Every lesson ends with a short quiz so the learner gets immediate feedback.
4. Progress (completed lessons, quiz scores) is saved on-device and visible
   on the home screen.
5. Content is explained in Burmese, with English as the learning target.

### 3.2 Non-goals (explicitly out of MVP)

- User accounts, login, cloud sync, or multi-device progress
- Payments, subscriptions, or ads
- Live classes, chat, social/community features
- AI conversation partner or speech-recognition scoring
- Certificates or formal exam preparation (IELTS/TOEFL)
- Teacher/admin content-management dashboard
- Push-notification campaigns or background sync jobs
- iOS release (codebase stays cross-platform; release focus is Android)

## 4. Personas

Personas are **drafts based on assumptions**, to be validated or replaced after
talking to real users (see A1, A2 in §8).

### 4.1 Persona 1 — "Ma Thiri", beginner self-learner (primary)

- **Profile:** 16–25, student or recent school-leaver in Myanmar; Burmese is
  her first language; English level roughly A1 (basic words and sentences).
- **Device/context:** Low-to-mid-range Android phone; mobile data is limited or
  intermittent; studies in 10–20 minute gaps.
- **Goals:** Understand and speak everyday English (introductions, shopping,
  directions, school/work basics); feel measurable progress.
- **Frustrations:** Materials explained only in English; apps that require
  sign-up, payment, or constant internet; lessons that are too long.
- **Success for her:** Finishes a lesson in one sitting, hears correct
  pronunciation, scores well on the quiz, and comes back the next day.

### 4.2 Persona 2 — "Ko Aung", busy working learner (primary)

- **Profile:** 25–40, employed (shop, office, services, or preparing to work
  abroad); English level A1–A2; limited free time.
- **Device/context:** Android phone; studies early morning or at night;
  prefers practical phrases over grammar theory.
- **Goals:** Workplace and travel English; confidence speaking to foreigners
  or customers.
- **Frustrations:** No time for classes; forgetting vocabulary; not knowing
  what to study next.
- **Success for him:** The app always shows the next lesson; a 5-minute review
  session fits his day; progress is not lost when he closes the app.

### 4.3 Persona 3 — Teacher / content curator (secondary, post-MVP)

- **Profile:** English teacher or the project owner preparing lesson content.
- **Goals:** Add or correct lessons, vocabulary, and quiz questions without
  rewriting app code.
- **MVP implication:** None for the app UI. For MVP, content ships as bundled
  data files in the repo; a curation tool is a post-MVP decision (§10, Q3).

## 5. MVP scope

### 5.1 In scope

| # | Feature | Notes |
|---|---|---|
| F1 | First-run level pick | One screen: Beginner / Elementary. Stored on-device. No account. |
| F2 | Home / lesson list | Lessons grouped by unit; shows completed ✓ and quiz score per lesson; "continue" shortcut to next unfinished lesson. |
| F3 | Lesson screen | Short dialogue or phrase set; each item shows English text, Burmese meaning, and a play-audio button. |
| F4 | Vocabulary list per lesson | Word, Burmese meaning, example sentence. |
| F5 | End-of-lesson quiz | 5 multiple-choice questions; immediate right/wrong feedback; final score. |
| F6 | Local progress | Completed lessons + best quiz score persisted on-device; survives app restart. |
| F7 | Review list | Words/phrases from completed lessons in one scrollable list. |
| F8 | Offline bundled content | All MVP lessons, text, and audio packaged with the app; no network needed after install. |
| F9 | Basic settings | Text size (normal/large) and reset-progress with confirmation. |

### 5.2 MVP content target (proposed, owner to confirm — Q2)

- 2 units × 5 lessons = **10 lessons** (e.g. greetings, introductions,
  numbers/time, family, daily routine, shopping, directions, food, work,
  travel basics)
- Per lesson: 8–12 phrases, 10–15 vocabulary items, 5 quiz questions
- Audio for every phrase and vocabulary item

### 5.3 Out of scope

Everything in §3.2, plus: search, favorites/bookmarks, streaks/gamification,
dark-mode theming beyond platform default, and localization of the UI into
languages other than Burmese/English.

## 6. Functional requirements

| ID | Requirement | Acceptance check |
|---|---|---|
| FR-01 | On first launch, show level pick (F1); on later launches go straight to home. | Fresh install → level screen; relaunch → home. |
| FR-02 | Home lists all MVP lessons grouped by unit, in order. | All 10 lessons visible; order matches content files. |
| FR-03 | Tapping a lesson opens its phrases with Burmese meanings (F3). | Every phrase shows English + Burmese text. |
| FR-04 | Tapping play on a phrase/vocabulary item plays its audio; tapping another item stops the previous one. | Audio plays offline; no overlapping playback. |
| FR-05 | Each lesson has a 5-question multiple-choice quiz with immediate feedback and a final score (F5). | Answering shows correct/incorrect; score = correct/5. |
| FR-06 | Completing a quiz marks the lesson complete and stores the best score (F6). | Kill and relaunch app → completion and score remain. |
| FR-07 | Review list aggregates vocabulary from completed lessons only (F7). | Before any completion it is empty with a helpful message. |
| FR-08 | All MVP content works with the device in airplane mode (F8). | Full lesson + quiz completed offline. |
| FR-09 | Settings allow text-size change and progress reset with confirmation (F9). | Reset clears completion/scores after confirmation only. |

## 7. Non-functional requirements

- **Offline-first:** No MVP feature requires network, account, or server.
- **Low-end friendly:** Smooth scrolling and lesson load on a 2–3 GB RAM
  Android device; keep bundled content size reasonable (compress audio).
- **Privacy:** No personal data collected in MVP; no analytics SDK until the
  owner decides otherwise (Q5).
- **Accessibility:** Touch targets ≥ 48dp; text scales with the F9 setting;
  Burmese text must render correctly (font check on real devices — R6).
- **Maintainability:** Lesson content lives in structured data files
  (e.g. JSON/assets), not hard-coded in widgets, so Persona 3 can edit
  content without touching UI code.

## 8. Assumptions

| ID | Assumption | Why we believe it | How to validate | If false |
|---|---|---|---|---|
| A1 | Target users are Burmese-speaking beginners (A1–A2) on Android. | Repo name/owner context; Burmese explanations are the differentiator. | Interview/survey 5–10 potential users. | Rework personas, content level, and language of explanations. |
| A2 | Short (5–15 min), offline, no-account sessions fit users' lives. | Limited/intermittent connectivity is common for the audience. | User interviews; test MVP with airplane mode on low-end device. | Add accounts/sync or longer lesson formats. |
| A3 | The owner can supply or create lesson content + audio with clear usage rights. | A related repo (`learn-interchange`) suggests course material exists. | Owner confirms content source and rights (Q2). | Content must be authored from scratch; timeline grows. |
| A4 | One state-management approach is enough; the app does not need both `get` and `provider`. | Both are in `pubspec.yaml` but neither is used in code yet. | Owner picks one before feature work (Q4). | Extra dependency weight and confusion for contributors. |
| A5 | Bundled content (vs. server-delivered) is acceptable for MVP size. | 10 lessons with compressed audio is a manageable app size. | Estimate asset size once content exists. | Need a content-delivery/update mechanism sooner. |
| A6 | Android-first release is acceptable; iOS can wait. | Audience device assumption (A1). | Confirm with owner/users. | Add iOS build/signing work to MVP. |

## 9. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | **Content rights:** Lesson text/audio copied from a published course (e.g. Interchange) without permission. | Medium | High | Confirm source and rights before shipping any content (Q2); author original material or use licensed/open material. |
| R2 | **Unused dependencies:** `pubspec.yaml` lists 13 packages (audioplayers, get, provider, dio, cached_network_image, workmanager, permission_handler, flutter_secure_storage, etc.) and none are imported in `lib/` yet — bloat, version conflicts, slower builds. | High (already present) | Medium | Remove or pin dependencies as features land; keep only what MVP uses (audio playback, local storage). |
| R3 | **Unpinned versions:** `cached_network_image` and `permission_handler` have no version; `flutter_secure_storage: any`. Future resolves may break the build. | Medium | Medium | Pin versions when each package is actually adopted; commit `pubspec.lock` (already present). |
| R4 | **Scope creep:** Adding accounts, AI chat, payments, etc. before the core lesson loop works. | Medium | High | This PRD's non-goals (§3.2); any addition needs an explicit scope change. |
| R5 | **Content production bottleneck:** Writing 10 lessons + recording/licensing audio takes longer than coding the app. | High | High | Start content work in parallel with the app shell; consider text-to-speech audio for MVP if rights/quality allow. |
| R6 | **Burmese rendering:** Font/line-breaking issues for Burmese text on some devices. | Medium | Medium | Test on real low-end devices early; bundle a Burmese-capable font if needed. |
| R7 | **App identity/signing debt:** Package name is `learn_english1`, application ID is `com.example.learn_english1`, release signing uses debug keys, app label/title are template defaults. | High (already present) | Medium | Decide final name/ID and signing before any public release; changing ID later means a different app for users. |
| R8 | **Retention:** Learners try one lesson and don't return. | Medium | High | Visible progress + "continue" shortcut in MVP; validate with testers before adding gamification. |
| R9 | **Single-maintainer bus factor:** Only the owner can build/release today. | Medium | Medium | Document build/release steps in the repo; keep `PROJECT_STATUS.md` current. |

## 10. Open questions / decisions needed

| ID | Question | Needed before |
|---|---|---|
| Q1 | Are the personas (Burmese-speaking A1–A2 Android learners) correct? | Content writing |
| Q2 | What is the lesson content source, and do we have rights to use its text/audio? Is the 10-lesson target right? | Content writing |
| Q3 | How will content be authored/updated after MVP (repo data files vs. CMS)? | Post-MVP planning |
| Q4 | State management: `provider`, `get`, or plain `setState` for MVP? | First feature code |
| Q5 | Any analytics/crash reporting, or strictly no data collection? | Public release |
| Q6 | Final app name, package/application ID, and release signing owner? | Public release |

## 11. Success metrics (post-launch, if measured)

- **Activation:** % of installs completing lesson 1.
- **Completion:** % of started lessons finished (quiz submitted).
- **Retention:** % of users returning on day 7.
- **Learning signal:** Average quiz score improvement on lesson retakes.
- **Quality:** Crash-free sessions; offline lesson completion rate.

No metric is collected in MVP unless Q5 is decided otherwise; early signal
can come from direct tester feedback instead.

## 12. Acceptance criteria for this deliverable

- [x] Repo/status inspected before writing (baseline recorded above).
- [x] PRD exists in-repo and is usable: problem, goals, personas, MVP scope,
      requirements, assumptions, risks, open questions.
- [x] Only documentation added; no app code, dependencies, or config changed.
- [x] Changed files, checks, and known limitations documented in
      `PROJECT_STATUS.md` (repo root).
