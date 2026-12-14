# Learn English — Application Pages

> **Status:** Day 1 specification (documentation only). None of these pages
> exist yet; the current codebase is the stock Flutter counter demo only.
> This document defines every page the app will have, what it does, and how
> it behaves — including its loading, empty, success, and error states.
>
> **Platforms:** Flutter (Android + iOS) · Django REST Framework API ·
> PostgreSQL · Django Admin CMS. Development backend: `127.0.0.1:8000`.
>
> **Design:** Material 3, premium-quality UI.
>
> **Levels:** CEFR A1–C2, plus a Pre-A1 foundation track into A1.
> **Tiers:** Free / Premium / One-Time Purchase packs. Prices **TBD**.
>
> **Priorities:** content quality, learning effectiveness, retention.

## Related documents

- [PRD.md](PRD.md) — product requirements
- [SRS.md](SRS.md) — software requirements specification
- [product_vision.md](product_vision.md) — vision and positioning
- [feature_list.md](feature_list.md) — feature IDs (F-xx) referenced below
- [learning_system.md](learning_system.md) — pedagogy, SRS, gamification
- [monetization.md](monetization.md) — ads, premium, purchases
- [technical_requirements.md](technical_requirements.md) — stack/architecture
- [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) — curriculum mapping

---

## 1. Global rules for every page

1. **Four states, always:** loading (skeleton/progress, never blank),
   empty (explanation + next action), success, and error (plain language,
   retry where useful, no raw codes/stack traces).
2. **Secure auth:** pages marked *Auth: Yes* require a valid session;
   expired sessions route to Login and return the learner to where they
   were after re-authentication. Server enforces access; hiding UI is not
   security.
3. **No fake implementations:** no dead buttons, no demo data shown as real
   progress, no placeholder scores. Unbuilt pages are not linked from the
   shipped UI.
4. **No copyrighted content:** all lesson text, dialogues, questions,
   images, and audio are original or licensed; examples here are generic.
5. **HomeScreen NEVER displays advertisements** — no AdMob banner,
   interstitial, native, or rewarded ad, and no reserved ad-placeholder
   space, for any tier, ever. See §5 (HomeScreen) and feature F-102 in
   [feature_list.md](feature_list.md).
6. **Accessibility:** screen-reader labels and focus order, large-text
   support, contrast, reduced motion, no colour-only meaning.
7. **Offline honesty:** pages needing the network say so and offer
   downloaded content / retry instead of failing silently.
8. **Prices TBD:** price labels come from the store/backend at runtime.

### Ads column legend

- **NO** — advertisements are forbidden on this page.
- **Yes** — AdMob ads may appear for Free learners only, under the
  placement rules in [monetization.md](monetization.md) (frequency caps,
  natural breaks only, collapse on failure). Premium learners never see
  ads anywhere.
- **Rationale for NO pages:** HomeScreen (hard product rule, F-102);
  authentication and account pages (trust, security, no distraction or
  accidental taps during credential entry); placement test (valid
  measurement); lesson/exercise/review and practice focus pages (learning
  effectiveness); paywall/checkout/purchase pages (transaction integrity);
  legal/help pages (clarity and trust).

---

## 2. Page inventory

