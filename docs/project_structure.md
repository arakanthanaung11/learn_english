# Learn English — Project Structure

> **Status:** Day 2 specification (documentation only). This document defines
> where code **will** live. It creates nothing: no folders, no code, no
> packages, and no backend exist because of this file. The current codebase
> is still the stock Flutter counter demo (see §2).
>
> **Fixed decisions applied here:** Flutter app at the repository root
> (existing); Django backend proposed under `backend/`; documentation under
> `docs/`; Riverpod (state management + dependency injection), GoRouter
> (routing), Dio (HTTP), Freezed + `json_serializable` (immutable models /
> DTOs), Drift (local SQLite database); feature-first Flutter with
> per-feature `presentation` / `application` / `domain` / `data` layers;
> Django modular monolith with 22 named apps (§9.2); API under `/api/v1/`;
> development backend `127.0.0.1:8000`, Android emulator `10.0.2.2:8000`;
> **BR-ADS-01 — HomeScreen never displays advertisements**, enforced
> structurally (§6); levels **A0 = Pre-A1 foundation**, then **A1–C2**.
>
> **Priorities (from Day 1):** content quality, learning effectiveness,
> retention — in that order. Structure serves those; it is not a goal in
> itself, and a solo developer must be able to hold the whole map in mind.

## Related documents

Day 1 (existing, authoritative for product behaviour):

- [PRD.md](PRD.md) — product requirements, phased scope, BR-ADS-01 (§7)
- [SRS.md](SRS.md) — functional / non-functional requirements, business rules
- [product_vision.md](product_vision.md) — vision, the 15 categories, segments
- [feature_list.md](feature_list.md) — feature IDs (F-xx) and tiers
- [application_pages.md](application_pages.md) — page inventory, HomeScreen spec
- [learning_system.md](learning_system.md) — CEFR path, lessons, SRS, gamification
- [monetization.md](monetization.md) — tiers, AdMob placement rules, paywall
- [technical_requirements.md](technical_requirements.md) — stack and engineering requirements
- [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) — A0/Pre-A1 to C2 outcomes

Day 2 companions (same folder; this document links to them so the set is
navigable as each lands — a link whose target is not yet written is a
planned companion, not a claim that it exists):

- [architecture.md](architecture.md) — system architecture and data flows
- [architecture_decisions.md](architecture_decisions.md) — ADRs behind the fixed decisions
- [technology_stack.md](technology_stack.md) — chosen packages/versions and rationale

Where this document and a Day 1 document disagree on **behaviour**, Day 1
wins and this document is fixed. Where Day 1 left a choice open (for example
[technical_requirements.md](technical_requirements.md) §4.3 asked for one
state-management approach to be chosen by ADR), the Day 2 fixed decisions
above close it: Riverpod, GoRouter, Dio, Freezed + `json_serializable`,
Drift. The reasoning belongs in
[architecture_decisions.md](architecture_decisions.md), not repeated here.

---

## 1. Structure principles

1. **Feature-first, not layer-first (Flutter) / app-per-bounded-context
   (Django).** Everything about vocabulary lives together; a change to
   vocabulary touches one feature folder and one Django app, not five
   horizontal layers across the repo.
2. **One repository, two deployables.** Flutter at the root (where it
   already is — moving it into a subfolder would churn every tool path for
   no benefit), Django in `backend/`, docs in `docs/`. No monorepo tooling,
   no separate repos until a real need appears (§13).
3. **Dependencies point inward and downward only** (§10). `core` depends on
   nothing in the app; features depend on `core` and on their own domain
   layer; features never import another feature's internals.
4. **The structure must make forbidden things hard, not just discouraged.**
   The canonical example is BR-ADS-01: ad code is physically unreachable
   from the `home` feature (§6). The same idea applies to secrets (never in
   the tree, §8.4/§9.6) and to DTOs (never in presentation, §5.3).
5. **Create folders when the first real file needs them, not before**
   (§13). The trees below are the target map, not a Day 2 scaffolding
   checklist. Empty folders are deleted by Git anyway and mislead readers
   into thinking a feature exists.
6. **Boring, conventional names.** A new reader (including future-you)
   should guess where a file lives before searching. Clever structure is a
   maintenance tax a solo developer pays alone.
7. **Generated code sits next to its source and is never hand-edited**
   (§8.2). If a file says "GENERATED CODE", the fix is in the source file
   plus a `build_runner` run.
8. **Categories are content, not code.** The 15 categories
   ([PRD.md](PRD.md) §5.1) and the A0/A1–C2 levels are seeded reference
   data with stable slugs/codes, served by the API. There is no
   `features/ielts_preparation/` folder per category and no folder per
   CEFR level; skills (listening, speaking, …) are features, categories
   are data. Renaming a category is a data migration plus a PRD change,
   never a folder rename.
9. **A0 naming:** internally the foundation level's code is `a0`
   (enum value / DB code / API value); user-facing copy calls it the
   **Pre-A1 foundation track** feeding into A1. Per Day 1 it is not
   marketed as an official CEFR level and is not a purchasable level.
   A1–C2 are the marketed levels. One concept, two labels — code uses
   `a0`, learners see "Pre-A1".

## 2. Current repository state (honest baseline)

Verified against the working tree when this document was written:

- Flutter project at the root, package name **`learn_english1`**
  (`pubspec.yaml`), Dart SDK constraint `^3.10.8`, version `1.0.0+1`.
- `lib/` contains exactly one file: `lib/main.dart`, the stock counter
  demo (`MyApp` / `MyHomePage`, "Flutter Demo" title, deep-purple seed).
- `test/` contains exactly one file: `test/widget_test.dart`, the stock
  counter-increments smoke test importing `package:learn_english1/main.dart`.
- Platform folders are the Flutter template defaults: `android/`
  (application ID still the template `com.example.learn_english1`),
  `ios/`, plus `linux/`, `macos/`, `web/`, `windows/` — the last four are
  **not** product targets (Android + iOS only, per Day 1) and are
  candidates for removal during migration (§12), not surfaces to maintain.
- `pubspec.yaml` declares 13 third-party dependencies, **none imported**
  anywhere in `lib/`: `audioplayers`, `get`, `cached_network_image`,
  `provider`, `animations`, `shimmer`, `dio`, `workmanager`,
  `permission_handler`, `path_provider`, `flutter_secure_storage`,
  `photo_view`, `extended_image` (plus `cupertino_icons`). Several are
  unpinned (`cached_network_image`, `permission_handler` have no version;
  `flutter_secure_storage` is `any`). This is debt to audit (§12.2), not a
  foundation.
- `docs/` holds the nine Day 1 documents listed above. There is **no**
  `backend/`, no Django project, no database, no CMS, and no product
  feature yet. `analysis_options.yaml` includes `flutter_lints` defaults.

Everything from §3 onward is the **proposed target**. Items marked
*(proposed)* do not exist yet; unmarked platform/root items exist today.

## 3. Repository top-level tree

```text
learn_english/                        # repo root = Flutter app root (existing)
├── README.md                         # (existing) dev setup incl. backend URLs (§8.4)
├── PROJECT_STATUS.md                 # (existing) status notes
├── pubspec.yaml                      # (existing) package learn_english1 — see §12
├── pubspec.lock                      # (existing) committed; reproducible builds
├── analysis_options.yaml             # (existing) lints; import rules added later (§10.1)
├── .gitignore                        # (existing) must cover .env, generated secrets (§8.4)
├── .env.example                      # (proposed) Flutter-side example only, no secrets
├── lib/                              # Flutter app code (§4–§6)
├── test/                             # unit + widget tests mirroring lib/ (§8.1)
├── integration_test/                 # (proposed) end-to-end flows on device/emulator
├── assets/                           # (proposed) bundled assets (§8.3)
├── android/                          # (existing) Android host app, flavors (§8.4)
├── ios/                              # (existing) iOS host app, flavors/schemes (§8.4)
├── backend/                          # (proposed) Django modular monolith (§9)
├── docs/                             # (existing) Day 1 + Day 2 documentation
└── .github/                          # (existing) CI workflows when added (§14)
```

Notes:

- **No `frontend/` wrapper.** The Flutter project already lives at the
  root; wrapping it would break IDE/tooling assumptions and every path in
  Day 1 docs for zero gain. `backend/` is the only new top-level code
  folder, which keeps "which half am I in?" obvious.
