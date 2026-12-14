# Learn English — System Architecture (Day 2)

| Field | Value |
|---|---|
| Document | System architecture — design baseline for implementation |
| Product | Learn English (working title; final store name TBD) |
| Version | 0.1 — Day 2 architecture baseline |
| Status | Draft for owner review. This document is **design only**: no code, schema, or infrastructure is created by it. |
| Client | Flutter (Android + iOS), Material 3 |
| Backend | Python / Django / Django REST Framework (DRF), PostgreSQL, Redis, Celery + Beat |
| CMS | Django Admin (staff only) |
| API prefix | `/api/v1/` |
| Development backend | `127.0.0.1:8000` (see §L for per-target URLs) |
| Absolute rule | **HomeScreen NEVER displays advertisements** (BR-ADS-01) — enforced architecturally, §A.4, §C.9, §J.6 |

**Language:** "shall" = mandatory, "should" = strong recommendation (waive only
with a recorded reason), "may" = allowed option. "One-Time Purchase" is
abbreviated OTP in product documents and means a non-recurring purchase, not a
one-time password.

**Product priorities (binding on every architectural trade-off):**
1. **Content quality** — original or properly licensed, CEFR-tagged, editorially
   reviewed content; the CMS lifecycle is core infrastructure, not an add-on.
2. **Learning effectiveness** — measurable progress against CEFR outcomes,
   honest feedback, spaced repetition, and a daily learning loop.
3. **Retention** — streaks, goals, gamification, and notifications that serve
   learning rather than pressuring the learner.

Monetization funds these priorities; it never outranks them. Where a design
choice trades revenue mechanics against learning effectiveness or trust, the
learning/trust side wins (e.g., BR-ADS-01, BR-ADS-03, BR-PAY-01).

### Companion documents

Day 1 specification (governing requirements; this document must not contradict
them):

- [PRD.md](PRD.md) — product requirements, phased scope, supersession record
- [SRS.md](SRS.md) — FR-001…FR-086, NFR-001…, BR-* business rules, traceability
- [product_vision.md](product_vision.md) — vision, segments, principles
- [feature_list.md](feature_list.md) — feature catalogue, tier matrix
- [application_pages.md](application_pages.md) — the 48 pages, HomeScreen spec
- [learning_system.md](learning_system.md) — CEFR path, daily system, gamification
- [monetization.md](monetization.md) — Free / Premium / One-Time Purchase, ads
- [technical_requirements.md](technical_requirements.md) — Day 1 technical baseline
- [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) — Pre-A1…C2 outcomes

Day 2 companion documents:

- [architecture_decisions.md](architecture_decisions.md) — decision records (ADRs)
- [technology_stack.md](technology_stack.md) — chosen technologies and rationale
- [project_structure.md](project_structure.md) — repository and folder layout detail

Where this document and a Day 1 document disagree, the Day 1 requirement
governs and this document shall be corrected in the same change that notices
the disagreement (SRS NFR-029). The complete database schema / ERD is
explicitly deferred to Day 3 (§F).

### Fixed decisions used throughout

These decisions are settled for Day 2 and are applied consistently below.
Rationale and alternatives belong in
[architecture_decisions.md](architecture_decisions.md) and
[technology_stack.md](technology_stack.md); this document records their
architectural consequences.

| Area | Decision |
|---|---|
| Client | Flutter, Android + iOS, Material 3 design system |
| State management / DI | Riverpod (replaces the unused `get` + `provider` in the current `pubspec.yaml`; see migration note §C.4 — this document does not edit `pubspec.yaml`) |
| Routing | GoRouter |
| HTTP client | Dio |
| Models / serialization | Freezed + `json_serializable` |
| Local database | Drift (chosen over Isar: SQL foundation, first-class migrations, type-safe queries, testability, active maintenance) |
| Secure storage | `flutter_secure_storage` (tokens and secrets only) |
| Audio playback | `just_audio` |
| Audio recording | `record` |
| Ads | `google_mobile_ads` (AdMob), allow-listed placements only |
| Purchases | `in_app_purchase` (Google Play Billing / Apple IAP) |
| Push | Firebase Cloud Messaging (FCM; APNs via FCM on iOS) |
| Backend | Python / Django / DRF, modular monolith (no microservices) |
| Database | PostgreSQL |
| Cache / broker | Redis (cache, Celery broker, rate-limit counters) |
| Async jobs | Celery workers + Celery Beat scheduler |
| Auth | JWT access token (short-lived, ~15 minutes) + rotating refresh token (~30 days) with blacklist/revocation |
| CMS | Django Admin with role-gated content lifecycle |
| Infrastructure | Docker, Nginx, Gunicorn, cloud object storage + CDN, CI/CD, structured logging/monitoring |
| Repository | Monorepo: Flutter app at repository root (existing), Django backend in `backend/` (proposed, not yet created), `docs/` for documentation |
| API | REST/JSON under `/api/v1/` |

**Non-negotiable constraints:** no hardcoded secrets anywhere (BR-DEV-07);
no copyrighted content without a license (BR-CONTENT-01); no fake production
implementations (BR-DEV-06); HomeScreen never displays ads (BR-ADS-01).

---

## A. Architecture Overview

### A.1 System shape

Learn English is a **client–server system with a modular-monolith backend**:

- A single Flutter codebase serves Android and iOS. The app is
  **offline-capable**: downloaded entitled content, the review queue, and
  bookmarks work without connectivity, and learner actions queue for
  idempotent sync (§I). Offline is a scoped capability, not the primary
  architecture (PRD non-goal NG7): identity, entitlements, progress truth,
  and the content catalogue are server-side.
- A single Django project exposes a versioned REST API (`/api/v1/`), the
  Django Admin CMS for staff, and Celery workers for asynchronous work. The
  backend is decomposed into 22 bounded Django apps (§D) that deploy as one
  unit. **Microservices are explicitly out of scope**: the team is a solo
  developer assisted by an AI agent, and a modular monolith gives clear
  boundaries, one deployment, one database transaction boundary, and simple
  operations. App boundaries are kept clean enough that a future extraction
  (e.g., notifications or media processing) remains possible if measured
  load ever justifies it (§K).
- PostgreSQL is the system of record. Redis provides caching, the Celery
  broker, and rate-limit state. Media (audio, images) lives in cloud object
  storage served through a CDN; the API never proxies media bytes (NFR-009).
- Third parties sit behind internal interfaces: AdMob (ads), Play Billing /
  StoreKit (purchases), FCM/APNs (push). The server — never the client —
  verifies purchases and grants entitlements (FR-063, BR-MON-02).

### A.2 Architectural principles

1. **Server-authoritative state.** Identity, entitlements, XP, streaks,
   badges, progress, and review scheduling truth live in PostgreSQL. The
   client caches, queues, and renders; it never invents scores, entitlements,
   or progress (FR-046, BR-DEV-06).
2. **Content as data.** Courses, units, lessons, exercises, and vocabulary are
   versioned database content authored in the CMS and delivered via API/CDN,
   never hardcoded in the app binary (FR-024, FR-033, FR-072). Publishing
   content shall not require an app release.
3. **API-first.** Every learner capability is an API capability first; the CMS
   and any future client reuse the same domain rules and permission checks.
4. **Bounded modules, one deployable.** Client features and backend apps have
   explicit responsibilities and dependency rules (§C, §D). Cross-module
   communication goes through published interfaces (services, events), not
   by reaching into another module's internals or tables.
5. **Offline-capable, sync-safe.** Mutations that can happen offline carry
   client-generated idempotency keys and sync through an outbox with defined
   conflict rules per data type (§I).
6. **Security and privacy by design.** Least privilege, data minimization,
   server-side authorization on every operation (FR-008), audit logging for
   staff actions (FR-077), and no secrets in code, repository, or client
   binary (NFR-017, BR-DEV-07).
7. **Boring technology.** Django/DRF/PostgreSQL/Redis/Celery and Flutter with
   exactly one state-management approach. Novelty requires a recorded
   decision in [architecture_decisions.md](architecture_decisions.md).
8. **Graceful degradation.** Third-party outages (AdMob, stores, push) shall
   not stop learning: ads fail closed to empty space on permitted surfaces,
   purchases reconcile later, notifications are best-effort (NFR-013).
9. **Honest product surfaces.** No dark patterns (BR-PAY-01), no fake
   urgency in notifications (FR-058), no score guarantees (BR-CONTENT-04),
   prices always from the stores (BR-MON-03).

### A.3 Catalogue and level model (summary)

- The catalogue is structured by exactly **15 categories** (PRD §5.1;
  FR-019): Everyday Communication; Vocabulary Builder; Grammar Foundations;
  Listening Comprehension; Speaking Fluency; Pronunciation Lab; Reading
  Comprehension; Writing Workshop; Business & Professional English; Travel &
  Survival English; Academic English; IELTS Preparation; TOEFL Preparation;
  Idioms, Phrasal Verbs & Natural Expressions; Culture, News & Media English.
  Renaming, merging, or splitting a category requires a PRD change because
  content, entitlements, and analytics key off this list.
- **CEFR reconciliation (explicit):** the marketed levels are **A1, A2, B1,
  B2, C1, C2**, aligned to outcomes in
  [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md). **A0 is the internal
  label for the Pre-A1 foundation track** (alphabet, sounds, numbers,
  greetings, survival phrases, listening basics) that feeds into A1
  (FR-011). A0/Pre-A1 is one and the same track: "A0" is the compact code
  used in data models, APIs, and tags; "Pre-A1 foundation track" is the
  learner-facing name. A0 is **not** marketed as a separate CEFR level and
  is **not** a purchasable level (PRD §5.2). Wherever this document writes
  "A0–C2" it means the A0/Pre-A1 foundation track plus A1–C2.
- Every course, unit, lesson, and exercise is tagged with category, level
  (A0, A1…C2), CEFR outcome ID(s), and tier — **Free**, **Premium**, or
  **One-Time Purchase** (FR-020, FR-021) — so coverage, entitlements, and
  learning gain can be audited.
- The app presents **48 pages** as specified in
  [application_pages.md](application_pages.md); routing (§C.7) maps to that
  inventory. HomeScreen is the signed-in landing page and the centre of the
  daily loop (FR-014…FR-018).

### A.4 BR-ADS-01 as an architectural constraint

**BR-ADS-01: the HomeScreen NEVER displays advertisements** — no banner,
interstitial, rewarded, native, app-open, or house/promotional creative
presented as an ad — for any learner, tier, locale, experiment, or
environment, at any time, including first launch, return from background,
notification entry, and deep-link entry (FR-015).

This is enforced by construction, not by configuration:

- The HomeScreen feature module shall contain **no ad widget, no ad SDK call
  path, and no dependency** (direct or transitive through its own code) on
  the advertising module. There is nothing to "switch on".
- Feature flags and remote config **cannot** enable ads on HomeScreen: no
  flag key, placement ID, or server payload field exists that the HomeScreen
  would read to render an ad. The ad placement allow-list (FR-068) has no
  HomeScreen entry, and adding one is a BR-ADS-01 violation, not a config
  change.