| # | Page | Purpose | Entry points | Auth | Tier gating | Ads | Phase |
|---|---|---|---|---|---|---|---|
| 1 | Splash | Brand, session restore, routing | App launch | No | — | NO | MVP |
| 2 | Onboarding | Value, method, goal-setting intro | First launch; Settings (replay) | No | — | NO | MVP |
| 3 | UI Language Selection | Choose interface language | Onboarding; Settings | No | — | NO | MVP |
| 4 | Login | Sign in | Onboarding, Splash (signed out), session expiry | No | — | NO (auth) | MVP |
| 5 | Register | Create account | Onboarding, Login | No | — | NO (auth) | MVP |
| 6 | Forgot Password | Request reset email | Login | No | — | NO (auth) | MVP |
| 7 | Email Verification | Verify email, resend link | Register, Profile, gated actions | Yes | — | NO (auth) | MVP |
| 8 | Placement Test | Estimate CEFR level (Pre-A1–C2) | Onboarding/Register, Profile (retake) | Yes | Free | NO (measurement) | MVP |
| 9 | Placement Result | Show level, recommend path | Placement Test | Yes | Free | NO | MVP |
| 10 | **HomeScreen** | Daily hub: goal, continue, plan, review, path | Login, bottom nav, app resume | Yes | Free/Premium content | **NO — never, any format, any tier** | MVP |
| 11 | Course Selection | Pick course/level focus | HomeScreen, Category Browse | Yes | Free to browse | Yes (list banner, Free only) | MVP |
| 12 | Category Browse | Browse the 15 categories | Bottom nav (Learn), HomeScreen shortcuts | Yes | Free to browse | Yes (list banner, Free only) | MVP |
| 13 | Course Detail | Syllabus, outcomes, gating, start/resume | Category Browse, Search, HomeScreen | Yes | Free to view; content gated | Yes (Free only, not over CTA) | MVP |
| 14 | Learning Path (Unit Map) | Sequenced units/lessons, progress | Course Detail, HomeScreen | Yes | Free/Premium units | Yes (Free only, between units) | MVP |
| 15 | Lesson Player | Teach → practice → check flow | Learning Path, Daily Plan, HomeScreen | Yes | Free/Premium | NO (focus) | MVP |
| 16 | Exercise Player | Single exercise, feedback, explanation | Lesson Player, Review, practice pages | Yes | Free/Premium | NO (focus) | MVP |
| 17 | Lesson Result | Score, XP, words, next step | Lesson/Exercise Player completion | Yes | Free | NO (result integrity; interstitial only after dismiss, capped) | MVP |
| 18 | Daily Plan | Today's tasks and goal progress | HomeScreen, bottom nav | Yes | Free | Yes (Free only, below task list) | MVP |
| 19 | Review Session (SRS) | Spaced-repetition review queue | HomeScreen review card, Daily Plan, notification | Yes | Free/Premium | NO (focus) | MVP |
| 20 | Vocabulary List | Learned words and mastery | Bottom nav/Profile, Word Detail back | Yes | Free | Yes (list banner, Free only) | MVP |
| 21 | Word Detail | Meaning, examples, audio, mastery | Vocabulary List, Search, Lesson Result | Yes | Free/Premium | Yes (Free only) | MVP |
| 22 | Listening Practice | Audio lessons and comprehension | Category Browse, Daily Plan | Yes | Free/Premium | NO (focus) | MVP |
| 23 | Speaking Practice | Prompts, record/playback, shadowing | Category Browse, Daily Plan | Yes | Free/Premium | NO (focus) | MVP |
| 24 | Reading Practice | Passages and questions | Category Browse, Daily Plan | Yes | Free/Premium | NO (focus) | MVP |
| 25 | Writing Practice | Guided writing tasks | Category Browse, Daily Plan | Yes | Free/Premium | NO (focus) | MVP |
| 26 | Grammar Library | Grammar topics by level | Category Browse, Search | Yes | Free/Premium | Yes (list banner, Free only) | MVP |
| 27 | Search | Find courses, lessons, words | Bottom nav, HomeScreen, Category Browse | Yes | Free | Yes (Free only, below results) | MVP |
| 28 | Bookmarks / Favorites | Saved lessons, words, courses | Profile, bottom nav overflow | Yes | Free/Premium | Yes (list banner, Free only) | MVP |
| 29 | Offline Downloads | Downloaded content and storage | Profile, Settings, Course Detail | Yes | Premium | NO (paid feature surface) | Phase 2 |
| 30 | Progress Dashboard | XP, streak, skills, CEFR progress | Bottom nav (Progress), HomeScreen | Yes | Free/Premium detail | Yes (Free only, below fold) | MVP |
| 31 | Achievements / Badges | Earned and locked badges | Progress Dashboard, HomeScreen teaser, Profile | Yes | Free | Yes (Free only) | MVP |
| 32 | Leaderboard / League | Weekly ranking, level-banded | HomeScreen teaser, Progress | Yes | Free (opt-out) | Yes (Free only) | Phase 2 |
| 33 | Streak Calendar | Streak history and freezes | HomeScreen streak, Progress | Yes | Free | Yes (Free only) | MVP |
| 34 | Notifications Inbox | In-app notification history | HomeScreen bell, Profile | Yes | Free | NO | Phase 2 |
| 35 | Profile | Identity, level, streak, XP, links | Bottom nav (Profile) | Yes | Free | Yes (Free only, below fold) | MVP |
| 36 | Edit Profile | Name, avatar, goal, level | Profile, Settings | Yes | Free | NO (account) | MVP |
| 37 | Settings | Account, learning, notifications, appearance | Profile, HomeScreen gear | Yes | Free | NO | MVP |
| 38 | Accessibility Settings | Text, motion, audio, contrast options | Settings | Yes | Free | NO | MVP |
| 39 | Subscription Plans (Paywall) | Premium plans and benefits | Locked content, Profile, HomeScreen upsell | Yes | Free to view | NO (transaction) | MVP |
| 40 | One-Time Purchase Store | Packs catalogue | Locked content, Profile, Course Detail | Yes | Free to view | NO (transaction) | Phase 2 |
| 41 | Checkout (Store Sheet) | Google Play / App Store purchase | Paywall, Store | Yes | — | NO (transaction) | MVP |
| 42 | Purchase History | Past purchases and status | Profile, Settings | Yes | Free | NO (transaction) | MVP |
| 43 | Restore Purchases | Restore entitlements | Paywall, Settings, Login help | Yes | Free | NO (transaction) | MVP |
| 44 | Help & Support | FAQ and contact | Settings, Profile | Yes* | Free | NO | MVP |
| 45 | Terms of Service | Legal terms | Settings, Register, Paywall | No | — | NO | MVP |
| 46 | Privacy Policy | Legal privacy text | Settings, Register, Paywall | No | — | NO | MVP |
| 47 | About | App version, credits, licences | Settings | No | — | NO | MVP |
| 48 | Account Deletion | Delete account and data | Settings | Yes (re-auth) | Free | NO (account) | MVP |