- `linux/`, `macos/`, `web/`, `windows/` exist today as template output.
  They are omitted from the target tree deliberately: Day 1 scope is
  Android + iOS, and every extra platform folder is build/CI surface a
  solo developer must keep green. Removal is a migration step (§12), done
  as its own reviewed change — not silently, and not in this document.
- Nothing else goes at the root. Scripts, if they appear, go in
  `backend/scripts/` or `tool/` (Dart convention) only when a second
  script justifies the folder (§13).

## 4. Flutter `lib/` tree

```text
lib/
├── main.dart                         # entry point only: bootstrap + runApp (§12.1)
├── app/                              # composition root: wires everything together
│   ├── app.dart                      # MaterialApp.router, theme, l10n delegates
│   ├── bootstrap.dart                # env load, error handlers, ProviderScope setup
│   └── app_shell.dart                # bottom-nav shell (Home/Learn/Review/Progress/Profile)
├── core/                             # shared infrastructure; depends on no feature (§5.1)
│   ├── config/                       # env/flavor config, API base URL, feature flags
│   ├── routing/                      # GoRouter setup, route names/paths, guards
│   ├── theme/                        # Material 3 theme, design tokens, typography
│   ├── network/                      # Dio client, interceptors, API error mapping
│   ├── storage/                      # Drift database, secure storage, preferences
│   ├── errors/                       # Failure types, result handling, error reporting
│   ├── localization/                 # l10n helpers (ARB files live in lib/l10n/, §5.1)
│   └── widgets/                      # shared design-system widgets (buttons, cards…)
├── features/                         # one folder per feature (§5.2)
│   ├── auth/                         # login, register, password reset, session
│   ├── onboarding/                   # carousel, UI language, goal setting
│   ├── home/                         # HomeScreen — NO ads, structurally (§6)
│   ├── courses/                      # category browse (15), catalogue, course detail, path
│   ├── lessons/                      # lesson player (teach → practice → check)
│   ├── exercises/                    # exercise player + exercise-type widgets
│   ├── vocabulary/                   # word lists, word detail, flashcards
│   ├── review/                       # SRS review queue + review session
│   ├── listening/                    # listening practice
│   ├── speaking/                     # speaking prompts, record/playback, pronunciation
│   ├── reading/                      # reading passages + questions
│   ├── writing/                      # guided writing tasks
│   ├── grammar/                      # grammar library by level
│   ├── stories/                      # graded stories (later phase, §5.2)
│   ├── assessments/                  # placement test + result, level checks
│   ├── progress/                     # dashboard, skill breakdown, CEFR progress
│   ├── gamification/                 # XP, streaks, badges, leagues (display side)
│   ├── subscriptions/                # paywall, plans, one-time packs, restore
│   ├── advertisements/               # AdMob, allow-listed placements ONLY (§6)
│   ├── notifications/                # inbox, reminder preferences, push handling
│   ├── community/                    # social features (later phase, §5.2)
│   ├── teacher_resources/            # teacher-facing resources (later phase, §5.2)
│   ├── settings/                     # account, learning, appearance, accessibility
│   └── profile/                      # profile view/edit, bookmarks/downloads entry points
└── l10n/                             # ARB translation files + generated localizations
    ├── app_en.arb                    # template ARB (source language)
    └── app_<locale>.arb              # one file per shipped UI locale
```

Entry-point rule: `main.dart` stays tiny forever. It calls bootstrap and
`runApp`; it never grows feature logic, route tables, or theme definitions.
If `main.dart` needs a second screen's worth of code, that code belongs in
`app/` or a feature.

## 5. Flutter structure in detail

### 5.1 `core/` — shared infrastructure

`core/` holds only things that are (a) used by two or more features or
(b) app-wide infrastructure. A helper used by one feature lives in that
feature until a second feature genuinely needs it (§13). `core/` imports
nothing from `features/` — ever (§10.1).

| Folder | Contents | Rules |
|---|---|---|
| `core/config/` | Flavor/environment definitions (`dev`/`staging`/`prod`), `AppConfig` (API base URL, AdMob IDs per flavor, analytics keys), feature-flag reader | Values come from `--dart-define` / flavor config, never hardcoded secrets; dev default API base `http://127.0.0.1:8000`, emulator override `http://10.0.2.2:8000` (§8.4). No feature code reads `String.fromEnvironment` directly — it reads config through a Riverpod provider. |
| `core/routing/` | GoRouter instance provider, route path/name constants, auth/onboarding redirect guards, deep-link parsing | Route constants are the single source of truth for paths; features register their routes here or expose a route list that `app/` composes. Guards are centralised: signed-out / not-onboarded users cannot deep-link into learner pages. Returning to HomeScreen triggers nothing ad-related — there is no ad code path to trigger (§6). |
| `core/theme/` | Material 3 `ThemeData` (light/dark from brand seed), color/typography/spacing/radius tokens, component themes | Design tokens are constants/theme extensions, not magic numbers in widgets. HomeScreen has no ad slot, placeholder, or reserved ad space in any theme or state. |
| `core/network/` | Dio instance provider, auth-header + token-refresh interceptors (single-flight refresh), timeouts, retry for idempotent requests only, mapping of the backend error envelope to `Failure` types, request-ID / app-version / locale headers | Exactly one HTTP client abstraction for the whole app. Features never construct their own `Dio()`. Certificate validation is never disabled; cleartext HTTP exists only in the dev flavor. |
| `core/storage/` | Drift database definition + DAOs/tables for structured local data (cached content metadata, review queue, sync outbox, bookmarks), secure-storage wrapper for tokens, plain preferences wrapper for non-secret settings | Tokens/secrets only in platform secure storage (Keychain/Keystore), never in preferences or Drift. Drift schema changes ship with migrations and migration tests. Logout/account-deletion clearing rules live here, called by `auth`. |
| `core/errors/` | `Failure` hierarchy (network, auth, entitlement, validation, unknown), result/either helpers if adopted, global error reporting hook | Presentation shows plain-language messages (localised via error code where applicable); raw codes/stack traces never reach learners. |
| `core/localization/` | Locale state/provider, formatting helpers (dates, numbers) | UI strings live in ARB files under `lib/l10n/`; no hardcoded learner-facing strings in widgets. UI locale ≠ content scaffolding language (Day 1, SRS i18n) — scaffolding translations are server content, not ARB entries. |
| `core/widgets/` | Design-system widgets shared across features: buttons, cards, progress ring, skeleton loaders, empty/error state views, lesson-shell pieces | A widget moves here only when a second feature uses it. Feature-specific widgets stay in the feature. Every data-driven surface renders loading / empty / success / error using these shared states. |

### 5.2 `features/` — the 24 features

The feature list aligns with the page inventory in
[application_pages.md](application_pages.md) §2 and the feature groups in
[feature_list.md](feature_list.md). Pages are grouped into the feature that
owns their state and data, not one folder per page.