- The HomeScreen data endpoint returns no ad payload, and the client makes
  no ad request as part of loading HomeScreen (§E, §J.6).
- A regression test named **`home_screen_never_shows_ads`** shall exist in
  the Flutter test suite and gate CI (§M): it renders HomeScreen under
  Free-tier, ads-enabled conditions and asserts no ad widget/request occurs.
- The Premium upsell card on HomeScreen ([application_pages.md](application_pages.md)
  §5.11) is a first-party promotion, **not** an advertisement; it is rendered
  by the monetization feature as native UI, loads no ad SDK creative, and is
  the only promotional surface permitted there.

### A.5 Repository shape (monorepo)

```text
learn_english/            # repository root = Flutter app (existing)
├── lib/                  # Flutter source (feature-first, §C)
├── test/                 # Flutter tests (§M)
├── android/  ios/        # platform projects
├── pubspec.yaml          # Flutter dependencies (migration note §C.4)
├── backend/              # Django project (PROPOSED — not yet created)
│   ├── config/           # settings, urls, celery, wsgi/asgi
│   └── apps/             # the 22 Django apps (§D)
└── docs/                 # Day 1 spec + Day 2 architecture documents
```

Detail lives in [project_structure.md](project_structure.md). This document
proposes `backend/`; creating it is an implementation task, not part of Day 2
documentation. The current repository baseline is the default Flutter
counter demo with unused dependencies (PRD §1.4,
[technical_requirements.md](technical_requirements.md) §1.1); nothing in this
architecture should be read as claiming implemented features (BR-DEV-06).

A separate, currently empty repository named `learn-interchange` exists. Its
purpose is **not assumed** by this architecture; §H.3 defines how
course-series content (including any future Interchange-aligned series) is
modelled inside this system regardless of that repository.

### A.6 Quality-attribute summary

| Attribute | Architectural response | Traced requirement |
|---|---|---|
| Performance | Aggregated home payload, CDN media, Redis cache, indexed hot queries, progressive HomeScreen rendering | NFR-001…NFR-006 |
| Scalability | Stateless API workers, horizontal scaling path, staged plan with load-test gates | NFR-007…NFR-009, §K |
| Availability | Health checks, rollback-capable deploys, PITR backups, graceful third-party degradation | NFR-010…NFR-013 |
| Offline | Drift local store, downloads, outbox sync, cached entitlement snapshot | NFR-014…NFR-016, §I |
| Security | JWT + rotation/blacklist, server-side authz, rate limiting, secret management | NFR-017…NFR-021, §G |
| Privacy | Data minimization, export/deletion, consent, child-safety decision gate | NFR-022…NFR-026, §G |
| Maintainability | Bounded modules, dependency rules, tests + CI gates, docs updated with behaviour | NFR-027…NFR-029, §C, §D, §M |

---

## B. High-Level Architecture Diagram

The diagram shows the Flutter app, its API layer, the DRF backend and its
major module groups (authentication, learning modules, course management,
vocabulary and SRS, listening and speaking, gamification,
subscription/monetization, notifications), PostgreSQL, Redis, Celery, cloud
storage/CDN, and the external services. Module-level detail is in §C and §D.

```mermaid
flowchart TB
    subgraph client["Flutter app - Android and iOS"]
        ui["Presentation - 48 pages, Material 3<br/>HomeScreen: no ads, BR-ADS-01"]
        appstate["Application - Riverpod providers and controllers"]
        domain["Domain - entities, use cases, policies"]
        apilayer["API layer - Dio client, interceptors, DTO mapping"]
        localdb[("Drift local database<br/>cache, downloads, outbox")]
        securestore["Secure storage<br/>tokens only"]
        ui --> appstate --> domain --> apilayer
        domain --> localdb
        apilayer --> securestore
    end

    subgraph backend["Django modular monolith - backend/"]
        drf["DRF API layer - /api/v1/<br/>authn, authz, pagination, error envelope"]
        cms["Django Admin CMS<br/>staff only, content lifecycle"]
        auth["Authentication - accounts<br/>JWT access plus rotating refresh"]
        courses["Course Management - courses, lessons, exercises"]
        learning["Learning Modules - grammar, reading, writing,<br/>stories, assessments"]
        vocab["Vocabulary and SRS - vocabulary, review_system"]
        listen["Listening and Speaking - listening, speaking"]
        progress["Progress - progress, daily plan, mistake notebook"]
        game["Gamification - XP, streaks, badges, leagues"]
        subs["Subscription and Monetization - subscriptions,<br/>advertisements policy"]
        notif["Notification System - notifications"]
        workers["Celery workers and Beat<br/>reminders, receipts, media jobs"]
        drf --> auth
        drf --> courses
        drf --> learning
        drf --> vocab
        drf --> listen
        drf --> progress
        drf --> game
        drf --> subs
        drf --> notif
        cms --> courses
        cms --> learning
        cms --> vocab
        workers --> notif
        workers --> subs
    end

    pg[("PostgreSQL<br/>system of record")]
    redis[("Redis<br/>cache, broker, rate limits")]
    storage["Cloud object storage plus CDN<br/>audio, images, downloads"]
    fcm["FCM / APNs push"]
    admob["AdMob SDK<br/>allow-listed placements only"]
    stores["Google Play Billing / Apple IAP"]

    apilayer -->|"HTTPS REST JSON"| drf
    apilayer -->|"media and downloads"| storage
    ui -->|"permitted surfaces only, never HomeScreen"| admob
    ui --> stores
    auth --> pg
    courses --> pg
    learning --> pg
    vocab --> pg
    listen --> pg
    progress --> pg
    game --> pg
    subs --> pg
    notif --> pg
    cms --> pg
    drf --> redis
    workers --> redis
    workers --> pg
    courses --> storage
    listen --> storage
    subs -->|"receipt verification, server notifications"| stores
    notif --> fcm
    fcm --> client
```

Reading notes:

- All learner traffic enters through the DRF API layer; the CMS is a separate
  staff-only surface over the same domain models and permission rules.
- Celery workers share the same codebase and database as the API; Beat
  schedules recurring work (reminders, entitlement reconciliation, cleanup).
- Media bytes flow between the client and storage/CDN directly. The API
  issues URLs and metadata only.
- The only client-side third-party SDK surfaces are ads (permitted surfaces
  only), store billing, and push registration. None of them can grant
  entitlements or alter progress; the server verifies and decides.

---

## C. Flutter Architecture

### C.1 Feature-first organization

The Flutter app is organized **feature-first**: each product capability is a
feature module that owns its screens, state, domain logic, and data access.
Shared building blocks live in `core/` (infrastructure) and `shared/`
(reusable UI/domain primitives). Features shall not import each other's
internals; cross-feature needs go through `core`/`shared` contracts or
explicitly published feature interfaces (e.g., the entitlement status
provider published by `monetization`).

Indicative feature modules (aligned to [feature_list.md](feature_list.md) and
the 48 pages in [application_pages.md](application_pages.md)):

`auth`, `onboarding`, `home`, `catalog` (categories/courses), `lesson_player`,
`vocabulary`, `review` (SRS), `listening`, `speaking`, `reading`, `writing`,
`grammar`, `stories`, `assessments` (placement/tests), `progress`,
`gamification`, `search`, `bookmarks`, `downloads`, `notifications`,
`monetization` (paywall, purchases), `advertising` (placements only),
`profile`, `settings`, `community` (later), `teacher` (later).

Note the structural consequence for BR-ADS-01: `home` does not depend on
`advertising`, and no import path from `home` reaches `google_mobile_ads`
(§A.4, §C.9).

### C.2 Layering inside a feature

Each feature follows the same four-layer structure. Dependencies point
inward/downward only: presentation → application → domain ← data.

| Layer | Responsibility | May depend on |
|---|---|---|
| **Presentation** | Widgets, pages, Material 3 components, view models for rendering; loading/empty/success/error states (BR-DEV-04) | Application, shared UI |
| **Application** | Riverpod providers/notifiers (controllers), use-case orchestration, form/state logic, navigation intents | Domain |
| **Domain** | Entities (Freezed), value objects, repository **interfaces**, policies (e.g., entitlement gating rules as pure logic), failures | Nothing feature-external except `core` primitives |
| **Data** | Repository implementations, Dio API services, DTOs (`json_serializable`) + mappers, Drift DAOs, cache/download handling | Domain interfaces, `core` networking/storage |

Rules:

- Widgets shall never call Dio, Drift, or platform SDKs directly
  (BR-DEV-05). They watch providers and dispatch intents.
- Domain code shall be pure Dart (no Flutter imports) so it is unit-testable
  without a widget tree.
- DTOs are wire shapes; domain entities are app shapes. Mapping happens in
  the data layer, so API changes do not ripple into UI code.
- Failures are typed (e.g., network, unauthorized, entitlement-required,
  validation, server, offline-queued) and mapped to user-safe messages in
  presentation. Raw exception text and server internals never reach the UI.

```mermaid
flowchart TB
    subgraph feature["One feature module"]
        pres["Presentation<br/>pages, widgets, Material 3"]
        appl["Application<br/>Riverpod notifiers, controllers"]
        dom["Domain<br/>entities, repository interfaces, policies"]
        data["Data<br/>repository impl, Dio services, Drift DAOs, DTO mappers"]
        pres --> appl --> dom
        data -->|"implements"| dom
    end
    core["core - Dio client, secure storage, Drift database,<br/>router, theme, localization, logging, connectivity"]
    shared["shared - reusable widgets, formatters, common entities"]
    pres --> shared
    appl --> core
    data --> core
    api["Backend API /api/v1/"]
    data -->|"HTTPS JSON"| api
```

### C.3 Repository pattern

- Every feature that reads or writes remote/local data defines a repository
  interface in its domain layer and one implementation in its data layer.
- Repositories own the **cache/sync policy** for their data: when to serve
  Drift cache, when to revalidate over the network, what to queue in the
  outbox when offline (§I), and how server responses merge into local state.
- Repositories return domain entities or typed failures — never DTOs, HTTP
  responses, or Drift row types.
- Read paths prefer local-first rendering where the Day 1 spec requires it
  (HomeScreen cached render, downloaded lessons, review queue: NFR-014,
  NFR-016) with background revalidation; write paths that affect
  server-authoritative state (attempts, XP inputs, purchases) always confirm
  with the server or queue explicitly as pending — the UI shall distinguish
  confirmed from pending state honestly (BR-LEARN-02).

### C.4 State management and dependency injection (Riverpod)

- **Riverpod** is the single state-management and dependency-injection
  mechanism. Providers compose the object graph: core services (Dio client,
  Drift database, secure storage, connectivity) → data sources → repositories
  → application notifiers → presentation.