\* Help & Support content is readable signed-out where feasible; contacting
support may require auth. Final policy: open question.

**The 15 categories** shown on Category Browse (exactly these, in this
order unless product reorders deliberately): 1 Everyday Communication,
2 Vocabulary Builder, 3 Grammar Foundations, 4 Listening Comprehension,
5 Speaking Fluency, 6 Pronunciation Lab, 7 Reading Comprehension,
8 Writing Workshop, 9 Business & Professional English,
10 Travel & Survival English, 11 Academic English, 12 IELTS Preparation,
13 TOEFL Preparation, 14 Idioms, Phrasal Verbs & Natural Expressions,
15 Culture, News & Media English.

---

## 3. Navigation model

### 3.1 Bottom navigation (signed-in)

| Tab | Destination | Notes |
|---|---|---|
| Home | HomeScreen (§5) | Default landing after login; ad-free always |
| Learn | Category Browse → courses → Learning Path | The 15 categories |
| Review | Review Session (SRS) / due summary | Badge shows due count; zero due → empty state with next due time |
| Progress | Progress Dashboard | Streak, XP, skills, achievements entry |
| Profile | Profile | Settings, purchases, bookmarks, downloads entry |

- Bottom nav is hidden inside Lesson/Exercise/Review players and checkout
  (focus/transaction surfaces); a clear close/back control replaces it.
- Tapping the active tab scrolls to top; switching tabs preserves each
  tab's scroll position and stack during the session.
- Locked-tier destinations remain visible with lock labelling; tapping
  explains options (Premium / pack / free alternative) — never a dead end.

### 3.2 Stacks, modals, and sheets

- Detail pages (Course Detail, Word Detail) push onto the current tab's
  stack; back returns to the exact prior position.
- Paywall and One-Time Purchase Store may present as full-screen modals
  from locked content, dismissible without penalty; Checkout is the
  native store sheet.
- Confirmations (leave lesson, delete download, delete account) use
  dialogs with explicit consequences; destructive actions are never the
  default button.

### 3.3 Deep links

| Link target | Opens | If signed out |
|---|---|---|
| Lesson / course / category | That content (tier-checked) | Login, then continue to target |
| Review due (from notification) | Review Session | Login, then Review |
| Streak / achievement | Streak Calendar / Achievements | Login, then target |
| Premium offer | Subscription Plans (Paywall) | Login/Register first |
| Email verification / password reset | Respective flow with token | Works signed-out by design |
| Word detail | Word Detail | Login, then target |

- Deep links never bypass tier gating or auth; the server re-checks
  entitlement on content fetch.
- Unknown/expired links land on HomeScreen (or Login) with a plain
  explanation, never a crash or blank page.

---

## 4. Global state and error patterns

| Situation | Pattern on every page |
|---|---|
| First load | Skeleton matching final layout; no layout jump on arrival |
| Refresh | Pull-to-refresh where lists exist; existing content stays visible |
| Empty | Illustration/icon, one-line reason, one primary next action |
| Network error | Inline error card + Retry; cached content (if any) stays usable and is labelled |
| Server error | Plain message + Retry; support link after repeated failure |
| Session expired | Route to Login with explanation; return to prior page after sign-in |
| Tier locked | Lock badge + explanation + options (Premium / pack / free path) |
| Offline | Offline banner; downloaded content available; actions queue to sync |
| Form validation | Inline field errors, summary on submit, focus moves to first error |
| Success action | Confirmation (snackbar/dialog) naming what happened |

- Error copy never exposes HTTP codes, tokens, or internal identifiers.
- Every retry is safe: no duplicate XP, purchases, or submissions.
- Loading indicators have screen-reader announcements; errors are
  announced assertively.

---

## 5. HomeScreen — complete specification

**Purpose:** the learner's daily hub. One glance answers: *How am I doing
today? What should I do next?* Everything else is secondary.