| Feature | Owns (pages / behaviour) | Phase |
|---|---|---|
| `auth` | Login, Register, Forgot Password, Email Verification, session restore, sign-out (everywhere), account deletion entry | MVP |
| `onboarding` | Splash routing hand-off, onboarding carousel, UI Language Selection, goal setting | MVP |
| `home` | **HomeScreen** only: greeting/streak/XP header, daily goal ring, Continue Learning, Daily Plan summary, Review Due card, Learning Path progress, category shortcuts, recommended course, achievements/leaderboard teasers, Premium upsell card (first-party promotion, **not** an ad). **No advertisements — §6.** | MVP |
| `courses` | Category Browse (the 15 categories), Course Selection, Course Detail, Learning Path (Unit Map), Search, Bookmarks entry (initially; §13) | MVP |
| `lessons` | Lesson Player (teach → practice → check), Lesson Result, resume-interrupted-lesson | MVP |
| `exercises` | Exercise Player and the exercise-type widgets (multiple choice, gap-fill, matching, sentence building, listening questions, true/false, hints, explanations) reused by lessons, review, and skill practice | MVP |
| `vocabulary` | Vocabulary List, Word Detail, flashcard study, learned-words mastery states | MVP |
| `review` | Review Session (SRS), due queue, daily-plan review tasks, catch-up flow | MVP |
| `listening` | Listening Practice (audio + comprehension, dictation, transcript study) | MVP |
| `speaking` | Speaking Practice (prompts, record/playback, shadowing) and Pronunciation Lab drills initially (extract later only if it outgrows this feature, §13) | MVP |
| `reading` | Reading Practice (passages + questions) | MVP |
| `writing` | Writing Practice (guided writing, model answer after attempt) | MVP |
| `grammar` | Grammar Library (topics by CEFR level), grammar drills via `exercises` | MVP |
| `stories` | Graded-reader stories with comprehension checks | Later — create when scheduled (§13); until then story content, if any, is ordinary course content under `courses`/`lessons` |
| `assessments` | Placement Test + Placement Result, CEFR level checks, exam-format practice entry points (IELTS/TOEFL content itself is course data) | MVP (placement); exam depth Phase 2 |
| `progress` | Progress Dashboard, skill breakdown, CEFR progress indicator, vocabulary/course completion stats | MVP |
| `gamification` | XP/level display, Streak Calendar, Achievements/Badges, Leaderboard/League (Phase 2), quests/challenges display. **Awarding** XP/streaks is server-side (`backend` `gamification` app); the client displays and never invents totals. | MVP; leagues Phase 2 |
| `subscriptions` | Subscription Plans (Paywall), One-Time Purchase Store (Phase 2), checkout hand-off to store sheet, Purchase History, Restore Purchases, entitlement state provider other features read | MVP; pack store Phase 2 |
| `advertisements` | AdMob integration behind an allow-listed placement API (§6). Isolated: imported only by features with an approved placement, **never by `home`** (nor auth, placement, focus players, paywall — see [application_pages.md](application_pages.md) ads column). | MVP (Free tier, permitted surfaces) |
| `notifications` | Notifications Inbox (Phase 2), reminder preferences, FCM/APNs token registration + tap-to-deep-link routing | MVP (reminders/push plumbing); inbox Phase 2 |
| `community` | Social features beyond leagues (friends, groups, discussion) | Later — do not create until scoped (§13) |
| `teacher_resources` | Teacher-facing resource browsing/assignment views in-app (the CMS itself is Django Admin, §9) | Later — Phase 2/3 per PRD teacher segment; do not create until scoped |
| `settings` | Settings, Accessibility Settings, notification/appearance/learning preferences, Help & Support, Terms, Privacy, About, Account Deletion confirmation | MVP |
| `profile` | Profile, Edit Profile, entry points to bookmarks/downloads/purchases; Offline Downloads (Phase 2) starts here | MVP; downloads Phase 2 |

Alignment notes:

- **Bottom navigation** (Home / Learn / Review / Progress / Profile,
  [application_pages.md](application_pages.md) §3.1) maps to `home`,
  `courses`, `review`, `progress`, `profile`. The shell widget lives in
  `app/app_shell.dart`; each tab's stack belongs to its feature.
- **The 15 categories are not features.** Everyday Communication,
  Vocabulary Builder, Grammar Foundations, Listening Comprehension,
  Speaking Fluency, Pronunciation Lab, Reading Comprehension, Writing
  Workshop, Business & Professional English, Travel & Survival English,
  Academic English, IELTS Preparation, TOEFL Preparation, Idioms/Phrasal
  Verbs, Culture/News/Media — these are catalogue data browsed through
  `courses`, taught through `lessons`/`exercises`, and practised through
  the skill features. A category never gets a folder.
- **Search, bookmarks, downloads** start as modules inside `courses` /
  `profile` (their entry-point features). They become standalone features
  only when they meet the extraction criteria in §13 — Day 1 treats them
  as cross-cutting (feature_list §8), and premature extraction would
  scatter their state.
- **Entitlement state** is owned by `subscriptions` and exposed as a
  read-only provider; other features ask "is this unlocked?" through that
  interface and never parse receipts or store data themselves. The server
  remains the authority — client gating is UX, not security.

### 5.3 Per-feature internal structure

Every feature uses the same four layers. Small features may start with
fewer files, but the layer folders, once created, always mean the same
thing. Example — `vocabulary`:

```text
features/vocabulary/
├── presentation/                     # widgets + Riverpod providers/notifiers
│   ├── vocabulary_list_page.dart     # Vocabulary List page (four states)
│   ├── word_detail_page.dart         # Word Detail page
│   ├── widgets/
│   │   ├── word_tile.dart            # feature-local widgets
│   │   └── mastery_chip.dart
│   └── providers/
│       ├── vocabulary_list_provider.dart   # AsyncNotifier: loading/empty/data/error
│       └── word_detail_provider.dart
├── application/                      # use cases / orchestration (only when needed)
│   └── mark_word_known.dart          # coordinates repo + review scheduling
├── domain/                           # pure Dart: entities, interfaces, policies
│   ├── vocabulary_item.dart          # Freezed entity (no JSON, no Flutter imports)
│   ├── vocabulary_repository.dart    # abstract interface presentation depends on
│   └── mastery_policy.dart           # pure business rules, unit-testable
└── data/                             # implementations: API, Drift, mappers
    ├── vocabulary_repository_impl.dart
    ├── vocabulary_api.dart           # Dio calls to /api/v1/… (DTOs in/out)
    ├── vocabulary_dto.dart           # Freezed + json_serializable DTO
    ├── vocabulary_dto.g.dart         # GENERATED — never hand-edit (§8.2)
    ├── vocabulary_dto.freezed.dart   # GENERATED — never hand-edit (§8.2)
    └── vocabulary_mapper.dart        # DTO ↔ domain entity conversion
```

Layer responsibilities and hard rules:

- **`presentation/`** renders state and forwards intents. Riverpod
  providers/notifiers live here (or in `application/` when shared by
  several pages of the feature). No Dio calls, no Drift queries, no DTOs,
  no business rules beyond formatting. Loading / empty / success / error
  are explicit states (e.g. `AsyncValue`), never blank screens.