- **Migration note (no `pubspec.yaml` edit in this task):** the current
  `pubspec.yaml` declares `get` and `provider`, both unused by the counter
  demo, alongside other unused packages (`audioplayers`, `animations`,
  `shimmer`, `workmanager`, `photo_view`, `extended_image`, unpinned
  `cached_network_image`/`permission_handler`, `flutter_secure_storage: any`).
  Per [technical_requirements.md](technical_requirements.md) §1.1 and
  BR-DEV-11, the implementation task that scaffolds the app shall: add
  Riverpod (with code generation if adopted), GoRouter, Freezed/
  `json_serializable`, Drift, `just_audio`, `record`, `google_mobile_ads`,
  `in_app_purchase`, and FCM packages at pinned versions; keep and pin `dio`
  and `flutter_secure_storage`; and **remove `get` and `provider`** (Riverpod
  replaces both) plus any other package that cannot be justified, pinned,
  and license-checked. Exactly one state-management approach shall remain.
- Provider scoping rules: app-scoped providers for session/entitlement/theme/
  locale; feature-scoped providers disposed with the feature where state is
  transient; `autoDispose` by default for screen state. Tests override
  providers with fakes — no service locators, no global singletons outside
  the provider graph.
- Async state uses Riverpod's async value types so loading/error/data states
  are explicit in every data-driven surface (BR-DEV-04).

### C.5 API services (Dio)

- One configured Dio instance in `core/network`, provided via Riverpod, with:
  - base URL from flavor/environment configuration (§L) — never hardcoded
    per call site;
  - an auth interceptor that attaches the access token, and on `401`
    performs a single-flight refresh-token rotation (§G.3), retries the
    original request once, and forces sign-out if refresh fails;
  - request/response logging in debug builds only, with tokens and personal
    data redacted;
  - timeouts, and mapping of the server error envelope (§E.7) to typed
    failures;
  - an idempotency-key header for queued/replayable mutations (§I.6).
- Feature API services are thin, typed wrappers per resource area
  (e.g., `CoursesApi`, `ProgressApi`) living in each feature's data layer.
  They know paths and DTOs; they contain no business rules.
- Media and downloads bypass Dio's JSON pipeline: audio streams via
  `just_audio` from CDN URLs; lesson packs download to app storage with
  progress reporting and integrity checks (§I.2).

### C.6 Error handling

- A sealed failure hierarchy in `core` (network/offline, unauthorized,
  forbidden/entitlement, not-found, validation with field errors, rate-limited,
  server, unknown) is the only error vocabulary above the data layer.
- Every page implements loading, empty, success, and error states, including
  "content unavailable", "entitlement required", and "download required"
  (FR-034). Errors offer a recovery action (retry, go offline content,
  sign in, view paywall) appropriate to the failure type.
- Crash reporting and non-fatal error reporting are wired in `core` behind an
  interface, with personal data scrubbed; SDK choice is a Day 2+ decision in
  [technology_stack.md](technology_stack.md). Analytics events follow the
  privacy rules in [learning_system.md](learning_system.md) §9.5.

### C.7 Routing (GoRouter)

- GoRouter owns the route table for the 48 pages
  ([application_pages.md](application_pages.md) §2–§3): bottom-navigation
  shell (signed-in), stacked detail routes, modal/sheet routes, and deep
  links.
- Route guards (redirects) enforce: unauthenticated → auth/onboarding flow;
  authenticated but onboarding incomplete → onboarding; entitlement-gated
  routes → paywall with return-to intent. Guards read session/entitlement
  providers; they never trust route parameters for authorization — the server
  re-checks every request (FR-008).
- Deep links (notification taps, shared course links) resolve through the
  same guards. A deep link into HomeScreen renders HomeScreen exactly as any
  other entry — with no ads (BR-ADS-01).
- Route names/paths are constants in `core/router`; features register their
  routes there or expose a route builder the core composes. No stringly-typed
  navigation scattered through widgets.

### C.8 Localization and accessibility (client structure)

- All learner-facing UI strings are externalized via Flutter ARB files
  (FR-079); hardcoded UI strings in widgets are a review defect. Dates,
  numbers, plurals, and currencies format per locale (FR-080); store prices
  come from the stores, already localized (BR-MON-03).
- Layouts shall be RTL-ready (FR-081): directional padding/alignment only,
  no hardcoded left/right assumptions.
- Content localization (vocabulary translations, explanations per native
  language) is **data**, modelled server-side and delivered with content
  (FR-082); it is not part of ARB files.
- Material 3 theme (light/dark, dynamic text scaling) lives in `core/theme`
  with design tokens; accessibility targets WCAG 2.2 AA for mobile surfaces
  (FR-083…FR-086): semantic labels, contrast, target sizes, transcripts for
  listening content.

### C.9 Advertising and billing (client structure)

- `advertising` is the only feature that imports `google_mobile_ads`. It
  exposes placement widgets keyed by placement ID (FR-068) and an
  eligibility provider (tier, consent, frequency caps). Screens on the
  allow-list embed a placement widget; every other screen has no code path
  to it. `home` shall not import `advertising` (§A.4).
- Consent (where required, e.g., EEA/UK) is collected through a certified
  consent flow before personalized ads; non-consent still allows full app
  use (FR-071).
- `monetization` owns paywall UI and the `in_app_purchase` integration: it
  fetches store products, runs the purchase flow, sends receipts to the
  server for verification, and renders entitlement state from the server
  response (§J). It never grants entitlements locally.
- The HomeScreen Premium upsell card is rendered by `home` using entitlement
  state published by `monetization`; it loads no ad creative (§A.4).

### C.10 Offline sync (client structure)

- Drift is the local store for: cached catalogue/home payloads, downloaded
  lesson packs, review queue state, bookmarks, vocabulary notebook, pending
  outbox mutations, and the cached entitlement snapshot (§I, §F.4).
- A `sync` service in `core` (used by repositories) watches connectivity,
  drains the outbox in order with backoff, pulls server changes for
  subscribed data, and surfaces sync state (synced / pending / failed) to the
  UI honestly. Detail in §I.
- Tokens live only in `flutter_secure_storage`, never in Drift or plain
  preferences (§G.7).

### C.11 Proposed folder structure (summary)

```text
lib/
├── main.dart                  # entry point, flavor bootstrap
├── app.dart                   # MaterialApp.router, theme, localization
├── core/
│   ├── network/               # Dio client, interceptors, error mapping
│   ├── storage/               # Drift database, secure storage wrapper
│   ├── router/                # GoRouter table, guards, deep links
│   ├── theme/                 # Material 3 tokens, light/dark
│   ├── localization/          # ARB files, locale providers
│   ├── sync/                  # connectivity, outbox drain, merge helpers
│   ├── errors/                # failure hierarchy
│   └── logging/               # logging, crash reporting interface
├── shared/
│   ├── widgets/               # reusable Material 3 components
│   └── utils/                 # formatters, validators
└── features/
    ├── auth/                  # presentation/ application/ domain/ data/
    ├── home/                  # HomeScreen — no advertising dependency
    ├── catalog/
    ├── lesson_player/
    ├── vocabulary/
    ├── review/
    ├── listening/  speaking/  reading/  writing/  grammar/  stories/
    ├── assessments/
    ├── progress/
    ├── gamification/
    ├── monetization/
    ├── advertising/           # only importer of google_mobile_ads
    └── ...                    # remaining features per §C.1
```

Full layout, naming, and code-generation conventions:
[project_structure.md](project_structure.md).

---

## D. Django Backend Architecture

### D.1 Modular monolith rules

The backend is one Django project (`backend/`, proposed) containing 22 apps
under `backend/apps/`. It deploys as one unit (API + CMS + Celery workers
from the same codebase/image) against one PostgreSQL database.

Dependency rules (binding):

1. **Apps depend downward only**, through the tiers in §D.3. No circular
   imports between apps; a cycle is an architecture defect to be broken by
   moving shared code to `core` or by inverting through an interface/event.
2. **Cross-app access goes through services/selectors**, not by importing
   another app's models for writes. Reading another app's models via
   documented selectors is allowed; writing another app's tables is not —
   the owning app exposes a service function (e.g.,
   `gamification.services.award_xp(...)`).
3. **Domain events** (in-process, e.g., `LessonCompleted`,
   `EntitlementGranted`) decouple reactions: `progress` emits,
   `gamification`/`review_system`/`notifications` subscribe. Events are
   dispatched after transaction commit; handlers are idempotent.
4. **`core` depends on nothing** product-specific; every app may depend on
   `core`. `core` shall not import from product apps.
5. **API layer is thin**: DRF views/serializers validate, authorize, call
   services, and shape responses. Business rules live in services/domain
   code, shared by API, CMS actions, and Celery tasks alike.
6. **Celery tasks are thin wrappers** around services, idempotent and safe to
   retry; scheduling policy lives in Beat configuration (§N).
7. For solo-developer pragmatism, some later-phase apps may **start as
   modules (packages) inside a related app** while keeping the same
   boundaries (own models or model namespace, services, selectors, tests),
   and be promoted to standalone apps when they grow. The boundary — not the
   folder — is the commitment. The table in §D.2 marks the intended starting
   form; promotion shall not change public service interfaces.

### D.2 The 22 apps

| # | App | Responsibilities | Key dependencies | Phase |
|---|---|---|---|---|
| 1 | `accounts` | Registration, login, JWT issue/rotation/blacklist, password reset, email verification, profile, roles (student/teacher/admin + staff roles), account deletion/export | `core` | MVP |
| 2 | `courses` | 15-category taxonomy, course series (incl. course-series architecture §H.3), courses, units, enrollment, catalogue queries, tier/level tagging | `core`, `accounts` (enrollment owner) | MVP |
| 3 | `lessons` | Lessons, lesson versions, lesson structure/anatomy, publish state consumption, download packs | `core`, `courses` | MVP |
| 4 | `exercises` | Exercise types (FR-026), questions/options, answer checking, explanations, attempts | `core`, `lessons` | MVP |
| 5 | `vocabulary` | Vocabulary items/sets, learner notebook, saved words, translations | `core`, `courses` (tagging) | MVP |
| 6 | `listening` | Listening content, audio assets/transcripts, comprehension sets | `core`, `lessons`, `exercises` | MVP (basic) → Phase 2 depth |
| 7 | `speaking` | Speaking/pronunciation prompts, recordings metadata, playback/self-compare, feedback state | `core`, `lessons`, `exercises` | MVP (record/playback) → Phase 2 scoring |
| 8 | `reading` | Reading passages, comprehension question sets | `core`, `lessons`, `exercises` | MVP (basic) → Phase 2 |
| 9 | `writing` | Writing prompts, submissions, model answers/rubrics, feedback state | `core`, `lessons`, `exercises` | MVP (basic) → Phase 2 |
| 10 | `grammar` | Grammar topics, explanations, targeted practice sets | `core`, `lessons`, `exercises` | MVP |
| 11 | `stories` | Graded stories/reading content, story progress | `core`, `courses`, `reading` | Phase 2 (module first) |
| 12 | `assessments` | Placement test, level tests, exam-style practice sets (IELTS/TOEFL preparation), scoring | `core`, `courses`, `exercises`, `progress` | MVP placement; Phase 2 exam depth |
| 13 | `progress` | Learner progress, lesson completion, mastery, daily plan generation, mistake notebook, study history | `core`, `accounts`, `courses`, `lessons`, `exercises` | MVP |
| 14 | `review_system` | SRS scheduling (algorithm interface §H.5), review queue, lapse handling | `core`, `accounts`, `vocabulary`, `exercises` | MVP |
| 15 | `gamification` | XP ledger, learner levels, streaks, badges, quests, leagues/leaderboards (opt-in) | `core`, `accounts`, `progress` (events) | MVP core; Phase 2–3 leagues |
| 16 | `subscriptions` | Products, receipts, entitlement grants/revocation, restore, store notifications, expiry/grace | `core`, `accounts` | MVP |
| 17 | `advertisements` | Placement allow-list/policy, eligibility, frequency-cap policy, consent state, ad config served to client | `core`, `accounts`, `subscriptions` (tier) | MVP |
| 18 | `notifications` | Preferences, quiet hours, push (FCM/APNs) dispatch, in-app announcements, device tokens | `core`, `accounts` | MVP |
| 19 | `community` | Future social surfaces (opt-in, moderated); no open UGC feed (PRD NG5) | `core`, `accounts`, `gamification` | Phase 3 (module/stub boundary only until then) |
| 20 | `teacher_resources` | Teacher assignments, class/group progress views, printable resources | `core`, `accounts`, `courses`, `progress` | Phase 2–3 (module first) |
| 21 | `analytics` | Product/learning analytics aggregation, reporting views for staff, metric definitions | `core`, read-only selectors over other apps | MVP (basic aggregates) → Phase 2 |
| 22 | `core` | Shared primitives: base models, error envelope, pagination, permissions base, idempotency, audit log, feature flags, health checks, common validators | — | MVP |