> ### 🚫 HomeScreen advertising rule (hard product rule BR-ADS-01, feature F-102)
>
> **The HomeScreen NEVER displays advertisements.** This applies to every
> tier (Free, Premium, One-Time Purchase), every release, and every AdMob
> format: **no banner, no interstitial, no native ad, no rewarded ad, and
> no app-open ad presented over or from the HomeScreen.**
>
> - There is **no ad placeholder space** anywhere in the layout below; no
>   section reserves height "for an ad," and no layout shift may occur
>   because an ad loaded or failed.
> - Returning to HomeScreen (tab switch, post-lesson, app resume, cold
>   start) must never trigger an interstitial.
> - **Acceptance criteria:** (1) automated UI tests assert no ad view
>   exists in the HomeScreen widget tree for a Free account; (2) manual QA
>   verifies cold start, tab return, post-lesson return, and app resume;
>   (3) any ad appearing on HomeScreen is a release-blocking bug.
> - The only promotional element permitted is the first-party Premium
>   upsell card (§5.11), which is **not an advertisement**, is never filled
>   by an ad network, and is dismissible and frequency-capped.

**Entry points:** login, Home tab, app resume, deep-link fallback.
**Auth:** required. **Tier:** all tiers; content within sections is
tier-labelled. **Phase:** MVP. **Ads: NO — never (see rule above).**

Sections appear **in this exact order**. A section with nothing to show
uses its empty state or is omitted per its rule below — sections are never
replaced by ads or filler.

### 5.1 Header — greeting, streak, XP

- **Content:** time-aware greeting with learner's display name; avatar;
  streak flame with day count; total XP (and level); notifications bell
  with unread badge (Phase 2 inbox); settings gear.
- **Components:** Material 3 top app bar; streak/XP chips; avatar button.
- **Data source:** profile + gamification summary API.
- **States:** loading → skeleton chips (name area reserved, no jump);
  empty → new learner sees streak 0 / XP 0 honestly, greeting without
  fake history; error → header renders with cached values if available,
  else neutral greeting and retry affordance in body.
- **Personalization:** greeting by local time; name from profile;
  streak-at-risk styling only if today's goal is unmet and the learner
  opted into streak reminders.
- **Tap actions:** avatar → Profile; streak chip → Streak Calendar;
  XP chip → Progress Dashboard; bell → Notifications Inbox; gear → Settings.

### 5.2 Daily goal ring

- **Content:** circular progress ring for today's goal (XP and/or minutes,
  per learner setting F-54), numeric "x of y" label, goal-met state.
- **Components:** Material 3 circular progress with centre label; text
  equivalent for screen readers ("60 percent of today's goal").
- **Data source:** daily progress API (today, learner timezone).
- **States:** loading → ring skeleton at 0% with shimmer label; empty →
  goal not set yet: prompt to set a goal (defaults offered, F-11);
  error → last known value labelled stale, or neutral ring + retry.
- **Personalization:** goal size from settings; ring celebrates (subtle
  animation, respects reduced motion) when the goal is met.
- **Tap actions:** ring → Daily Plan; goal-met state → optional extra
  lesson suggestion (never required).

### 5.3 Continue Learning

- **Content:** the single most relevant next lesson: course/unit/lesson
  title, CEFR level, skill, estimated minutes, progress within course,
  Resume/Start button. If mid-lesson, "Resume" with position.
- **Components:** prominent Material 3 card, progress bar, primary button.
- **Data source:** learning-path position + last activity API.
- **States:** loading → card skeleton; empty → brand-new learner sees
  "Start your first lesson" pointing at Pre-A1/A1 path start (real
  content, not a demo); course finished → congratulations state with next
  recommended course; error → retry card, other sections still usable.
- **Personalization:** follows placement level and path position; respects
  tier (if next lesson is Premium-locked, card says so and offers the
  free alternative plus paywall option — it never silently swaps content).
- **Tap actions:** card/button → Lesson Player (or Course Detail if the
  course is not started).

### 5.4 Daily Plan tasks

- **Content:** today's task list (lessons, review, practice) with
  checkmarks, XP values, estimated minutes; "View full plan" link.
- **Components:** checklist rows; completed rows struck through with
  check icon (not colour-only).
- **Data source:** daily plan API (F-53).
- **States:** loading → 3 skeleton rows; empty → all tasks done:
  completion celebration + optional extra; plan not yet generated →
  brief generating state, then tasks or honest error + retry.
- **Personalization:** generated from level, path position, due reviews,
  daily goal, and weak areas (Phase 2); tasks the learner cannot access
  are tier-labelled.
- **Tap actions:** task row → its lesson/review/practice page; header →
  Daily Plan page.

### 5.5 Review Due card

- **Content:** number of SRS items due now, estimated review minutes,
  "Start review" button; if none due, next due time.
- **Components:** card with count badge and primary/secondary button.
- **Data source:** SRS due-count API; must agree with Daily Plan and
  Review tab badge.