- **`application/`** holds use-case/orchestration code that coordinates
  repositories or spans features through interfaces (e.g. "complete
  lesson → record attempt, refresh progress, check streak"). It is
  **optional per feature**: create it when a notifier starts doing
  multi-step coordination, not by default for CRUD-shaped features.
  Simple features go presentation → domain interface directly.
- **`domain/`** is pure Dart where feasible: Freezed entities, repository
  interfaces, policies (mastery, entitlement display, ad-placement
  eligibility inputs). No Flutter imports, no JSON annotations, no Dio,
  no Drift. This is the most unit-tested layer.
- **`data/`** implements the domain interfaces: API clients using the
  shared Dio from `core/network`, Drift DAOs from `core/storage`, DTOs
  (Freezed + `json_serializable`), and mappers. DTOs never leak upward;
  presentation only ever sees domain entities. Unknown JSON fields are
  ignored; missing required fields become a handled `Failure`, not a
  crash.

A minimal feature (e.g. `settings` at first) may be only
`presentation/` + a preferences call into `core/storage`. Layers are
added when the feature earns them (§13) — but code is never placed in a
layer that contradicts the rules above just because the right folder
does not exist yet; create the folder with its first real file.

## 6. BR-ADS-01 — HomeScreen never shows ads, enforced by structure

> **BR-ADS-01 (non-negotiable, [PRD.md](PRD.md) §7,
> [monetization.md](monetization.md) §1): the HomeScreen must NEVER display
> advertisements** — no banner, interstitial, native, or rewarded ad, and
> no reserved ad-placeholder space — for any tier, in any release. No
> experiment, remote-config flag, or monetization change may override it.

Policy alone fails eventually; structure must make a violation require a
visible, deliberate act. The structure therefore guarantees:

1. **`features/home/` imports nothing from `features/advertisements/`** —
   no widget, provider, placement ID, or preload call. There is no
   HomeScreen placement ID, ad unit, or route in the advertisements
   feature to import even by mistake.
2. **`advertisements` exposes an allow-listed placement API only.**
   Other features request an ad by placement ID from a fixed enum of
   approved surfaces (e.g. category-list banner, below-fold progress
   banner — exact list in [monetization.md](monetization.md) §5.1). A
   placement that is not in the enum cannot be requested; HomeScreen is
   not in the enum and adding it would be a reviewed change to the enum,
   the monetization doc, and this document together.
3. **`core/` and `app/` contain no ad code.** The app shell, router, and
   theme cannot inject an ad into HomeScreen from above. Ad SDK
   initialisation lives inside `advertisements` and is triggered only by
   an approved placement or consent flow — never by app start landing on
   HomeScreen, tab navigation back to Home, deep link, notification tap,
   or resume-from-background.
4. **The Premium upsell card on HomeScreen is first-party promotion, not
   an advertisement** ([application_pages.md](application_pages.md)
   §5.11). It is built from `home` + `subscriptions` entitlement state,
   uses no ad SDK, and must never be implemented by reusing an ad widget
   "because it looks similar".
5. **Eligibility is decided before any ad request:** Premium = no ad
   requests anywhere (BR-ADS-02); consent, frequency caps, and failure
   collapse per [monetization.md](monetization.md) §5. Ad load failure
   collapses the placement without breaking layout and never blocks
   learning content.
6. **Automated guardrails (to implement with the features, specified
   here):** a CI check that fails if any file under `features/home/`
   imports `features/advertisements/` (import lint / grep gate), and the
   `home_screen_never_shows_ads` widget/integration test from
   [technical_requirements.md](technical_requirements.md) §8.6 — Free-tier
   account, test ads filling on approved placements, HomeScreen reached
   via cold start, tab, back, deep link, notification, and resume;
   assert no ad widget/placeholder in the tree and no HomeScreen
   impression recorded. Deleting or skipping that test requires explicit
   owner approval.
7. **Backend mirror:** the Django `advertisements` app (§9.2) holds the
   placement allow-list configuration; no HomeScreen placement row can be
   created through the CMS, and any analytics row claiming a HomeScreen
   impression is a sev-1 bug by construction.

The same isolation pattern protects the other no-ads surfaces (auth,
placement test, lesson/exercise/review focus players, paywall/checkout,
legal/help): those features simply never import `advertisements` either.
HomeScreen is called out because its rule is absolute and permanent.

## 7. Where does new code go? — decision checklist

For any new file, answer in order and stop at the first match:

1. Is it app-wide wiring (routes composition, shell, bootstrap)? → `lib/app/`
   or `backend/config/`.
2. Is it infrastructure used by 2+ features/apps with no domain meaning?
   → `lib/core/<area>/` or `backend/apps/core/`.
3. Does it belong to one learner-facing capability? → that Flutter feature,
   in the layer matching its kind (§5.3): widget/provider →
   `presentation/`, orchestration → `application/`, entity/interface/policy
   → `domain/`, API/DB/DTO → `data/`.
4. Does it own server data or a business rule? → the owning Django app:
   model → `models.py`, write logic → `services.py`, read logic →
   `selectors.py`, HTTP shape → `serializers.py` + `views.py`, CMS →
   `admin.py`, async → `tasks.py`.
5. Is it content (category, course, lesson, word, story text/audio)? →
   **not code at all** — CMS-authored server data (§1, principle 8).
6. None of the above fits without distorting an existing feature/app? →
   apply the creation criteria in §13 before inventing a new folder.

## 8. Tests, generated code, assets, and configuration (Flutter side)

### 8.1 `test/` mirrors `lib/`; `integration_test/` for flows

```text
test/
├── core/                             # mirrors lib/core/
│   ├── network/                      # interceptor, error-mapping tests
│   └── storage/                      # Drift migration tests
├── features/                         # mirrors lib/features/
│   ├── home/
│   │   └── home_screen_never_shows_ads_test.dart   # BR-ADS-01 gate (§6)
│   ├── vocabulary/
│   │   ├── domain/                   # pure unit tests (mastery policy…)
│   │   ├── data/                     # mapper/DTO tests with fixture JSON
│   │   └── presentation/             # widget tests: 4 states per page
│   └── …                             # one folder per feature, same layer split
├── helpers/                          # fakes, provider overrides, fixture loaders
│   ├── fake_repositories.dart
│   └── pump_app.dart                 # widget-test harness (theme + l10n + scope)
└── widget_test.dart                  # (existing) counter test — replaced in §12

integration_test/
├── app_flow_test.dart                # register → placement → HomeScreen → lesson
├── purchase_flow_test.dart           # sandbox store flow (device/emulator)
└── ads_policy_test.dart              # approved placement fills; HomeScreen never does
```

- **Unit tests** target `domain/` and `application/` (pure Dart, no
  widget pumping) and `data/` mappers against recorded API fixtures.
- **Widget tests** cover every data-driven page in loading / empty /
  success / error, with Riverpod provider overrides supplying fakes from
  `test/helpers/`. Golden tests for the design system, HomeScreen,
  lesson player, and paywall (light/dark, large text) live beside the
  feature they render.
- **Integration tests** run on emulator/device for flows that cross
  features or touch platform services (auth, billing sandbox, push tap
  routing, audio). They use the dev flavor against a dev backend or
  fakes — never production data.
- Test files are named `<source_file>_test.dart` and sit at the mirrored
  path, so "where is the test for X?" is answered by the tree, not search.
- Coverage/quality gates are defined in
  [technical_requirements.md](technical_requirements.md) §8; this document
  only fixes where tests live.

### 8.2 Generated code

| Generator | Input | Output (beside source) | Rule |
|---|---|---|---|
| Freezed | `@freezed` entity/DTO/state classes | `<name>.freezed.dart` | Never hand-edit; regenerate with `build_runner` |
| `json_serializable` | `@JsonSerializable` DTOs in `data/` | `<name>.g.dart` | DTOs only — domain entities carry no JSON |
| Drift | Table/database definitions in `core/storage/` | `<name>.g.dart` | Schema change ⇒ migration + migration test in same change |
| Riverpod generator (if adopted) | `@riverpod` providers | `<name>.g.dart` | Adopt-or-not is recorded in [architecture_decisions.md](architecture_decisions.md); manual providers are equally acceptable — do not mix styles per feature |
| `gen_l10n` | `lib/l10n/app_*.arb` | generated localizations (per `l10n.yaml`) | ARB is the source; generated Dart is not edited |

- Generated files are committed (so the repo builds without a codegen
  step and diffs show model changes) and marked generated in
  `analysis_options.yaml` excludes if lint noise requires it.
- One command regenerates everything: `dart run build_runner build
  --delete-conflicting-outputs` (documented in README when codegen is
  introduced). CI verifies generated files are up to date.
- `part` directives tie generated files to their source; a generated file
  is never imported directly by feature code.

### 8.3 `assets/` — bundled assets

```text
assets/
├── audio/                            # bundled audio ONLY if a feature requires it
│   └── ui/                           # e.g. correct/incorrect feedback sounds
├── images/
│   ├── onboarding/                   # onboarding illustrations
│   ├── empty_states/                 # empty-state artwork
│   └── badges/                       # badge artwork (or server-delivered)
└── fonts/                            # licensed font files declared in pubspec.yaml
```

- **Lesson content is not bundled.** Courses, lessons, vocabulary audio,
  and images are server content delivered via the API / object storage +
  CDN and cached in Drift/app-private storage — that is what makes the
  CMS, content versioning, and entitlements work. `assets/` holds only
  app-shell material (onboarding, empty states, UI sounds, fonts).
- **No copyrighted content** — bundled or server-side. Every asset is
  original or licensed, with the licence recorded (fonts included).
  Nothing copied from published courses, exam materials, dictionaries,
  or news (PRD risk R1).
- Assets are declared explicitly in `pubspec.yaml`; resolution variants
  (`2.0x/`, `3.0x/`) follow Flutter conventions where raster images need
  them. App size is budgeted ([technical_requirements.md](technical_requirements.md)
  §12) — large media never ships in the binary "just in case".

### 8.4 Environments, flavors, and secrets (client)

- Flavors: **`dev`**, **`staging`**, **`prod`** for Android and iOS, each
  with its own app-ID suffix (non-prod), display name, icon badge, API
  base URL, AdMob IDs (test IDs in dev/staging), and analytics keys.
  Flavor wiring lives in `android/` + `ios/` host projects and
  `lib/core/config/`; values arrive via `--dart-define` / flavor config
  files, never as literals scattered in feature code.
- **API base URLs:** dev default `http://127.0.0.1:8000` (iOS simulator
  and host tools); **Android emulator uses `http://10.0.2.2:8000`** (the
  emulator's host alias — `127.0.0.1` inside the emulator is the emulator
  itself); physical devices use the dev machine's LAN IP or a tunnel.
  Staging/prod are HTTPS production domains (TBD). These are
  configuration values read through `core/config`, so switching target
  never means editing feature code.
- Cleartext-HTTP exceptions (Android network security config / iOS ATS)
  exist **only** in the dev flavor. Staging/prod are HTTPS-only, and
  certificate validation is never disabled in any flavor.
- **Secrets:** the client holds no server secrets, ever. `.env.example`
  at the root documents the *names* of expected `--dart-define` values
  with dummy placeholders; a real `.env` (if used locally) is
  git-ignored and never committed. AdMob production IDs and analytics
  keys are configuration, injected per flavor at build time — not
  committed literals in feature code.
- The README dev-setup section documents the emulator/simulator/device
  URL cases so "cannot connect to backend" is a known configuration
  step, not a bug hunt.

## 9. Django backend — `backend/`

### 9.1 Backend tree

```text
backend/                              # (proposed) Django modular monolith
├── manage.py
├── pyproject.toml                    # dependencies + tool config (pinned, lockfile)
├── requirements/                     # OR pinned requirement files if not using pyproject
│   ├── base.txt
│   ├── dev.txt
│   └── prod.txt
├── .env.example                      # variable NAMES + dummy values only (§9.6)
├── Dockerfile                        # (proposed, not created by this doc)
├── docker-compose.yml                # (proposed) api + db + redis for local dev
├── config/                           # Django project package
│   ├── settings/
│   │   ├── base.py                   # shared settings; secrets from environment
│   │   ├── dev.py                    # DEBUG on, 127.0.0.1:8000 runserver, local DB
│   │   ├── staging.py                # (when staging exists)
│   │   └── prod.py                   # DEBUG=False enforced, HTTPS, hardened hosts
│   ├── urls.py                       # root URLconf: /api/v1/ + /admin/ + health
│   ├── wsgi.py
│   ├── asgi.py
│   └── celery.py                     # Celery app (when async jobs land, §13)
├── apps/                             # the 22 apps (§9.2)
│   ├── core/
│   ├── accounts/
│   ├── courses/
│   ├── lessons/
│   ├── exercises/
│   ├── vocabulary/
│   ├── listening/
│   ├── speaking/
│   ├── reading/
│   ├── writing/
│   ├── grammar/
│   ├── stories/
│   ├── assessments/
│   ├── progress/
│   ├── review_system/
│   ├── gamification/
│   ├── subscriptions/
│   ├── advertisements/
│   ├── notifications/
│   ├── community/
│   ├── teacher_resources/
│   └── analytics/
├── templates/                        # Django Admin overrides / email templates only
├── static/                           # admin/static assets source (collected in prod)
├── media/                            # LOCAL DEV uploads only; prod = object storage (§9.5)
└── tests/                            # cross-app / API-contract tests (per-app tests in apps)
```

- One Django project, one deployable, one PostgreSQL database: a
  **modular monolith**. Apps are modules with boundaries (§10.2), not
  services. No microservices, no per-app databases, no message-bus
  between apps (§13).
- Settings split `base` / `dev` / `staging` / `prod`; environment
  selection via `DJANGO_SETTINGS_MODULE`; secrets and hosts read from
  environment variables; `DEBUG=False` outside dev enforced by checks.
- Root URLconf mounts the learner API under **`/api/v1/`**, Django Admin
  (the CMS) under `/admin/`, and health endpoints. API versioning is by
  URL; breaking changes mean `/api/v2/` with a deprecation window
  ([technical_requirements.md](technical_requirements.md) §3.10).
- `pyproject.toml` (preferred) **or** `requirements/` — pick one when the
  backend is scaffolded and delete the other idea; do not maintain both.
  Versions are pinned with a lockfile either way.
- `Dockerfile` / `docker-compose.yml` are **proposed locations only**;
  this document does not create them. Compose (api + PostgreSQL + Redis)
  is a local-dev convenience; production hosting is TBD (PRD Q8) and the
  dev server on `127.0.0.1:8000` must never be mistaken for production.

### 9.2 The 22 Django apps — MVP subset vs later

All 22 app names are fixed now so URLs, imports, and docs stay stable as
apps are created over time. **Fixed names ≠ create all 22 on day one.**
Several start as modules inside a neighbouring app and are extracted when
they meet the criteria in §13; creating 22 empty apps up front would give
a solo developer 22 migration histories to babysit before the first
learner logs in.

| # | App | Responsibility | Starts as |
|---|---|---|---|
| 1 | `core` | Shared base models, error envelope, pagination, permissions base, health checks, common validators (§9.4) | **MVP app** |
| 2 | `accounts` | Custom user model, profile, auth (tokens/sessions), email verification, password reset, account deletion/export | **MVP app** |
| 3 | `courses` | 15 categories (seeded, stable slugs), courses, units, learning-path structure, enrolments | **MVP app** |
| 4 | `lessons` | Lessons, lesson content versions, publish lifecycle hooks | **MVP app** |
| 5 | `exercises` | Exercise definitions, question/option payloads, exercise-type schemas | **MVP app** |
| 6 | `vocabulary` | Vocabulary items, meanings/scaffolding translations, examples, audio refs | **MVP app** |
| 7 | `listening` | Listening sets, audio/transcript metadata, dictation tasks | Module in `lessons`/`exercises` → extract Phase 2 |
| 8 | `speaking` | Speaking prompts, recordings metadata, pronunciation drills | Module in `lessons`/`exercises` → extract Phase 2 |
| 9 | `reading` | Reading passages, comprehension sets | Module in `lessons`/`exercises` → extract Phase 2 |
| 10 | `writing` | Writing prompts, submissions, model answers, feedback state | Module in `lessons`/`exercises` → extract Phase 2 |
| 11 | `grammar` | Grammar topics, explanations, grammar drill sets | Module in `lessons` → extract when library grows |
| 12 | `stories` | Graded stories, chapters, story comprehension | Later app (with Flutter `stories`) |
| 13 | `assessments` | Placement test items/sessions/results, level checks, exam-format practice structure | **MVP app** (placement); exam depth Phase 2 |
| 14 | `progress` | Lesson attempts/progress, daily plan, skill/CEFR progress, bookmarks, downloads metadata | **MVP app** |
| 15 | `review_system` | SRS review items, scheduling, due queue, mistake review | **MVP app** |
| 16 | `gamification` | XP events, learner levels, streaks/freezes, badges, quests, leagues | **MVP app** (leagues Phase 2) |
| 17 | `subscriptions` | Products, subscriptions, one-time purchases, receipts, entitlements, store notifications | **MVP app** |
| 18 | `advertisements` | Placement allow-list config, eligibility policy, aggregate ad reporting. **No HomeScreen placement can exist (§6).** | **MVP app** (small, mostly config/policy) |
| 19 | `notifications` | Device tokens, preferences, push sending, in-app announcements/inbox | **MVP app** (inbox Phase 2) |
| 20 | `community` | Friends, groups, discussion, moderation | Later app (with Flutter `community`) |
| 21 | `teacher_resources` | Teacher resources, assignments, classroom progress views (CMS-side first) | Later app — Phase 2/3 |
| 22 | `analytics` | Defined product events, aggregate reporting for the Analyst role | Module in `core` (event recording) → extract when reporting grows |

Rules for the MVP/later split:

- **MVP subset (13 apps):** `core`, `accounts`, `courses`, `lessons`,
  `exercises`, `vocabulary`, `assessments`, `progress`, `review_system`,
  `gamification`, `subscriptions`, `advertisements`, `notifications`.
  Even these are created one at a time as their first model/endpoint is
  built — the list is permission, not a scaffolding order.
- Skill apps (`listening`, `speaking`, `reading`, `writing`, `grammar`)
  begin as **modules** (e.g. `apps/lessons/listening.py`,
  `apps/exercises/speaking.py`) because MVP skill practice is lessons +
  exercises with skill tagging. Extraction to a full app happens when the
  skill gains its own models, admin workflow, and API surface that no
  longer fit the host app (§13) — with a data migration plan, since
  moving models between apps is never free.
- `stories`, `community`, `teacher_resources` are **not created at all**
  until their phase is scheduled. No empty app, no placeholder models,
  no "coming soon" API.
- Content lifecycle (draft → review → published), rights/licence records,
  and CEFR tagging (A0/A1–C2 + outcome IDs) are properties of the content
  apps (`courses`/`lessons`/`exercises`/`vocabulary` and later skill
  apps), administered through Django Admin — there is no separate `cms`
  app in the 22; admin customisation lives in each app's `admin.py`
  (§9.3) with shared admin helpers in `core`.
- Cross-app access goes through **services** (writes) and **selectors**
  (reads), not random model imports (§10.2).

### 9.3 Per-app internal structure

Example — `apps/vocabulary/` (same shape for every app; small apps start
with the subset they need):

```text
apps/vocabulary/
├── __init__.py
├── apps.py                           # AppConfig (name = "apps.vocabulary")
├── models.py                         # or models/ package when it outgrows one file
├── serializers.py                    # DRF serializers (input validation, output shape)
├── views.py                          # thin viewsets/views; permission classes explicit
├── urls.py                           # this app's routes, mounted under /api/v1/
├── services.py                       # write/business logic (shared by API, admin, tasks)
├── selectors.py                      # read/query logic (ownership + entitlement filtered)
├── permissions.py                    # app-specific permission classes
├── admin.py                          # Django Admin CMS registration + workflow actions
├── tasks.py                          # Celery tasks (only when the app has async work)
├── signals.py                        # ONLY if unavoidable — see caution below
├── migrations/                       # generated; never hand-edit merged migrations
│   └── 0001_initial.py
└── tests/
    ├── test_models.py
    ├── test_services.py
    ├── test_api.py                   # endpoint + permission + entitlement tests
    └── factories.py                  # test data factories for this app
```

- **Views stay thin; serializers validate; services/selectors decide.**
  Business logic lives in service functions (writes) and selectors
  (reads) so the API, Django Admin actions, and Celery tasks share one
  implementation instead of three drifting copies.
- **Permissions are explicit on every view** (default-deny). Object-level
  ownership is enforced in selectors/querysets and tested with
  cross-account attempts. Entitlement checks gate paid content
  server-side; locked-content serializers return metadata + lock reason,
  never lesson bodies or answers.
- **`signals.py` caution:** signals hide control flow and make ordering
  and testing painful. Prefer explicit service calls. A signal is
  acceptable only for truly decoupled reactions (e.g. cache invalidation
  on publish) and must be registered in `apps.py:ready()`, idempotent,
  and covered by a test that would fail if it silently stopped firing.
  "Award XP when a lesson completes" is a service call from `progress`,
  not a signal.
- **`tasks.py`** exists only when the app has real async work (push
  sending, receipt re-verification, media processing, streak day-boundary
  jobs). Tasks are idempotent, retry with backoff, and log job IDs
  without personal data. No request/response cycle waits on them.
- **`admin.py` is the CMS.** Author/review/publish workflow, rights
  metadata, CEFR/tier tagging, and bulk actions are configured here per
  app, using shared helpers/mixins from `core`. Staff roles map to Django
  groups/permissions; learner tokens never authenticate the CMS.
- **`models.py` → `models/` package** only when one file becomes
  genuinely hard to navigate; the split is by aggregate, and imports
  stay stable via `models/__init__.py` re-exports.
- Migrations are committed with the model change that caused them.
  Seed/reference data (15 categories, badge definitions, placement
  items) ships as data migrations or version-controlled fixtures —
  identical across environments, never hand-created in prod admin.

### 9.4 `core` app contents

`core` is the backend analogue of Flutter `core/`: shared, boring,
depended on by everyone, depending on no other app.

```text
apps/core/
├── models.py                         # abstract base (UUID pk, timestamps) — no concrete domain models
├── errors.py                         # API error envelope + error-code registry
├── pagination.py                     # shared pagination classes (max page size)
├── permissions.py                    # base permission classes (learner, staff roles)
├── validators.py                     # CEFR level (a0,a1..c2), tier, slug validators
├── admin.py                          # shared admin mixins (publish workflow, audit)
├── health.py                         # liveness/readiness views
├── middleware.py                     # request-ID, structured logging context
└── tests/
```

If a "shared" helper is used by only one app, it lives in that app.
`core` must never accumulate domain logic (no XP rules, no entitlement
resolution, no SRS scheduling) — those belong to their apps, and `core`
importing them would invert the dependency direction (§10.2).

### 9.5 Templates, static, and media

- **`templates/`** — Django Admin overrides and transactional email
  templates only. There is no server-rendered learner web app in scope;
  learners use the Flutter app. Do not grow a web frontend here by
  accident.
- **`static/`** — source static assets for admin (collected to the
  static host/CDN in production via `collectstatic`). No learner media.
- **`media/`** — local-development uploads only, git-ignored. In
  staging/production, uploads (lesson audio/images, avatars, recordings)
  go to **S3-compatible object storage** behind a CDN, served via
  signed/protected URLs for entitled content. Validation (content
  sniffing, size limits, alt text / transcript / licence metadata
  required before publish) and versioned URLs follow
  [technical_requirements.md](technical_requirements.md) §3.9. Replacing
  media creates a new version; a published lesson's audio never mutates
  silently.
- Database is **PostgreSQL** in every environment that matters (dev may
  use a local Postgres via compose; SQLite is not a dev substitute if it
  would hide Postgres-specific behaviour such as JSONB/full-text search).
  Redis (cache + Celery broker) joins when caching/async work lands.

### 9.6 Backend configuration and secrets

- `.env.example` lists variable **names** with dummy values
  (`DATABASE_URL=postgres://…`, `DJANGO_SECRET_KEY=change-me`, store/AdMob
  server credentials, object-storage keys). Real `.env` files are
  git-ignored, never committed, and production secrets come from the
  host's secret store. No secret is ever copied into docs, tickets, or
  client config.
- Dev defaults: `runserver` on `127.0.0.1:8000`, `DEBUG=True` only in
  `settings/dev.py`, seed/demo data clearly fake. The Flutter dev flavor
  points here (§8.4); emulator traffic arrives via `10.0.2.2:8000` and
  `ALLOWED_HOSTS`/bind adjustments for device testing are dev-only
  settings, never copied to prod.
- Docker/compose files (§9.1) are proposed, not created by this
  document; when added, compose is for local dev parity (api + db +
  redis) and the production image runs under ASGI/WSGI behind a reverse
  proxy — never the dev server.

## 10. Dependency rules

### 10.1 Flutter

```text
app/ ──► features/* ──► core/
 │           │             ▲
 │           ▼             │
 └────► core/        (features never import each other’s internals;
                      cross-feature needs go through domain interfaces
                      or read-only providers exposed by the owning feature)
Within a feature:  presentation ──► application ──► domain ◄── data
                   (data implements domain interfaces; domain imports nothing)
```

1. **`core/` depends on nothing** in `lib/` outside itself. If `core`
   needs something from a feature, the design is wrong — invert it
   (interface in `core`, implementation in the feature, wired in `app/`).
2. **`app/` is the composition root**: it may import every feature (to
   compose routes/shell) and `core/`. Nothing imports `app/`.
3. **Feature independence:** a feature imports `core/` and its own
   layers. It does **not** import another feature's `presentation/`,
   `data/`, or providers directly. Legitimate cross-feature needs use a
   narrow, explicit surface: a domain interface or a read-only provider
   the owning feature deliberately exposes (e.g. `subscriptions`
   entitlement state, `gamification` streak summary for the HomeScreen
   header). If two features need the same widget/model, it moves to
   `core/widgets` or a shared domain type — it is not imported sideways.
4. **Layer direction inside a feature:** `presentation → application →
   domain ← data`. `domain` imports no Flutter, no Dio, no Drift, no
   other feature. `data` implements `domain` interfaces and may use
   `core/network` + `core/storage`. `presentation` never sees DTOs.
5. **No circular dependencies** at any level (feature, layer, file).
   Dart will not stop you creating import cycles; code review and the
   analyzer/import lint must. A cycle is a design smell: extract the
   shared piece downward into `core/` or the feature's `domain/`.
6. **BR-ADS-01 as a dependency rule:** `home` → `advertisements` is a
   forbidden edge, checked in CI (§6). The same applies to `auth`,
   `assessments` (placement), focus players (`lessons`, `exercises`,
   `review`, skill practice), and `subscriptions` (paywall/checkout).
7. Riverpod providers are the dependency-injection mechanism: interfaces
   are provided at the composition root / feature provider files and
   overridden with fakes in tests. No service-locator singletons, no
   global mutable feature state.

### 10.2 Django

```text
config/ ──► apps/* ──► apps/core
              │
              ├─► services/selectors of another app (explicit, reviewed)
              └─✗ another app’s models imported ad hoc in views/serializers
```

1. **`core` depends on no other app.** Every app may depend on `core`.
2. **App dependency direction follows the domain, one way:**
   content apps (`courses`, `lessons`, `exercises`, `vocabulary`, skill
   apps) do not import learner-state apps (`progress`, `review_system`,
   `gamification`); learner-state apps may read content through
   selectors. `subscriptions` (entitlements) is read by content/progress
   selectors for gating; it imports neither. `accounts` is depended on
   (user FK) by learner-state apps and depends on none of them.
   `advertisements` and `analytics` are leaves: they read configuration/
   aggregates and nothing depends on them for core flows.
3. **Cross-app access via services/selectors**, not by importing another
   app's models into views/serializers/admin at random. Foreign keys to
   another app's model are normal (that is the relational model);
   reaching into its querysets/business rules outside its
   services/selectors is not.
4. **No circular app dependencies.** If app A needs app B and B needs A,
   the shared concept is extracted (usually into the lower-level app or
   `core` if truly generic) or one direction becomes an explicit service
   call orchestrated by the caller. Django will happily create migration
   cycles; the rule exists to prevent them.
5. `config/` (settings/urls) may reference all apps; apps never import
   `config` beyond Django settings access (`django.conf.settings`).

### 10.3 Client ↔ server contract

- The only contract is **`/api/v1/` REST/JSON** (plus store/AdMob/push
  provider interfaces). Flutter DTOs mirror API serializers; neither
  side imports the other's code or shares a schema package.
- Additive API changes within `v1`; breaking changes require `/api/v2/`
  and a deprecation window. Content-schema versioning (exercise payload
  shapes) is separate: older clients skip/message unknown exercise types
  safely instead of crashing.
- Error envelope, pagination shape, and error codes are defined once
  (backend `core`, mirrored in Flutter `core/errors` +
  `core/network`) — see
  [technical_requirements.md](technical_requirements.md) §3.11.

## 11. Naming conventions

### 11.1 Dart / Flutter

| Thing | Convention | Example |
|---|---|---|
| Files & folders | `snake_case` | `word_detail_page.dart`, `teacher_resources/` |
| Classes, enums, typedefs | `UpperCamelCase` | `WordDetailPage`, `CefrLevel` |
| Variables, functions, providers | `lowerCamelCase`; providers end in `Provider` | `vocabularyListProvider` |
| Pages | `<Thing>Page` (HomeScreen keeps its canonical product name) | `CourseDetailPage`, `HomeScreen` |
| Widgets | noun phrase, no `Widget` suffix | `MasteryChip`, `DailyGoalRing` |
| Notifiers/controllers | `<Thing>Notifier` | `ReviewSessionNotifier` |
| Repositories | interface `<Thing>Repository`, impl `<Thing>RepositoryImpl` | `VocabularyRepository` |
| DTOs | `<Thing>Dto` in `data/` only | `VocabularyItemDto` |
| Route paths/names | kebab-case paths, constants in `core/routing` | `/course/:courseId`, `RouteNames.courseDetail` |
| Test files | `<source>_test.dart` at mirrored path | `mastery_policy_test.dart` |
| CEFR codes | `a0` (Pre-A1 foundation), `a1`…`c2` in code/data; "Pre-A1", "A1"…"C2" in UI copy | `CefrLevel.a0` |

### 11.2 Python / Django

| Thing | Convention | Example |
|---|---|---|
| Apps, modules, packages | `snake_case` | `review_system`, `selectors.py` |
| Classes (models, serializers, views) | `UpperCamelCase` | `VocabularyItem`, `LessonViewSet` |
| Functions, variables | `snake_case`; services are verbs | `complete_lesson()`, `due_review_items()` |
| URL names | `kebab-case` with app namespace | `vocabulary:word-detail` |
| API resources | plural kebab-case nouns under `/api/v1/` | `/api/v1/vocabulary-items/`, `/api/v1/review-items/due/` |
| Settings/env vars | `UPPER_SNAKE_CASE` | `DJANGO_SECRET_KEY`, `DATABASE_URL` |
| Celery tasks | `<app>.<verb>_<noun>` | `notifications.send_daily_reminders` |

### 11.3 API resources and database tables

- API resources are plural nouns; actions that are not CRUD are explicit
  sub-resources or verb endpoints reviewed against REST conventions
  (e.g. `POST /api/v1/lessons/{id}/complete/`), never RPC-style
  everything-endpoints. IDs in URLs are opaque (UUID or slug where the
  slug is the public identity, e.g. category slugs).
- **Database table naming is a Day 3 decision** (schema design). Until
  then: Django default table names (`<app>_<model>`) are assumed, model
  names above are provisional, and no document or code should hard-code
  table names. Day 3 will fix table/column conventions, indexes, and
  constraints; this document deliberately does not pre-empt it.
- Category slugs and CEFR codes (`a0`…`c2`) are stable identifiers across
  DB, API, and client enums. Renaming one is a migration + doc change,
  not an edit.

## 12. Migration path from the current counter demo

Nothing in this section has been done yet; it is the ordered plan for the
first implementation change(s), so the demo is dismantled deliberately
instead of accreting product code around it.

### 12.1 `lib/main.dart` and the demo test

1. Replace the counter demo: `main.dart` becomes bootstrap + `runApp`
   only (§4); `MyApp`/`MyHomePage` and the "Flutter Demo" title are
   deleted, not renamed-and-kept. The first real screen is the
   splash/auth/HomeScreen flow per
   [application_pages.md](application_pages.md) — no demo route survives
   "for reference" (Git history is the reference).
2. Replace `test/widget_test.dart` (counter smoke test) with the first
   real widget test in the same change that deletes the counter, so the
   suite is never green-by-testing-deleted-code or red-by-neglect.
3. Create `lib/app/`, `lib/core/`, and the first feature folder(s) **with
   their first real files** in that change — not as empty scaffolding in
   advance (§13).
4. Decide final app identity before any store listing: package name
   (currently `learn_english1`), Android application ID (currently
   template `com.example.learn_english1`), iOS bundle ID, display name,
   signing. Changing IDs after launch means a different app for users
   (PRD risk R7); renaming the Dart package touches every import, so it
   is done once, early, as its own change if the owner renames it.
5. Remove the unused platform folders (`linux/`, `macos/`, `web/`,
   `windows/`) as a separate reviewed change once Android+iOS-only is
   confirmed for the build pipeline, or explicitly record why one is
   kept (e.g. web for internal preview). Do not maintain them by default.

### 12.2 `pubspec.yaml` dependency audit

Current state: 13 third-party packages declared, none imported, several
unpinned. Each package is kept (pinned + justified + actually imported),
replaced, or removed — in the same change that introduces its
replacement, so the tree never carries two state-management or two
image-cache solutions "temporarily".

| Current package | Disposition |
|---|---|
| `get` (GetX) | **Remove.** Riverpod is the chosen state management/DI; GetX would be a second, competing system. |
| `provider` | **Remove.** Superseded by Riverpod (same author lineage, compile-time safety). Exactly one state-management approach (Day 1 §4.3, closed by Day 2). |
| `dio` | **Keep** (pin current supported version). The chosen HTTP client, wrapped in `core/network`. |
| `flutter_secure_storage` | **Keep** (pin; remove `any`). Token storage in `core/storage`. |
| `path_provider` | **Keep** (pin). App-private paths for Drift/downloads. |
| `audioplayers` | **Keep if** it is the adopted playback engine behind the audio interface (listening/speaking); otherwise replace deliberately. Pin either way. Recording needs its own evaluated package when speaking lands. |
| `cached_network_image` | **Keep or replace** (pin a version — currently unpinned) for server-delivered images; do not also keep `extended_image` for the same job. |
| `extended_image` | **Remove** unless a concrete feature (zoomable image exercises) justifies it over `cached_network_image`. |
| `photo_view` | **Remove** unless a concrete zoom/pan requirement appears; revisit then. |
| `animations` | **Remove** initially; Material 3 built-in motion first, add back for a named transition need. |
| `shimmer` | **Remove** initially; skeleton loading is a design-system widget in `core/widgets`. Re-add only if hand-rolled skeletons prove inadequate. |
| `workmanager` | **Remove** initially; background work is server-side (Celery) + push. Revisit only for a proven on-device background need. |
| `permission_handler` | **Keep or defer** (pin a version — currently unpinned): needed when microphone/notification permissions land; add it then if unused before. |
| `cupertino_icons` | Keep (template default, harmless) or remove if unused after Material icon audit. |

**Additions implied by the fixed decisions** (each pinned, licence-checked,
and imported by the change that adds it): `flutter_riverpod`,
`go_router`, `freezed_annotation` + `json_annotation` (runtime) with
`freezed`, `json_serializable`, `build_runner` (dev), `drift` +
`drift_dev` (dev) with its SQLite runtime dependency. AdMob, store
billing, push, analytics/crash packages are added only with their
features (`advertisements`, `subscriptions`, `notifications`), behind
the interfaces described in §5–§6 — not pre-installed "for later".

### 12.3 Backend creation order (when implementation starts)

1. Scaffold `backend/` (settings split, `core` app, health endpoint,
   `/api/v1/` mount, `.env.example`, lint/test config) — prove
   `127.0.0.1:8000` serves and the Flutter dev flavor reaches it
   (emulator via `10.0.2.2:8000`) before building features on top.
2. `accounts` + auth contract, then content apps
   (`courses`/`lessons`/`exercises`/`vocabulary`) with Admin CMS
   workflow and seeded 15 categories + A0–C2 levels.
3. Learner-state apps (`progress`, `review_system`, `gamification`,
   `assessments`), then money/ads/notifications (`subscriptions`,
   `advertisements`, `notifications`) with their policy tests (§6).
4. Skill/community/teacher/analytics extraction only per §9.2/§13.

## 13. What NOT to create yet — and creation criteria

**Do not create:**

- Empty future apps/features (`stories`, `community`,
  `teacher_resources` on either side; skill Django apps before
  extraction) or empty layer folders "for consistency". Git does not
  track empty folders; placeholder files that fake structure are worse.
- Microservices, a second backend, a GraphQL layer, or a shared
  client/server code package. The modular monolith + `/api/v1/` is the
  architecture until measured pain says otherwise.
- Premature abstractions: generic repository base classes, a home-grown
  state framework over Riverpod, an internal design-system *package*
  (widgets in `core/widgets` suffice), plugin systems for exercise types
  before the third exercise type exists.
- A custom CMS/admin frontend. Django Admin is the CMS (Day 1); extend
  it via `admin.py` and `core` mixins before considering anything else.
- Search infrastructure beyond PostgreSQL full-text/trigram, a cache
  layer beyond Redis-when-needed, or analytics pipelines beyond defined
  events + aggregates — until measurements demand them.
- Bundled lesson content, offline-first sync machinery beyond the
  specified cache/outbox, or desktop/web targets.

**Create a new feature/app/layer/abstraction when all of these hold:**

1. It has a named owner responsibility that does not fit an existing
   feature/app without distorting it (new page group, new models + admin
   workflow + API surface, or a second consumer of shared code).
2. Its first real file(s) and tests land in the same change — structure
   and substance together.
3. Its dependency edges obey §10 (including BR-ADS-01 for anything
   user-facing) and are stated in the change description.
4. For extractions (module → app, feature split): the move includes the
   data/import migration plan and is scheduled as its own change, not
   smuggled into a feature PR.

When in doubt, put the code in the nearest existing feature/app, note the
pressure, and extract on the second or third repetition — the rule of
three applies to folders as much as to functions.

## 14. Solo-developer maintainability guidance

- **One map, kept true.** This document is the map. When structure
  changes (feature extracted, app created, rule amended), update this
  file in the same change. A stale structure doc is worse than none —
  it sends future-you to folders that no longer mean what they say.
- **Small, single-purpose changes.** Structure changes (renames, moves,
  extractions, dependency swaps) are their own commits/PRs, separate
  from behaviour changes, so regressions are bisectable and reviews stay
  readable by an audience of one-plus-CI.
- **CI is the second pair of eyes:** `flutter analyze`, format check,
  unit/widget tests, the BR-ADS-01 import gate + HomeScreen test (§6),
  Django checks/tests, generated-code freshness (§8.2), and OpenAPI
  breaking-change detection. If it is not in CI, it will eventually be
  skipped at 1 a.m.
- **Pin everything, upgrade deliberately.** `pubspec.lock` committed;
  Python dependencies pinned with a lockfile; SDK/framework upgrades are
  scheduled changes with full test runs, never drive-by bumps inside a
  feature change.
- **Prefer deleting to commenting out.** Dead features, unused packages,
  and template leftovers are removed (Git remembers). Commented-out code
  and "old_" folders are where solo projects go to become archaeology.
- **Name things for the learner/domain, not the technology**
  (`review_system`, `DailyGoalRing`), except in `core/` where the
  technology is the point (`network/`, `storage/`).
- **Keep the feedback loop short:** dev backend on `127.0.0.1:8000`,
  emulator via `10.0.2.2:8000`, seed data one command away, and a README
  that gets a fresh clone running without tribal knowledge. If setup
  takes an afternoon, structure has failed its only user.
- **Resist symmetry for its own sake.** Not every feature needs
  `application/`; not every app needs `tasks.py`/`signals.py`. Uniform
  *meaning* of folders matters; uniform *presence* does not.

## 15. Open questions / TBD

- Final app name, Dart package name, application/bundle IDs, signing
  (PRD Q7) — blocks store setup, not structure.
- Production/staging hosting, domains, object-storage/CDN vendor (PRD
  Q8) — `backend/` shape above is host-agnostic.
- Auth token model details (JWT vs opaque) — ADR in
  [architecture_decisions.md](architecture_decisions.md); structure
  (`accounts` app, `auth` feature, secure storage) is unaffected.
- Riverpod code generation vs manual providers (§8.2) — pick one in the
  ADR before the second feature is built.
- Exact ad placement allow-list and caps ([monetization.md](monetization.md)
  §5) — the isolation structure (§6) holds regardless of the list.
- Database table/column conventions — Day 3 schema design (§11.3).
- Phase 1 category subset and content volume (PRD Q3) — affects content
  production, not folder structure.

## 16. Acceptance criteria for this document

- [x] Repo top-level, Flutter `lib/`, and Django `backend/` trees shown
      with annotations; proposed vs existing items distinguished.
- [x] All 24 Flutter features listed and mapped to Day 1 pages/categories;
      per-feature `presentation`/`application`/`domain`/`data` example given.
- [x] All 22 Django apps named, with MVP subset (13) vs module-first /
      later apps and extraction criteria.
- [x] BR-ADS-01 enforced structurally: `home` cannot reach
      `advertisements` code; allow-list, CI gate, and regression test specified.
- [x] Fixed decisions reflected throughout: Riverpod, GoRouter, Dio,
      Freezed + `json_serializable`, Drift, `/api/v1/`,
      `127.0.0.1:8000` / `10.0.2.2:8000`, A0 = Pre-A1 then A1–C2.
- [x] Tests mirroring `lib/`, generated-code locations, assets, and
      env/flavor/secret handling specified; `.env.example` only, no secrets.
- [x] Dependency rules both sides, naming conventions, migration path
      from the counter demo and current `pubspec.yaml`, and
      what-not-to-create-yet all covered.
- [x] Cross-linked to Day 1 docs and Day 2 companions
      ([architecture.md](architecture.md),
      [architecture_decisions.md](architecture_decisions.md),
      [technology_stack.md](technology_stack.md)).
- [x] Documentation only: no folders created, no code written, no other
      file modified.