Notes:

- **Skill apps** (`listening`, `speaking`, `reading`, `writing`, `grammar`,
  `stories`) own skill-specific content types and practice logic but reuse
  `lessons`/`exercises` for sequencing and answering. They shall not fork the
  exercise engine.
- **`advertisements` is a policy app, not an ad server.** AdMob serves
  creatives; this app owns the placement allow-list, eligibility, caps, and
  consent state, and serves that policy to the client. It contains **no
  HomeScreen placement** and no mechanism to create one at runtime (§J.6).
- **`analytics` is read-only** over other apps' data (selectors/aggregates,
  later read replicas/materialized views §K). It never writes product state.
- **CMS** is not a separate app: Django Admin registrations live with each
  owning app; `core` provides the shared lifecycle/audit machinery
  (FR-072…FR-078).

### D.3 Dependency tiers

```text
Tier 0  core
Tier 1  accounts
Tier 2  courses, vocabulary, subscriptions, advertisements*, notifications
Tier 3  lessons, exercises
Tier 4  listening, speaking, reading, writing, grammar, stories
Tier 5  progress, review_system, assessments
Tier 6  gamification, teacher_resources, community
Tier 7  analytics (read-only over all tiers)
        (* advertisements reads tier from subscriptions)
```

An app may depend on its own tier or lower through services/selectors/events;
never upward. Where a lower tier needs to react to a higher-tier fact (e.g.,
`notifications` reacting to review-due), it subscribes to a domain event
rather than importing the emitter.

### D.4 Request lifecycle (backend)

Nginx → Gunicorn → Django middleware (request ID, security headers, CORS
policy for non-browser clients as applicable) → DRF authentication (JWT) →
permission checks → serializer validation → service layer (transaction) →
response envelope (§E.7). Side effects that can be deferred (push dispatch,
receipt re-verification, media processing, analytics aggregation) are
enqueued to Celery after commit. Every request is logged with a correlation
ID; personal data and tokens are never logged (§N.6).

### D.5 Content lifecycle (CMS)

Content moves draft → in review → approved → published → archived with
role-gated transitions (FR-073). Only published versions are visible to the
API; a learner mid-lesson never has questions change under them (FR-033) —
edits create a new version, and attempts reference the version taken.
Publishing invalidates catalogue/home caches (§F.5). Media assets carry
metadata including alt text, transcript, and **license/source** (FR-075);
content without a recorded original/licensed/public-domain source shall not
be publishable (BR-CONTENT-01).

---

## E. API Architecture

### E.1 Style and versioning

- REST over HTTPS, JSON bodies, under the **`/api/v1/`** prefix. Resource
  URLs are plural nouns; actions that are not CRUD are explicit sub-resource
  or verb endpoints (e.g., lesson completion) and are idempotent where
  replayable (§I.6).
- Versioning is by URL prefix. Within `v1`, changes shall be backward
  compatible: additive fields only, no renamed/removed fields, no tightened
  validation that breaks shipped clients. Breaking changes require `/api/v2/`
  with a deprecation window for `v1` long enough for store update lag.
- The client sends an app-version/platform header so the server can apply
  minimum-version policy and diagnose issues; the server may return a typed
  `upgrade_required` error for versions below a security floor.

### E.2 URL structure (illustrative)

Only illustrative endpoints are listed; the full endpoint catalogue is an
implementation deliverable generated from the OpenAPI schema (§E.9).

```text
POST   /api/v1/auth/register/
POST   /api/v1/auth/login/
POST   /api/v1/auth/refresh/            # rotating refresh (§G.3)
POST   /api/v1/auth/logout/             # blacklist refresh token
POST   /api/v1/auth/password-reset/
GET    /api/v1/me/                      # profile + entitlement summary
GET    /api/v1/home/                    # aggregated HomeScreen payload (no ad payload, ever)
GET    /api/v1/categories/              # the 15 categories
GET    /api/v1/courses/?category=&level=&tier=
GET    /api/v1/courses/{id}/
POST   /api/v1/courses/{id}/enroll/
GET    /api/v1/lessons/{id}/            # published version, entitlement-checked
POST   /api/v1/lessons/{id}/attempts/   # idempotency-key required
GET    /api/v1/review/queue/
POST   /api/v1/review/items/{id}/grade/
GET    /api/v1/progress/
GET    /api/v1/daily-plan/
GET    /api/v1/entitlements/
POST   /api/v1/purchases/verify/        # store receipt verification
POST   /api/v1/purchases/restore/
GET    /api/v1/ads/policy/              # placement allow-list + eligibility (no HomeScreen entry)
PUT    /api/v1/notifications/preferences/
POST   /api/v1/devices/                 # push token registration
DELETE /api/v1/me/                      # account deletion (FR-006)
```

### E.3 Authentication and authorization

- Authentication: `Authorization: Bearer <access JWT>` on every learner
  endpoint except the auth entry points and public catalogue reads if the
  owner approves guest preview (FR-007, decision TBD). Token lifecycle in §G.
- Authorization is enforced **server-side on every operation** (FR-008):
  object-level ownership checks (a learner can only read/write their own
  progress, recordings, purchases), role checks (student/teacher/admin and
  staff roles §G.5), and entitlement checks for Premium/OTP content. Client
  route guards are UX only.
- Entitlement-gated content returns metadata sufficient to render a lock/
  paywall (title, level, tier) without leaking the gated payload.

### E.4 Pagination

- List endpoints use cursor pagination for unbounded/growing collections
  (review queue, history, search results) and page-number pagination only
  for small bounded catalogues. Responses carry `next`/`previous` links (or
  cursors) plus `count` where cheap; clients shall not assume a total count
  on cursor endpoints.
- Default and maximum page sizes are server-capped; clients request sizes
  within the cap.

### E.5 Filtering, sorting, search

- Filtering via explicit query parameters per endpoint (category, level
  A0–C2, tier, skill), validated against allow-lists; unknown parameters are
  ignored or rejected consistently (documented per endpoint in OpenAPI).
- Sorting via an `ordering` parameter restricted to an allow-listed field
  set per endpoint, with a deterministic default order (usually curriculum
  sequence, then ID) so pagination is stable.
- Search (FR-051) is a dedicated endpoint with category/level/tier filters;
  implementation starts with PostgreSQL full-text/trigram indexes and only
  adopts a dedicated search engine if measured need appears (§K).

### E.6 Validation

- DRF serializers validate shape, types, ranges, and enum values; service
  layer validates domain rules (e.g., cannot grade a review item not due to
  this learner). Both produce field-level errors in the envelope (§E.7).
- Server validation is authoritative; client validation is UX. Content
  payloads are additionally validated at CMS publish time (CEFR tag, tier,
  license/source, answer keys) so invalid content never reaches the API.

### E.7 Error envelope

All API errors use one envelope; success responses return the resource (or
paginated list) directly.

```json
{
  "error": {
    "code": "entitlement_required",
    "message": "This lesson requires Premium.",
    "fields": { "lesson_id": ["Not included in your current plan."] },
    "request_id": "01J..."
  }
}
```

- `code` is a stable machine-readable string from a documented catalogue
  (e.g., `validation_error`, `unauthorized`, `token_expired`, `forbidden`,
  `entitlement_required`, `not_found`, `rate_limited`, `conflict`,
  `upgrade_required`, `server_error`). Clients branch on `code`, never on
  `message`.
- `message` is user-safe and localizable by the client via `code`; it never
  contains stack traces, SQL, or internal identifiers beyond the request ID.
- HTTP status codes follow REST conventions (400/401/403/404/409/422/429/5xx)
  and always accompany the envelope.

### E.8 Rate limiting and abuse controls

- Rate limits per IP and per account on auth endpoints (login, register,
  password reset, refresh), purchase verification, and write-heavy endpoints;
  generous but finite limits on reads. Counters live in Redis; responses use
  `429` with `Retry-After`.
- Gamification/progress writes are server-validated against plausible bounds
  (FR-046): replayed, out-of-order, or impossible events are rejected or
  deduplicated via idempotency keys, never double-counted.

### E.9 OpenAPI

- The API is documented with an OpenAPI schema generated from the DRF code
  (single source of truth), served to staff/developers (not public by
  default), and checked in CI so schema drift or undocumented endpoints fail
  the build. Client DTOs are written against this schema; contract tests
  (§M) pin the shapes the shipped app depends on.

---

## F. Database Architecture

> **Scope boundary:** this section defines stores, ownership, and caching
> policy. The complete ERD, table/column design, and index list are **Day 3**
> deliverables and are deliberately not specified here.

### F.1 Stores and their roles

| Store | Role | Source of truth for |
|---|---|---|
| **PostgreSQL** | Primary relational store for the modular monolith | Accounts, content catalogue + versions, progress, SRS state, gamification, entitlements, audit |
| **Redis** | Cache, Celery broker/result backend, rate-limit counters, short-lived locks | Nothing durable — every key is reconstructible or disposable |
| **Drift (SQLite on device)** | Client local store | Cached payloads, downloaded packs index, review queue copy, bookmarks copy, outbox, entitlement snapshot |
| **Cloud object storage + CDN** | Media and downloadable packs | Audio, images, lesson-pack archives (metadata in PostgreSQL) |
| **Secure storage (device)** | OS keychain/keystore via `flutter_secure_storage` | Access/refresh tokens only |

### F.2 Data ownership