- **States:** loading → skeleton count; empty (0 due) → calm "All caught
  up" state with next due time, button becomes "Practice anyway"
  (optional, clearly labelled as extra practice); error → retry, count
  never guessed.
- **Personalization:** due set is per-learner; large backlogs show a
  capped session size with reassurance, not an overwhelming total alone.
- **Tap actions:** button → Review Session (SRS).

### 5.6 Learning Path progress

- **Content:** current course path snapshot: unit map mini-view or
  progress bar, units completed/total, current unit name, CEFR level.
- **Components:** horizontal unit nodes or progress bar; level chip.
- **Data source:** enrolment/path progress API.
- **States:** loading → skeleton bar; empty → no course started: prompt to
  choose a course (→ Course Selection); error → retry inline.
- **Personalization:** shows the learner's active course; switching course
  is available from Course Selection, not by swiping here.
- **Tap actions:** card → Learning Path (Unit Map) for the active course.

### 5.7 Category shortcuts

- **Content:** shortcut chips/cards to categories — by default the
  learner's most relevant categories (e.g. their path category plus
  popular starters), with "See all 15" leading to full Category Browse.
- **Components:** horizontally scrollable chips or 2-row grid; category
  icon + name; CEFR range hint.
- **Data source:** category catalogue API (exactly 15 categories) +
  learner activity for ordering.
- **States:** loading → skeleton chips; empty → cannot happen if catalogue
  loaded (15 categories always listed in full browse); catalogue error →
  section shows retry, rest of HomeScreen unaffected.
- **Personalization:** ordering by recent/frequent categories; names are
  exactly the 15 canonical category names (see §2).
- **Tap actions:** shortcut → that category in Category Browse / its
  course list; "See all" → Category Browse.

### 5.8 Recommended course