- Each Django app owns its tables (§D.2). Cross-app references use foreign
  keys to the owning app's models where the relationship is structural
  (e.g., attempt → lesson version), but **writes** go through the owner's
  service (§D.1 rule 2). Reporting reads go through selectors or `analytics`.
- Learner-owned data (progress, recordings, writing, notebook) is keyed to
  the account and covered by export/deletion (FR-006, §G.8). Content data is
  staff-owned and versioned; learner records reference content versions so
  history stays valid after edits/archives (FR-033, BR-CONTENT-03).
- Entitlement truth is the server-side grant record derived from verified
  store transactions (BR-MON-02); the client snapshot is a time-bounded
  cache (NFR-015).

### F.3 PostgreSQL policy (summary)

- Migrations are the only schema-change path; they shall be backward
  compatible within a deploy (expand → migrate → contract) so rollback does
  not require data loss (NFR-011). Content migrations/seed data are separate
  from schema migrations and idempotent.
- Integrity is enforced in the database where it matters: uniqueness (e.g.,
  one entitlement grant per store transaction), check constraints (level in
  A0–C2, tier enum), and foreign keys with deliberate delete behaviour
  (account deletion cascades/anonymizes per §G.8; content archive does not
  cascade into learner history).
- Indexing targets known hot paths (catalogue by category/level/tier, review
  due queue per learner, progress lookups, entitlement checks); the concrete
  index list and query plans are Day 3 + load-test work (NFR-008, §K).
- Backups with point-in-time recovery and **tested restores** are required
  before public launch (NFR-012, §N).

### F.4 Drift local schema (summary)

Local tables mirror client needs, not server tables: cached catalogue/home
payloads with fetch timestamps; downloaded pack registry (lesson IDs,
version, size, path); review items due; bookmarks/notebook copies; outbox
mutations (type, payload, idempotency key, attempt count, state); sync
cursors; entitlement snapshot with expiry. Local schema migrations ship with
app releases and shall preserve the outbox and downloads across upgrades —
losing queued learner actions on upgrade is a release-blocking defect.
Detail is an implementation deliverable alongside Day 3 schema work.

### F.5 Caching policy

- **Server:** Redis caches published catalogue/home aggregates and ad policy
  with short TTLs plus explicit invalidation on CMS publish and entitlement
  change. Per-learner payloads are cached only where keyed by learner and
  invalidated on writes; correctness (entitlements, progress) always beats
  cache hit rate.
- **CDN:** media and packs are immutable, versioned URLs with long cache
  lifetimes; publishing new content creates new URLs rather than mutating
  cached objects (FR-024 freshness within a defined window).
- **Client:** Drift cache with stale-while-revalidate for catalogue/home;
  downloaded content is authoritative offline until a newer published version
  is fetched and the learner is not mid-lesson on the old one (FR-033).

### F.6 Redis usage rules

Redis holds no sole copy of durable state. Losing Redis shall degrade
performance (cold cache, delayed jobs re-enqueued from durable state where
required) but never lose entitlements, progress, or purchases. Celery tasks
that must not be lost (receipt reconciliation, account deletion) are driven
from PostgreSQL state by Beat sweeps, not trusted to the broker alone.

---

## G. Authentication and Security

### G.1 Registration and login

- Registration: email + password (FR-001), with email verification before
  sensitive actions (purchases, recovery changes) per owner policy (FR-004,
  TBD). Additional sign-in providers (e.g., Google/Apple) may be added
  without changing account identity rules; if social login ships, store
  policy on equivalent sign-in options applies.
- Login returns an access/refresh token pair (§G.3). Errors are generic
  ("email or password incorrect") to avoid account enumeration; auth
  endpoints are rate-limited (§E.8) with progressive delays/lockout policy.
- Guest/preview mode is a TBD owner decision (FR-007); if approved, guest
  progress merges into the account on registration and guest entitlements
  are Free-tier only.

### G.2 Password security

- Passwords are hashed with Django's configured hasher (Argon2 preferred,
  PBKDF2 fallback), never stored or logged in plaintext, and never visible
  to staff (FR-078). Minimum length/strength policy and breached-password
  screening should be adopted at implementation.
- Password reset uses a time-limited, single-use token delivered to the
  account email (FR-003); a successful reset revokes all refresh tokens.
- Staff accounts (CMS) require strong authentication with MFA for privileged
  roles (NFR-020).

### G.3 JWT access + rotating refresh

- **Access token:** JWT, short-lived (**~15 minutes**), sent as a Bearer
  token. Claims are minimal (subject, expiry, token type, session/family ID);
  no personal data, no entitlement claims — authorization reads current
  server state.
- **Refresh token:** long-lived (**~30 days**), **rotating**: each refresh
  issues a new refresh token and invalidates the presented one. Refresh
  tokens are stored server-side as hashes in a token-family record so they
  can be **blacklisted/revoked** (logout, password reset, account deletion,
  suspected theft). Reuse of an already-rotated refresh token revokes the
  whole family and forces re-login (theft detection).
- Logout blacklists the presented refresh token; "log out everywhere"
  revokes all families for the account.
- The client refreshes single-flight (§C.5): concurrent 401s share one
  refresh call; failure clears secure storage and routes to sign-in without
  losing locally queued learning actions, which sync after re-login (§I).

### G.4 API security baseline

- TLS everywhere in production (NFR-017); HSTS and secure headers at Nginx/
  Django; no cleartext traffic in release builds (dev LAN/emulator
  exceptions are debug-only, §L).
- Server-side authn/authz on every endpoint (FR-008), input validation
  (§E.6), output encoding, and OWASP-aligned controls (NFR-018). The mobile
  API does not rely on cookies, so CSRF surface is confined to the CMS,
  which uses Django's session + CSRF protection.
- Secrets (Django secret key, database/Redis credentials, store keys, FCM
  credentials, signing material) come from environment/secret stores only —
  never code, repository, or client binary (BR-DEV-07, NFR-017, §L.3).
  Client-embedded identifiers that are not secret (e.g., AdMob app ID) are
  still configuration, not literals scattered in code.
- Dependencies are kept patched; known critical vulnerabilities block
  release (NFR-021), enforced by CI scanning (§M, §N).

### G.5 Roles and RBAC

| Role | Surface | Capabilities (summary) |
|---|---|---|
| Student (learner) | App API | Own learning, progress, purchases, settings |
| Teacher | App API + limited CMS (Phase 2–3) | Assignments, class progress views for own learners (`teacher_resources`) |
| Admin (staff) | Django Admin CMS | Per staff sub-role below |
| Super Admin | CMS | Full access, role management |
| Content Editor | CMS | Create/edit draft content, media |
| Reviewer | CMS | Review/approve/reject content lifecycle transitions |
| Support | CMS | Learner support views, audited manual entitlement grants with reason |
| Analyst | CMS | Aggregate analytics only, no unnecessary personal data |

Least privilege applies throughout (FR-074, NFR-020): each role gets the
minimum permissions; entitlement grants and publishes are audit-logged with
actor, time, and change summary (FR-077). Role checks are server-side;
hiding UI is never the control.

### G.6 Secure storage and device data

- Access/refresh tokens live only in `flutter_secure_storage` (iOS Keychain /
  Android Keystore-backed). Tokens never enter Drift, preferences, logs, or
  analytics.
- Downloaded content and recordings are stored in app-private storage.
  Learner recordings and writing are private by default, encrypted in
  transit, access-controlled, and deletable (NFR-026); uploads use
  short-lived signed URLs to object storage.
- On logout, tokens are wiped; whether cached/downloaded content is wiped or
  retained per-account on shared devices is an explicit product decision to
  record before launch (default: wipe account-scoped caches, keep nothing
  attributable to the previous learner accessible).

### G.7 Privacy

- Collect the minimum personal data needed; document purpose and retention
  per category; honor access/export/deletion (NFR-022, FR-006).
- GDPR/CCPA-CPRA obligations for in-scope learners: lawful basis/consent,
  privacy notice, data-subject rights, processor agreements, and consent
  for ads/analytics where required (NFR-023, FR-071).
- Store privacy labels (App Privacy, Data Safety) shall match actual SDK/
  data behaviour and be re-checked on every SDK change (NFR-025).

### G.8 Account deletion and export

- In-app account deletion (FR-006): re-authentication, clear explanation of
  consequences (including that store subscriptions must be cancelled in the
  store), then server-side deletion/anonymization of personal data,
  revocation of all refresh tokens, and removal of device tokens. Financial/
  transaction records are retained only as law and store policy require,
  separated from the deleted identity. Deletion is driven from durable state
  so it completes even if a worker restarts (§F.6).
- Data export provides the learner's personal data (profile, progress,
  notebook, purchases) in a machine-readable form.

### G.9 Child safety

- The owner shall set the target age rating and minimum age before launch;
  **this decision is TBD and blocks launch sign-off** (NFR-024).
- If children are in scope: COPPA and equivalents apply — parental consent,
  restricted ads/data collection (including no personalized ads), and
  league/social restrictions; `community` and leaderboards stay opt-in and
  moderated, with no open UGC feed (PRD NG5).
- If children are out of scope: age screening and store declarations shall
  say so honestly, and ad category blocks/age rating are configured
  accordingly (FR-070).
- Either way: no public learner profiles by default, display name/avatar
  only in opt-in leagues (FR-045), and report/block paths precede any social
  feature release.

---

## H. Learning System Architecture

Behavioural specification: [learning_system.md](learning_system.md) and
[CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md). This section defines the
module structure and interactions that implement it.

### H.1 Levels: A0/Pre-A1 foundation, then A1–C2

- Level codes in data and APIs: `A0` (Pre-A1 foundation track), `A1`, `A2`,
  `B1`, `B2`, `C1`, `C2` (§A.3 reconciliation). Placement recommends a
  starting point across this range (FR-010); placement **advises, never
  imprisons** — learners may study above/below their recommendation within
  their entitlements (BR-LEARN-01).
- Progression is outcome-based: lessons/exercises carry CEFR outcome IDs,
  mastery thresholds gate level completion claims, and progress toward the
  next level shows what remains (FR-048,
  [learning_system.md](learning_system.md) §4). App levels are course stages
  aligned to CEFR descriptors, not certified CEFR results; no score/band
  guarantees anywhere (BR-CONTENT-04).

### H.2 Course-based structure

The catalogue hierarchy is: **category (15) → course series → course → unit →
lesson → exercise**, with vocabulary sets and skill practice attached at
course/unit level. A course declares category, level range, tier, and
outcomes; enrollment (FR-023) links learner ↔ course and drives HomeScreen
recommendations and the daily plan. Exam-preparation courses (IELTS/TOEFL,
categories 12–13) are courses like any other, with assessment-style practice
in `assessments` and original practice material labelled as such
(BR-CONTENT-01).

### H.3 Course-series architecture and Interchange integration

- A **course series** is a first-class catalogue concept: an ordered set of
  courses sharing a curriculum spine (e.g., a multi-level general-English
  series), each course mapping to a level band (A0–C2) and containing units/
  lessons in sequence. Series metadata records provenance: original,
  licensed, or public-domain source per item (FR-075).
- **Interchange integration** is modelled exactly this way: if an
  Interchange-aligned series is offered, it is a course series whose units
  follow a compatible scope-and-sequence, populated **only with original or
  properly licensed content**. Reproducing copyrighted textbook content —
  texts, dialogues, exercises, audio, images, or layout — without a license
  is **prohibited** (BR-CONTENT-01, PRD NG3). Alignment of topics/grammar
  sequence is a curriculum-design choice; copying expression is not.
- **Licensing is an open risk/question:** whether any license from the
  rights holder is sought or obtained, and what naming/trademark use (if
  any) is permitted, must be resolved and recorded before any
  Interchange-branded content is published. Until then, series naming in
  product surfaces shall not imply endorsement or official status.
- The separate empty `learn-interchange` repository's purpose is not assumed
  (§A.5); this architecture neither depends on it nor precludes a future
  decision to use it (e.g., for content authoring) via the CMS import path
  (FR-075).

### H.4 Skill modules

| Module | Architecture notes |
|---|---|
| Vocabulary | Items/sets tagged by category/level/outcome; learner notebook (FR-055) feeds SRS; translations modelled per native language (FR-082) |
| Listening | Audio assets on CDN with transcripts (FR-086); playback via `just_audio` with speed control (FR-028); comprehension via exercise engine |
| Speaking / pronunciation | Prompts + model audio; recording via `record`, playback/self-compare (FR-029); automated scoring only if validated — architecture reserves a scoring-service interface, ships without invented scores (BR-DEV-06) |
| Grammar | Topic explanations + targeted practice; weak-grammar signals feed daily plan (FR-038) |
| Reading | Passages with comprehension sets; graded stories in `stories` (Phase 2) |
| Writing | Prompts, typed submissions, word count, model answers/rubrics (FR-030); automated feedback only if validated, behind the same interface pattern as speaking |

All skill practice runs through the shared exercise engine (`exercises`):
exercise types per FR-026, immediate explanatory feedback (FR-027), attempts
recorded against content versions (FR-031, FR-033).

### H.5 Vocabulary and SRS (algorithm interface slot)

- `review_system` owns scheduling: review items (vocabulary, mistakes,
  phrases) with due times, grade history, and lapse state; the client
  downloads the due queue for offline review (FR-054).
- The scheduling algorithm sits behind an **interface slot**
  (`schedule(item_state, grade, now) -> next_state`) so the algorithm can be
  chosen or replaced without touching callers or stored history shape.
  **SM-2 vs FSRS is explicitly deferred** to a recorded decision in
  [architecture_decisions.md](architecture_decisions.md) before the review
  system is implemented; whichever is chosen, intervals, ease/grade handling,
  and lapse behaviour shall be documented and testable (FR-037). Stored item
  state shall retain raw grade history so a later algorithm migration can
  recompute schedules.
- Mistakes from lessons/assessments create or resurface review items
  (FR-032) — the mistake notebook (§H.8) and SRS are two views over the same
  underlying error record, not duplicate systems.

### H.6 Placement, daily plan, progress

- **Placement** (`assessments`): adaptive or fixed-form diagnostic across
  A0–C2 outcomes producing a recommended start and per-skill estimates;
  retakable, overridable (BR-LEARN-01). Placement results seed the daily
  plan and recommendations; they never lock content.
- **Daily plan** (`progress`): generated server-side from path, goal, level,
  due reviews, and weak skills (FR-035, FR-038); cached on device for
  offline use; regenerated on sync. Daily goal units (minutes/XP) per
  FR-012 decision.
- **Progress** (`progress`): completion, accuracy, mastery per
  outcome/category/skill (FR-047…FR-050), study history (FR-040). Progress
  writes are transactional with attempt recording; XP/streak effects are
  applied by `gamification` from committed events (§H.9) so retries cannot
  double-award (FR-046).

### H.7 Gamification (learning boundary)

XP, levels, streaks, badges, quests, and opt-in leagues (FR-041…FR-045) are
owned by `gamification` with server-authoritative state. Streak day = a
calendar day in the learner's timezone meeting the defined minimum activity
(BR-GAME-01); timezone is stored on the profile and day-boundary logic is
server-side. Ads never award XP, streak credit, badges, or progress
(BR-ADS-04). Opt-out of social/gamification surfaces is respected without
penalizing learning ([learning_system.md](learning_system.md) §8.8).

### H.8 Mistake notebook

Incorrect answers are collected with the exercise version, learner answer,
correct form, and explanation (FR-032); the notebook UI groups mistakes by
skill/category and offers targeted re-practice. Resolved mistakes (correct
in review across the defined threshold) retire from the notebook but remain
in history for analytics honesty (BR-LEARN-02).

### H.9 Module interactions and event flows

Representative flow — lesson completion (online or synced from outbox):

```mermaid
sequenceDiagram
    participant App as "Flutter app"
    participant API as "DRF API"
    participant EX as "exercises"
    participant PR as "progress"
    participant RS as "review_system"
    participant GM as "gamification"
    participant NT as "notifications"
    App->>API: "POST attempts with idempotency key"
    API->>EX: "validate answers against lesson version"
    EX->>PR: "record completion, score, mistakes (one transaction)"
    PR-->>RS: "event: mistakes recorded"
    PR-->>GM: "event: lesson completed"
    RS->>RS: "create or resurface review items"
    GM->>GM: "award XP, update streak and badges"
    API-->>App: "result, XP, next step, review due count"
    Note over NT: "Beat schedules reminders later<br/>per preferences and quiet hours"
```

Interaction rules: synchronous service calls only downward through tiers
(§D.3); reactions to facts are domain events dispatched after commit;
handlers are idempotent and order-tolerant. No module writes another
module's tables (§D.1).

---

## I. Offline-First (Offline-Capable) Architecture

The product is offline-**capable** within a server-authoritative design
(§A.1): downloaded entitled lessons, review, and bookmarks work fully
offline; the app opens and shows cached HomeScreen without connectivity
(NFR-014, NFR-016).

### I.1 Local content and downloads

- Entitled content (per tier and cached entitlement snapshot) is downloadable
  as versioned lesson packs: structured content JSON + media files, with
  size shown before download and storage management (delete, total usage)
  per FR-053.
- Packs are fetched from CDN via signed URLs, verified (checksum/size), and
  registered in Drift with content version. A newer published version
  replaces the pack only when the learner is not mid-lesson on the old
  version (FR-033).
- Free-tier downloads follow the same path; entitlement is checked at
  download time and re-checked on sync. Expiry locks new Premium access but
  never deletes progress/bookmarks/vocabulary/history (BR-MON-04); downloaded
  Premium packs follow the FR-053 expiry behaviour defined in
  [monetization.md](monetization.md).

### I.2 Offline exercises and local progress

- Downloaded lessons and the review queue run entirely against Drift:
  answer checking uses the pack's answer data, feedback/explanations are
  local, and attempts/grades are recorded locally as **pending** mutations.
- Local progress display may include pending activity, labelled honestly as
  not-yet-synced where it affects XP/streak claims (BR-LEARN-02); the server
  remains authoritative on sync (FR-046).
- Speaking recordings made offline are stored app-private and uploaded on
  sync if the exercise requires submission; otherwise they remain local
  self-compare artefacts, deletable by the learner (NFR-026).

### I.3 Sync queue (outbox)

- Every offline-capable mutation (attempt, review grade, bookmark change,
  notebook change, profile/settings change, daily-goal change) is written to
  the Drift **outbox** in the same local transaction as the local state
  change, with: client-generated UUID idempotency key, mutation type,
  payload, client timestamp, and attempt state.
- The sync service drains the outbox **in order** when connectivity returns,
  one batch/sequence per account, and marks items confirmed only on server
  acknowledgement. Pull sync then refreshes affected aggregates (progress,
  XP, streak, review queue, entitlements, daily plan).
- The outbox survives app upgrades and sign-out/sign-in of the same account
  (§F.4, §G.3); items belonging to a different account are never sent under
  another account's token.

```mermaid
sequenceDiagram
    participant UI as "Flutter UI"
    participant DB as "Drift local database"
    participant SY as "Sync service"
    participant API as "DRF API"
    UI->>DB: "complete lesson offline"
    DB->>DB: "store attempt plus outbox entry<br/>with idempotency key"
    UI-->>UI: "show result as pending sync"
    SY->>SY: "connectivity restored"
    SY->>API: "POST attempts with idempotency key"
    alt "first delivery"
        API-->>SY: "200 confirmed, XP and progress applied"
    else "retry after timeout"
        API-->>SY: "200 duplicate, original result returned"
    end
    SY->>DB: "mark outbox entry confirmed"
    SY->>API: "pull progress, review queue, entitlements"
    API-->>SY: "authoritative state"
    SY->>DB: "merge server state"
```

### I.4 Conflict resolution per data type

| Data type | Rule |
|---|---|
| Lesson attempts / review grades | Append-only events with idempotency keys; server accepts each once, orders by server receipt; no conflict possible |
| XP / streaks / badges | Server-authoritative, derived from accepted events; client pending display is replaced by server values on sync |
| Bookmarks / notebook membership | Last-writer-wins per item with client timestamp + server receipt tiebreak; deletions are tombstones until synced |
| Profile / settings / preferences | Last-writer-wins per field; server validates values |
| Daily plan | Server-generated; client copy is read-only cache |
| Entitlements | Server-only truth; client snapshot is time-bounded cache (NFR-015), refreshed on sync, never edited locally |
| Content packs | Server version wins; replacement deferred while mid-lesson (FR-033) |
| Writing submissions / recordings | Append-only artefacts; edits create new versions |

Clock skew: client timestamps are advisory (display, LWW tiebreak input);
streak/day-boundary and SRS due calculations that affect authoritative state
use server time and the learner's stored timezone on sync (BR-GAME-01).

### I.5 Retry, backoff, network detection

- Connectivity is detected via platform connectivity signals plus actual
  request outcomes (a "connected" network may still fail). Sync triggers:
  connectivity regain, app foreground, mutation enqueue while online, and
  manual retry from sync status UI.
- Failures retry with exponential backoff and jitter, capped; `429` honours
  `Retry-After`; `4xx` validation/conflict failures are not retried blindly —
  they surface as sync errors with the item retained for inspection, never
  silently dropped.
- Large downloads are resumable where the platform/CDN allows, pause on
  metered connections per learner setting, and never block lesson play of
  already-downloaded content.

### I.6 Idempotency

- Every replayable mutation carries a client-generated idempotency key; the
  server stores key + result for a defined retention window and returns the
  original result on duplicate delivery (§E.2, §I.3). This gives
  exactly-once **effect** for attempts, grades, and purchase verification
  under retries, timeouts, and app restarts (FR-046, FR-050).

---

## J. Monetization Architecture

Business rules: [monetization.md](monetization.md) (BR-ADS-01…05,
BR-ENT-01, BR-PAY-01). Prices are **TBD** and always come from the stores
(BR-MON-03); this document invents no prices.

### J.1 Tiers