- **Content:** one recommended course card: title, category, CEFR level,
  skills, lesson count, tier label, why-recommended line (e.g. "Matches
  your A2 level").
- **Components:** course card with cover art (original/licensed), tier
  badge, "View course" button.
- **Data source:** recommendation API (level, goals, history); falls back
  to level-appropriate popular course with honest labelling.
- **States:** loading → card skeleton; empty → no suitable course:
  section omitted (never filled with an ad or unrelated filler);
  error → section omitted or retry, per error severity.
- **Personalization:** never recommends a course far above/below level
  without saying so; never recommends already-completed courses as new.
- **Tap actions:** card → Course Detail.

### 5.9 Achievements teaser

- **Content:** most recent badge earned and/or nearest badge to unlock
  with progress ("2 of 5 listening lessons").
- **Components:** badge icon, name, progress bar; "View all" link.
- **Data source:** achievements API (F-68).
- **States:** loading → skeleton; empty → new learner sees first
  achievable badge and how to earn it; error → section omitted quietly
  (non-critical) with retry on pull-to-refresh.
- **Personalization:** nearest-to-unlock chosen by real progress.
- **Tap actions:** card → Achievements / Badges.

### 5.10 Leaderboard teaser

- **Content:** learner's current league rank and XP this week, top-3
  mini-list (display names only). Phase 2 (F-70/F-96); omitted entirely
  until leagues ship — no placeholder.
- **Components:** rank chip, compact list; opt-out respected.
- **Data source:** leaderboard API.
- **States:** loading → skeleton rows; empty → opted out or no league yet:
  section omitted or shows join explanation; error → omitted quietly.
- **Personalization:** level-banded league; learner's row highlighted.
- **Tap actions:** card → Leaderboard / League.

### 5.11 Premium upsell card (first-party promotion — NOT an advertisement)

- **Content:** Premium benefits summary and "See plans" button. Prices are
  TBD and, when shown, come from the store at runtime.
- **Nature:** this is a **first-party product promotion, not an
  advertisement**. It is never served or filled by AdMob or any ad
  network, carries no third-party tracking, and does not weaken the
  HomeScreen no-ads rule (§5, F-102).
- **Rules:** shown only to non-Premium learners; **dismissible** with a
  clear close control; **frequency-capped** (exact cap in
  [monetization.md](monetization.md) — e.g. after dismissal, hidden for a
  defined period); never blocks or delays learning content; never mimics
  a lesson, system dialog, or ad.
- **Decision point:** if product prefers zero promotion on HomeScreen,
  this section is removed entirely; the no-ads rule stands either way.
  Until that decision is reversed, dismissible + frequency-capped is the
  binding behaviour.
- **States:** loading → section absent until entitlement known (never
  flash an upsell at a Premium learner); Premium learner → section never
  renders; error determining entitlement → section hidden.
- **Tap actions:** "See plans" → Subscription Plans (Paywall); close →
  dismiss and record cap timestamp.

### 5.12 HomeScreen global behaviour

- Pull-to-refresh reloads all sections; partial failures degrade per
  section (one failed card never blanks the screen).
- Sections load independently with skeletons; above-the-fold sections
  (header, goal, continue) prioritise.
- Offline: cached HomeScreen renders with offline banner; Continue
  Learning points at downloaded content where available.
- **No advertisements in any state** — loading, empty, error, offline, or
  success — and no reserved space for them (§5 rule).

---

## 6. Per-page specifications

Conventions: **Ads** repeats the inventory decision. Feature IDs refer to
[feature_list.md](feature_list.md). Every page implements loading / empty /
success / error per §1 and §4; only page-specific states are spelled out.

### 6.1 Entry and account pages

**Splash** (F-01) · Ads: NO · Phase: MVP
- Shows brand, restores session, routes to HomeScreen (signed in),
  Onboarding/Login (signed out), or a deep-link target.
- States: loading is the page itself (brief, with progress if slow);
  error (corrupt session) → Login with explanation; never hangs silently.

**Onboarding** (F-02, F-11) · Ads: NO · Phase: MVP
- Short carousel: what the app does, how learning works (lessons + SRS +
  streak), goal-setting (reason, daily goal). Skippable at every step.
- Ends at Register/Login (or guest mode if F-12 ships). Replayable from
  Settings without resetting progress.

**UI Language Selection** (F-03, F-139) · Ads: NO · Phase: MVP
- Lists available interface languages (MVP set TBD); selection applies
  immediately and persists; learning language remains English.
- Empty/error: if a language pack fails to load, keep current language
  and explain; never leave the UI in a mixed/broken state.

**Login** (F-05) · Ads: NO (auth) · Phase: MVP
- Email + password, show/hide password, links to Register and Forgot
  Password. Generic credential error; rate-limit messaging; loading
  disables submit; success → HomeScreen (or pending deep link).

**Register** (F-04) · Ads: NO (auth) · Phase: MVP
- Email, password (strength guidance), display name; Terms/Privacy links
  with explicit acceptance. Validation inline; duplicate-email error is
  helpful without leaking account details beyond necessity.
- Success → Email Verification prompt + Placement Test offer (skippable).

**Forgot Password** (F-06) · Ads: NO (auth) · Phase: MVP
- Email entry; always shows the same "if an account exists, we sent a
  link" confirmation (no account enumeration). Reset link opens a
  set-new-password form with expiry handling and clear error states.

**Email Verification** (F-07) · Ads: NO (auth) · Phase: MVP
- Explains why verification matters, shows the address, resend with
  cooldown timer, change-email path. Verified state confirms and returns
  the learner to the gated action they came from.

**Placement Test** (F-09) · Ads: NO (measurement) · Phase: MVP
- Adaptive original items across skills; progress indicator without a
  visible "score"; quit/skip options with confirmation. Interruption
  resumes or restarts cleanly. No feedback that teaches answers mid-test
  if that would distort measurement (policy in learning_system.md).

**Placement Result** (F-10) · Ads: NO · Phase: MVP
- Estimated CEFR level (Pre-A1–C2) in plain language, what it means,
  recommended course/path, accept or choose a different level.
- States: result is saved before display; save failure shows retry and
  does not lose the result.

### 6.2 Learning pages

**Course Selection** (F-19, F-22) · Ads: Yes (Free list banner) · MVP
- Courses filtered by category/level/skill; "right for my level" grouping;
  tier labels on every card. Empty filter result → clear-filters action.

**Category Browse** (F-18) · Ads: Yes (Free list banner) · MVP
- All **15 categories** (§2) with icon, purpose line, CEFR range, course
  count, learner progress per category. A category without published
  content shows an honest empty/coming-soon state — never fake courses.

**Course Detail** (F-20) · Ads: Yes (Free only, never over CTA) · MVP
- Title, category, CEFR level, skills, outcomes, unit/lesson syllabus,
  estimated time, tier/gating explanation, Start/Resume button, download
  button (Premium, Phase 2), bookmark toggle.
- Locked course: syllabus visible, lessons labelled; CTA offers Premium /
  pack / free sample lesson where one exists.

**Learning Path (Unit Map)** (F-21) · Ads: Yes (Free, between units) · MVP
- Sequenced units and lessons with completed/current/locked states;
  sequence-locks and tier-locks look different and explain themselves.
- Progress matches server after sync; current lesson is auto-scrolled
  into view with a "continue" affordance.

**Lesson Player** (F-29) · Ads: NO (focus) · MVP
- Teach → practice → check flow; progress bar; audio controls with speed
  and transcript where relevant; exit with confirm + resume (F-50).
- Asset failure (audio/image) shows inline error + retry; lesson remains
  completable or exits gracefully without losing prior answers.

**Exercise Player** (F-30–F-48) · Ads: NO (focus) · MVP
- One exercise at a time across all exercise types; immediate specific
  feedback with explanation; hint affordance; answer checking that
  cannot be gamed by the client; accessible input for every type.

**Lesson Result** (F-49) · Ads: NO on the page itself · MVP
- Score, XP earned, new/reviewed words, streak effect, next-step CTA.
  An interstitial (Free only, capped) may appear only *after* the learner
  dismisses this page at a natural break — never over the result, never
  on return to HomeScreen (F-102).

**Daily Plan** (F-53, F-54) · Ads: Yes (Free, below tasks) · MVP
- Full task list with checkmarks, goal ring, estimated total time, edit
  goal link. All-done empty state celebrates and offers optional extra.

**Review Session (SRS)** (F-55, F-56) · Ads: NO (focus) · MVP
- Due items as mixed exercises/flashcards; grading reschedules items;
  session summary at the end. Zero-due empty state shows next due time.

**Vocabulary List** (F-57) · Ads: Yes (Free list banner) · MVP
- Learned words with mastery state, search/filter, sort (recent, A–Z,
  mastery). New learner empty state explains words arrive via lessons.

**Word Detail** (F-58) · Ads: Yes (Free only) · MVP
- Word, pronunciation audio, meaning(s), original example sentences,
  collocations, mastery/SRS state, bookmark, "practice this word" action.

**Listening Practice** (F-35, F-36) · Ads: NO (focus) · MVP
- Audio-first lessons: play/pause, speed control, replay, transcript
  (revealed per pedagogy rules), comprehension questions, dictation
  (Phase 2). Audio failure → error + retry, never a silent dead player.

**Speaking Practice** (F-38–F-40) · Ads: NO (focus) · MVP
- Prompts, model audio, record/playback of learner voice, shadowing;
  microphone permission requested in context with a no-mic fallback path.
  Speech-recognition scoring is Phase 2 Premium (F-39) and must state its
  limits honestly.

**Reading Practice** (F-41) · Ads: NO (focus) · MVP
- Original passages at declared CEFR level, tap-a-word lookup, questions,
  reading-time estimate. Text size respects accessibility settings.

**Writing Practice** (F-42, F-43) · Ads: NO (focus) · MVP
- Guided prompts, word bank, drafting area with autosave, model answer
  after attempt, self-check rubric; automated/human feedback Phase 3.

**Grammar Library** (F-18, category 3) · Ads: Yes (Free list banner) · MVP
- Grammar topics by CEFR level with explanation pages and linked drills;
  search within library; tier labels on advanced topics.

**Search** (F-81–F-83) · Ads: Yes (Free, below results) · MVP
- Searches courses, lessons, words; results grouped and labelled with
  category, level, tier. No-results state suggests alternatives; locked
  results are labelled, not hidden.

**Bookmarks / Favorites** (F-84) · Ads: Yes (Free list banner) · MVP
- Saved lessons/words/courses with remove actions and undo. Empty state
  explains how to bookmark from content pages.

**Offline Downloads** (F-85–F-87) · Ads: NO · Phase: Phase 2, Premium
- Downloaded items with sizes, total storage, delete (confirmed),
  Wi-Fi-only toggle, download progress and failure retry. Subscription
  lapse behaviour explained before it happens (monetization.md).

### 6.3 Progress and social pages

**Progress Dashboard** (F-73–F-79) · Ads: Yes (Free, below fold) · MVP
- XP/level, streak, daily-goal history, skill breakdown, CEFR progress
  estimate (labelled as estimate), vocabulary mastery, course completion.
- New learner: honest zeroes + first-lesson CTA. Charts have text
  equivalents; nothing is colour-only.

**Achievements / Badges** (F-68) · Ads: Yes (Free only) · MVP
- Earned badges with dates; locked badges with how-to-earn and progress.
  Unlock celebration respects reduced motion.

**Leaderboard / League** (F-70, F-96) · Ads: Yes (Free only) · Phase 2
- Weekly level-banded ranking, display names/avatars only, learner row
  highlighted, opt-out in Settings. Empty league state explains timing.

**Streak Calendar** (F-66, F-67) · Ads: Yes (Free only) · MVP
- Month view of study days, current/longest streak, freezes available
  (Phase 2). Timezone-correct; missed days shown neutrally, never shaming.

**Notifications Inbox** (F-93) · Ads: NO · Phase: Phase 2
- Notification history with read/unread, deep links to targets, clear-all.
  Empty state explains reminders can be enabled in Settings.

### 6.4 Profile, settings, and support pages

**Profile** (F-13) · Ads: Yes (Free, below fold) · MVP
- Avatar, display name, level, streak, XP, plan status (Free/Premium/
  packs owned), links to Edit Profile, Bookmarks, Downloads, Purchases,
  Settings. Premium status shown accurately from server entitlement.

**Edit Profile** (F-14) · Ads: NO (account) · MVP
- Display name, avatar, learning goal, daily goal, level override.
  Validation inline; save states (saving/saved/error) explicit.

**Settings** (F-137–F-145) · Ads: NO · MVP
- Sections: Account (email, password, deletion), Learning (goal, level,
  reminders), Notifications (per-type, quiet hours), Appearance (theme,
  UI language), Accessibility (link), Privacy (analytics, ad consent),
  Subscription (manage/restore), Help, Legal, About, Sign out.
- Changes apply immediately and persist; account-level prefs sync.

**Accessibility Settings** (F-140–F-143, F-149) · Ads: NO · MVP
- Text size, reduced motion, sound effects, autoplay audio, default
  playback speed, contrast options (Phase 2). Live preview where feasible.

**Help & Support** (F-146) · Ads: NO · MVP
- Searchable FAQ, contact form/email, app version auto-attached to
  support requests with learner consent. Offline: FAQ cached, contact
  queued with honest status.

**Terms of Service / Privacy Policy / About** (F-147) · Ads: NO · MVP
- Readable in-app legal text (versioned, dated), About shows version,
  build, credits, and open-source licences. Reachable signed-out from
  Register and Paywall. Load failure falls back to cached copy labelled
  with its version date.

**Account Deletion** (F-15) · Ads: NO (account) · MVP
- Explains exactly what is deleted, subscription-cancellation warning,
  re-authentication, typed/checkbox confirmation, final success state
  signed out. Deletion is honoured server-side; no dark patterns.

### 6.5 Monetization pages

**Subscription Plans (Paywall)** (F-103, F-106) · Ads: NO · MVP
- Premium benefits, plans with store-provided prices (TBD until launch),
  billing period, renewal/cancellation terms, trial terms if offered,
  Restore Purchases link, Terms/Privacy links. Dismissible without
  penalty; no fake countdowns or pre-ticked options.
- States: price-loading skeleton; store-unavailable error with retry and
  "keep learning free" exit; already-Premium state shows plan management
  instead of a purchase pitch.

**One-Time Purchase Store** (F-105, F-107) · Ads: NO · Phase 2
- Pack catalogue (category/topic packs) with contents, level, price from
  store (TBD), owned state. Owned packs open their content directly.

**Checkout (Store Sheet)** (F-108) · Ads: NO · MVP
- Native Google Play / App Store sheet; app handles success (entitlement
  verified server-side, ads removed for Premium), cancellation (no
  change, calm message), pending (explained, resolved on next launch),
  and failure (retry guidance, no double charge).

**Purchase History** (F-110) · Ads: NO · MVP
- Purchases with date, item, status, store receipt reference; refund
  guidance linking to store policy. Empty state for no purchases.

**Restore Purchases** (F-109) · Ads: NO · MVP
- One-tap restore with progress, success summary of what was restored,
  honest "nothing found" state with account/store troubleshooting tips.

---

## 7. Assumptions

1. One learner account per person; no child/parental-control flows until
   a dedicated spec exists.
2. Content is team-authored in Django Admin; no user-generated lessons in
   MVP–Phase 2, so no content-moderation pages are specified yet.
3. Store billing (Google Play / App Store) is the only payment rail in MVP.
4. Dev backend `127.0.0.1:8000` is development-only; production endpoints
   are configuration, never hard-coded page behaviour.
5. English is the learning language; UI localisation covers interface
   strings, not translated lessons, in MVP.
6. Leaderboard, downloads, inbox, and store pages are Phase 2 as marked;
   their navigation entries appear only when the features ship (no dead
   links, per §1 rule 3).

## 8. Open Questions

1. Premium prices, trial length, and launch pack list/prices — all TBD
   (see [monetization.md](monetization.md)).
2. HomeScreen upsell card (§5.11): keep dismissible/frequency-capped, or
   remove promotion from HomeScreen entirely? (No-ads rule holds either
   way.)
3. Interstitial policy: exact natural breaks and frequency caps for Free
   learners outside HomeScreen/focus/auth/paywall pages.
4. Do One-Time Purchase owners see ads inside owned pack content?
   (Assumed no; ads elsewhere until Premium.)
5. Guest mode: which pages are reachable signed-out beyond §2, and how
   does guest progress merge on registration?
6. Email verification gating: which actions require a verified email?
7. MVP UI language set and rollout order.
8. Bottom-nav Review tab behaviour when zero items are due (empty state
   vs. practice-anyway) — confirm with learning_system.md.
9. Social sign-in (F-08) timing and its effect on Login/Register layout.
10. Minimum Android/iOS versions; tablet layout expectations for each page.

---

*End of application pages. Feature definitions and IDs are in
[feature_list.md](feature_list.md); the HomeScreen no-ads rule is feature
F-102 there and §5 here.*