| Tier | Model | Architecture consequence |
|---|---|---|
| **Free** | Genuinely useful learning (FR-060, BR-MON-01), ad-supported on permitted surfaces only | Entitlement set = Free catalogue; ad policy eligible (§J.4) |
| **Premium** | Auto-renewing subscription via Play Billing / Apple IAP (FR-061); fully ad-free (BR-ADS-02/03) | Server-verified subscription entitlement with expiry/grace handling |
| **One-Time Purchase packs** | Non-recurring packs owned permanently for the account (FR-062) | Server-verified permanent grants; owned/included labelling, no double-selling (BR-MON-05) |

Earned learning is never revoked (BR-ENT-01, BR-MON-04): lapse locks new
Premium access; progress, bookmarks, vocabulary, and history remain.

### J.2 Gating

- Every course/unit/lesson/pack declares its tier (FR-021). Gating is
  enforced **server-side** on content delivery and download (§E.3); the
  client renders locks/paywalls from tier + entitlement state but cannot
  unlock by itself.
- Paywalls are honest: no fake discounts/deadlines, no hidden renewal, no
  pre-checked add-ons, clear close affordance, never blocking HomeScreen
  access (FR-065, BR-PAY-01).

### J.3 Purchase flow and verification

1. Client fetches store products (localized prices from the store) and runs
   the platform purchase sheet via `in_app_purchase`.
2. Client sends the receipt/purchase token to
   `POST /api/v1/purchases/verify/`; **the server verifies** with the store
   (App Store / Google Play server APIs) and only then grants entitlement
   (FR-063, BR-MON-02, NFR-019). Client claims alone grant nothing.
3. Store server notifications (renewals, cancellations, refunds, grace
   period, account hold) update entitlement state asynchronously via
   `subscriptions` + Celery; a Beat reconciliation sweep re-verifies
   entitlements whose state may have drifted (§F.6).
4. Restore purchases (FR-064) re-verifies store transactions for the account
   and reports the result honestly, including "nothing to restore".
5. Manual grants (support/compensation) require an audited reason
   (BR-MON-02, FR-077) and are indistinguishable from store grants to the
   entitlement checker.

### J.4 AdMob architecture

- Formats (banner, interstitial, rewarded, native) exist only at
  **allow-listed placements** with placement IDs, per-placement frequency
  caps/cooldowns, and product approval (FR-068, FR-069). The allow-list and
  eligibility policy are served by `advertisements` (§D.2); the client
  `advertising` feature renders placements (§C.9).
- Ads never interrupt exercises, recording, purchases, sign-in, or deletion
  (BR-ADS-02/03 in SRS numbering: approved placements only, never blocking
  learning), never award XP/progress (BR-ADS-04), and are clearly
  distinguishable from learning content with age-appropriate category blocks
  (FR-070).
- Consent precedes personalized ads where required (FR-071, §G.7); ad
  failure degrades to empty space on permitted surfaces and never blocks
  learning (NFR-013).
- **Rewarded ads** are explicit-tap only, with the value exchange defined in
  [monetization.md](monetization.md) §5.4 (e.g., temporary unlocks where
  permitted); the reward grant is recorded server-side, is never XP/streak/
  progress, and rewarded entry points never appear on HomeScreen.

### J.5 Entitlement validation and expiration

- One server-side entitlement service answers "what can this learner access
  now?" from grants (subscription periods, OTP packs, rewarded unlocks,
  manual grants). API content endpoints and download issuance consult it on
  every request; results may be cached briefly with invalidation on grant
  change (§F.5).
- Subscription lifecycle states (active, grace period, account hold,
  cancelled-but-not-expired, expired, refunded) map to entitlement decisions
  per [monetization.md](monetization.md) §6.4; expiration is evaluated
  server-side against store-verified dates, not device clocks.
- Offline, the client uses the cached, time-bounded entitlement snapshot
  (NFR-015); an expired snapshot restricts new Premium downloads/access
  prompts revalidation on reconnect, and never deletes learner data.

### J.6 BR-ADS-01 enforcement (monetization view)

Restating §A.4 from the monetization side, because this is where violations
would be attempted:

- The placement allow-list has **no HomeScreen placement**; `advertisements`
  policy payloads contain no HomeScreen entry for the client to render.
- Feature flags/remote config have **no key** that enables HomeScreen ads,
  and the `home` feature has no dependency on `advertising` or
  `google_mobile_ads` — there is no call path to enable (§C.1, §C.9).
- Experiments/A/B tests inherit the same constraint; an experiment variant
  cannot introduce a HomeScreen ad surface.
- Regression test **`home_screen_never_shows_ads`** gates CI (§M), alongside
  placement-policy tests asserting the allow-list excludes HomeScreen and
  Premium eligibility is always ad-free.

---

## K. Scalability Architecture

**Honesty rule:** this section describes a staged scaling path and its
triggers. **No user-count support is claimed without load testing** against
production-like data and traffic shape. Stage numbers below are planning
bands, not capacity guarantees; each stage transition requires measured
evidence (load tests, production metrics) before marketing pushes
(NFR-008).

### K.1 Staged plan

| Stage | Shape | Likely bottlenecks | Triggers to move up |
|---|---|---|---|
| **~1k users** | Single host or small managed instances: Nginx + Gunicorn + PostgreSQL + Redis + Celery on one/two nodes; CDN for media | None expected if indexes/caching are sane; operational simplicity is the priority | Sustained CPU/memory pressure, p95 API latency breaching NFR-003 under real load |
| **~10k users** | Separate DB host (managed PostgreSQL), 2+ API workers/nodes behind load balancer, dedicated Celery workers, Redis managed/separate | Database connections, hot catalogue/home queries, push fan-out, receipt verification bursts | Connection saturation, cache-miss storms on publish, queue lag on reminders |
| **~100k users** | Horizontally scaled stateless API tier, PostgreSQL read replica(s) for catalogue/analytics reads, partitioned/queued job classes, CDN-first media, aggressive catalogue caching | Write contention on progress/review tables, leaderboard aggregation, search, analytics queries competing with OLTP | Replica lag limits, write latency, slow-query log evidence, queue backlogs |
| **1M+ users** | Multi-node API tier with autoscaling, read replicas + connection pooling, table partitioning for event/history data, dedicated search if justified, regional CDN; revisit extracting hot paths (notifications, media) from the monolith **only** on measured need | Database write throughput, hot partitions (leagues), operational toil, cost per active learner | Sustained saturation after optimization, incident patterns, unit-economics thresholds |

### K.2 Scaling levers (in order of application)

1. **Database optimization first:** indexes on hot paths, query-plan review
   from slow-query logs, `select_related`/prefetch discipline, avoiding
   N+1 in serializers, connection pooling. Most early "scaling problems" are
   query problems.
2. **Caching:** Redis for catalogue/home/ad-policy aggregates with publish
   invalidation (§F.5); CDN for all media/packs (NFR-009); client Drift
   cache reducing repeat reads.
3. **Background jobs:** anything deferrable (push, receipts, media
   processing, analytics aggregation, leaderboard computation) runs in
   Celery with separate queues/priorities so bulk work cannot starve
   user-facing tasks.
4. **API performance:** aggregated payloads for hot screens (home), cursor
   pagination, payload size budgets, compression at Nginx, p95 targets per
   NFR-003 monitored in production.
5. **Horizontal scaling:** stateless API workers behind a load balancer
   (NFR-007) — no learner state in process memory; sessions are JWTs, files
   are in object storage, so any node serves any request.
6. **Read scaling, then write scaling:** read replicas for catalogue/
   analytics; partitioning/archival for append-only history (attempts,
   events) before considering sharding, which is out of scope for the
   foreseeable roadmap.

### K.3 What does not scale by design (accepted limits)

- The modular monolith shares one database transaction boundary; write
  scaling beyond a well-tuned PostgreSQL primary requires the stage-4
  measures above, not a rewrite by default.
- Leaderboards/leagues are computed asynchronously and are eventually
  consistent; real-time global ranking is not a requirement.
- Speaking/writing automated scoring, if adopted, is an external/queued
  service concern with its own cost/latency budget, never synchronous in the
  lesson path.

---

## L. Development Environment

### L.1 Backend URLs by target

The Django dev server binds `127.0.0.1:8000` by default. The base URL the
app uses depends on where the app runs; it is supplied by flavor/environment
configuration (§L.2), never hardcoded in feature code.

| Target | API base URL | Notes |
|---|---|---|
| Host / desktop / tests | `http://127.0.0.1:8000` | Dev backend default |
| Android emulator | `http://10.0.2.2:8000` | Emulator alias for host loopback |
| iOS simulator | `http://127.0.0.1:8000` | Simulator shares host network |
| Physical device | `http://<dev-machine-LAN-IP>:8000` | Same LAN; Django must bind `0.0.0.0:8000` and `ALLOWED_HOSTS` must include the LAN IP — **development only** |

Cleartext HTTP is permitted only in debug/dev configurations for these
targets; staging/production are HTTPS-only with no cleartext exceptions
(§G.4). Production and staging domains are TBD (owner decision).

### L.2 Environments and configuration

| Environment | Purpose | Data |
|---|---|---|
| dev | Local development (Docker Compose or local services) | Seed/demo data only, clearly fake (BR-DEV-06) |
| staging | Pre-release verification, store sandbox testing | Production-like shape, no real learner PII |
| production | Public learners | Real data; backups, monitoring, audit |

- Django settings are split (base/dev/staging/prod) and read all
  environment-specific values from environment variables; Flutter flavors
  (dev/staging/prod) select API base URL, app ID suffix, and SDK keys via
  `--dart-define`/flavor config.
- A committed `.env.example` documents every variable name with placeholder
  values; real `.env` files are git-ignored and never committed.

### L.3 Secrets in development

- No hardcoded secrets in code or repository (BR-DEV-07): Django secret key,
  database/Redis credentials, store/FCM credentials, and signing keys come
  from environment variables or secret stores in every environment,
  including dev (dev values are throwaway and still not committed).
- Store sandbox credentials, AdMob test ad units, and FCM dev project are
  used outside production; production keys never appear on dev machines
  beyond what the secret store grants for a task.

### L.4 Local services

Docker Compose (proposed with `backend/`) provides PostgreSQL, Redis, and
optionally the Django/Celery processes so a fresh checkout runs the full
stack with one command; the Flutter app runs on emulator/simulator/device
against §L.1 URLs. Seed content for dev is original placeholder curriculum
data, clearly marked, never copied textbook content (BR-CONTENT-01).

---

## M. Testing Architecture

Testing follows BR-DEV-09: auth, entitlements, ads placement (BR-ADS-01),
progress/XP/streak, sync, and purchases require automated tests. Strategy
detail: [technical_requirements.md](technical_requirements.md) §8.

### M.1 Flutter tests

| Level | Covers | Notes |
|---|---|---|
| Unit | Domain policies, repositories (fake data sources), SRS client logic, failure mapping, formatters | Pure Dart, fast, no widget tree |
| Widget | Pages/components incl. loading/empty/error states, paywall honesty, lock states, HomeScreen composition | Provider overrides with fakes; golden tests for key Material 3 surfaces where stable |
| Integration | Critical journeys: register → placement → first lesson; offline lesson → sync; purchase (sandbox) → entitlement; restore | Emulator/simulator in CI or pre-release; store/AdMob via test modes |
| Regression (mandatory) | **`home_screen_never_shows_ads`** — HomeScreen renders with Free tier + ads enabled and asserts no ad widget, no ad request, no reserved ad space; also after background/foreground and deep-link entry | Gates CI; failure blocks merge/release (BR-ADS-01) |

### M.2 Django tests

| Level | Covers |
|---|---|
| Unit | Services/domain rules: XP/streak day-boundary, SRS scheduling interface, entitlement resolution/expiry, placement scoring, daily-plan generation |
| API | Endpoint contract + authorization matrix (owner/other/teacher/admin/anonymous), error envelope shapes, pagination/filtering, rate-limit behaviour, idempotency replay |
| Database | Migration safety (forward/backward where applicable), constraint enforcement, query-count regression on hot endpoints |
| CMS | Lifecycle transitions and role gating, publish cache invalidation, audit log entries |
| Jobs | Celery tasks idempotent under retry; Beat schedules; receipt reconciliation; reminder preference/quiet-hour checks |

### M.3 Security and performance testing

- Security: authn/authz negative tests per endpoint, token rotation/reuse
  revocation, password-reset single-use, rate-limit lockout, dependency
  vulnerability scanning in CI (NFR-021), secret-scanning on commits.
- Performance: load tests on hot paths (home, catalogue, lesson completion,
  review queue) before marketing pushes and stage transitions (§K);
  client performance budgets (cold start, frame rate) checked on the device
  matrix per NFR-001…NFR-006. Load-test results — not estimates — are the
  only basis for capacity claims.

### M.4 CI gates and coverage philosophy

- CI gates (all must pass to merge): formatting/lint, static analysis
  (Dart analyzer, Python lint/type checks as adopted), unit + widget + API
  tests, OpenAPI schema check (§E.9), secret/dependency scans, and debug
  builds for Android + iOS. Release pipelines add integration tests and
  store-build signing (§N).
- **Coverage philosophy:** coverage percentage is a signal, not a target to
  game. Critical logic (auth, entitlements, ads policy, XP/streak, SRS,
  sync/idempotency, purchase verification) aims for thorough branch coverage
  including failure paths; UI glue and generated code are excluded from
  chasing numbers. A change that fixes a bug adds the regression test that
  would have caught it. The project is runnable after every task
  (BR-DEV-08).

---

## N. Deployment Architecture

Design only — hosting provider and domains are TBD owner decisions; nothing
in this section provisions infrastructure.

### N.1 Runtime topology

```mermaid
flowchart TB
    users["Learners - Android and iOS apps"]
    cdn["CDN"]
    storage["Cloud object storage<br/>media and lesson packs"]
    lb["Load balancer / Nginx<br/>TLS termination, compression, rate limits"]
    subgraph apptier["Application tier - Docker"]
        g1["Gunicorn + Django API/CMS<br/>node 1"]
        g2["Gunicorn + Django API/CMS<br/>node 2 - added when stage requires"]
        worker["Celery workers<br/>queues: default, notifications, billing, media"]
        beat["Celery Beat<br/>single scheduler instance"]
    end
    pg[("PostgreSQL<br/>primary, PITR backups")]
    replica[("Read replica<br/>later stages, section K")]
    redis[("Redis<br/>cache, broker, rate limits")]
    fcm["FCM / APNs"]
    stores["Play Billing / App Store<br/>verification and notifications"]
    obs["Logging, metrics, alerting<br/>error tracking, uptime checks"]

    users -->|"HTTPS /api/v1/"| lb
    users -->|"media and downloads"| cdn --> storage
    lb --> g1
    lb --> g2
    g1 --> pg
    g2 --> pg
    g1 --> redis
    worker --> pg
    worker --> redis
    beat --> redis
    pg -.->|"replication, later"| replica
    worker --> fcm
    g1 --> stores
    worker --> stores
    g1 --> obs
    worker --> obs
    lb --> obs
```

- **Docker** images: one backend image (Django + Celery entrypoints) built
  once per release and promoted across environments; Flutter release builds
  are produced by CI for store submission.
- **Nginx** terminates TLS, serves no learner media (CDN does), applies
  request size/time limits and coarse rate limits, and proxies to Gunicorn.
- **Gunicorn** runs the Django WSGI app with worker count sized per node;
  the API tier is stateless and horizontally scalable (§K).
- **PostgreSQL** is managed or self-hosted with automated backups + PITR
  and tested restores (NFR-012); **Redis** is separate from the database
  host beyond the first stage; **Celery workers** scale by queue; **Beat**
  runs as exactly one instance to avoid duplicate scheduling.
- **Cloud storage + CDN** serve audio/images/packs via versioned URLs;
  uploads (recordings, CMS media) use signed URLs (§G.6).
- **HTTPS everywhere** in staging/production with automated certificate
  renewal; HTTP redirects to HTTPS; HSTS enabled (§G.4).

### N.2 CI/CD stages

1. **CI (every push/PR):** lint/analysis, tests (§M.4 gates), OpenAPI check,
   secret/dependency scans, backend image build, Flutter debug builds.
2. **Staging deploy (merge to main or release branch):** build/promote
   image, run migrations (expand-first, §F.3), deploy API + workers,
   smoke tests (health, auth, catalogue, purchase sandbox), notify.
3. **Production deploy (tagged release, manual approval):** same image as
   staging, migrations, rolling deploy behind the load balancer, smoke
   tests, error/latency watch window.
4. **Store release:** signed Android/iOS builds from CI, staged rollout,
   store listing/privacy-label check (NFR-025), minimum-version policy
   updated only when a security/compatibility floor requires it (§E.1).

### N.3 Environments, rollback, migrations

- dev/staging/production are isolated (separate databases, Redis, storage
  buckets, FCM projects, store sandboxes) with configuration from
  environment/secret stores (§L).
- **Rollback:** application rollback = redeploy previous image (kept
  available); database changes are backward compatible within a release
  (expand → migrate → contract) so the previous image runs against the new
  schema; contract steps ship in a later release after the rollback window.
  Content rollback = unpublish/archive via CMS lifecycle (BR-CONTENT-03).
- Deploys shall not require app updates (NFR-011); API compatibility rules
  (§E.1) protect shipped clients.

### N.4 Monitoring, logging, alerting

- Structured application logs with request/correlation IDs; tokens and
  personal data redacted (§D.4). Centralized log aggregation with retention
  policy.
- Metrics: API latency/error rate per endpoint, DB connections/slow queries,
  Redis memory/hit rate, Celery queue depth/lag, push/purchase verification
  outcomes, entitlement grant failures.
- Health endpoints (liveness/readiness) for load balancer and uptime checks;
  alerting on error-rate, latency, queue-lag, backup failure, and
  certificate expiry. Availability target 99.5% monthly at launch, reviewed
  upward (NFR-010).
- Incident response: runbook basics (rollback, scale workers, disable ads
  policy serving, pause Beat) recorded before public launch; third-party
  outages degrade per NFR-013.

---

## Traceability summary

Mapping of architecture sections to Day 1 requirement IDs
([SRS.md](SRS.md) FR/NFR/BR; ranges are inclusive).

| Section | Day 1 requirements addressed |
|---|---|
| A. Overview | FR-014…FR-021, FR-060…FR-062; NFR-007, NFR-027; BR-ADS-01, BR-CONTENT-01, BR-DEV-05…BR-DEV-07, BR-DEV-11 |
| B. High-level diagram | FR-002, FR-008, FR-057, FR-063, FR-067…FR-071, FR-072; NFR-007, NFR-009 |
| C. Flutter architecture | FR-014…FR-018, FR-025…FR-034, FR-053, FR-054, FR-079…FR-086; NFR-001…NFR-006, NFR-014…NFR-016, NFR-027; BR-ADS-01, BR-DEV-04, BR-DEV-05 |
| D. Django backend | FR-019…FR-024, FR-035…FR-046, FR-060…FR-078; NFR-027; BR-DEV-11, BR-CONTENT-02 |
| E. API architecture | FR-008, FR-024, FR-046, FR-051, FR-063; NFR-003, NFR-018 |
| F. Database architecture | FR-033, FR-050, FR-053; NFR-008, NFR-012, NFR-014, NFR-015; BR-CONTENT-03 |
| G. Auth and security | FR-001…FR-008, FR-063, FR-071, FR-074, FR-077, FR-078; NFR-017…NFR-026; BR-DEV-07, BR-DEV-10, BR-MON-02 |
| H. Learning system | FR-009…FR-013, FR-019…FR-049, FR-055; BR-LEARN-01, BR-LEARN-02, BR-GAME-01, BR-ADS-04, BR-CONTENT-01, BR-CONTENT-04 |
| I. Offline-first | FR-050, FR-052…FR-055; NFR-013…NFR-016; BR-MON-04 |
| J. Monetization | FR-021, FR-060…FR-071; NFR-013, NFR-015, NFR-019; BR-ADS-01…BR-ADS-04, BR-MON-01…BR-MON-05, BR-ENT-01, BR-PAY-01 |
| K. Scalability | NFR-003, NFR-007…NFR-013 |
| L. Development environment | NFR-017; BR-DEV-07 (dev backend `127.0.0.1:8000` per PRD §5.3) |
| M. Testing | NFR-021, NFR-028; BR-DEV-08, BR-DEV-09, BR-ADS-01 (regression test) |
| N. Deployment | FR-057, FR-063; NFR-009…NFR-013, NFR-025, NFR-029 |

## Open questions carried forward

These remain owner decisions; the architecture accommodates either answer
unless noted:

1. Guest/preview mode (FR-007) and email-verification strictness (FR-004).
2. SRS algorithm: SM-2 vs FSRS (§H.5) — decide before `review_system`
   implementation; interface slot is fixed either way.
3. Interchange licensing/naming (§H.3) — blocks any Interchange-branded
   publishing; original-content series work is unblocked.
4. Age rating / child-safety scope (NFR-024) — blocks launch sign-off.
5. Hosting provider, staging/production domains, store product IDs and
   prices (TBD in [monetization.md](monetization.md)) — blocks deployment
   implementation, not design.
6. Social sign-in providers, analytics/crash SDK choices, speaking/writing
   automated-scoring validation (§C.6, §H.4).
7. Logout cache-retention policy on shared devices (§G.6).

## Document control

- Day 2 deliverable; design only. No code, schema, `pubspec.yaml`, or
  infrastructure changes are made by this document.
- Next steps it enables: Day 3 database design/ERD (§F scope boundary),
  backend scaffold in `backend/`, Flutter layered shell with the §C.4
  dependency migration, and CI gates (§M.4).
- Changes to fixed decisions (§"Fixed decisions") require an updated record
  in [architecture_decisions.md](architecture_decisions.md) and a same-change
  update here (NFR-029).
