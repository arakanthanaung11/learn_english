# Learn English — Technology Stack

| Field | Value |
|---|---|
| Status | Day 2 — Accepted stack for owner review; implementation not yet started |
| Date | 2026-12-14 |
| Product | Learn English (working title; final store name TBD) |
| Platforms | Flutter app for Android and iOS; premium Material 3 UI |
| Backend | Django + Django REST Framework (DRF) + PostgreSQL; Django Admin as CMS |
| Development backend | `127.0.0.1:8000` (local development only); Android emulator `10.0.2.2:8000` |
| API | Versioned REST under `/api/v1/` (dev: `http://127.0.0.1:8000/api/v1/`) |
| Absolute rule | **HomeScreen NEVER displays ads** (BR-ADS-01; enforced per [architecture_decisions.md](architecture_decisions.md) ADR-018) |
| Priorities | 1) Content quality 2) Learning effectiveness 3) Retention |
| Team constraint | Solo developer + AI agent — every technology must earn its operational keep |
| Scope | Technology inventory and rationale only. This document changes no code and does not edit `pubspec.yaml`. |

> **How to read this document:** §2 is the mandated stack — every row is a
> Day 2 decision recorded in [architecture_decisions.md](architecture_decisions.md).
> §3 lists the small set of supporting technologies that are justified but
> optional/future; nothing in §3 may be added silently. §4 dispositions
> every package currently in `pubspec.yaml` (keep / remove / defer) for a
> later code task. §5 is the version policy. Exact latest versions are
> deliberately **not** stated here — they are chosen and pinned at
> implementation time (§5), never invented in documentation.

### Companion documents

| Document | Contents |
|---|---|
| [PRD.md](PRD.md) | Product requirements, phased scope, business rules (incl. BR-ADS-01), open questions |
| [product_vision.md](product_vision.md) | Vision, mission, segments, principles, differentiators |
| [SRS.md](SRS.md) | Software/functional requirements (FR/NFR/BR IDs) |
| [feature_list.md](feature_list.md) | Feature catalogue by category, level, and tier |
| [application_pages.md](application_pages.md) | Page/screen inventory, incl. HomeScreen |
| [learning_system.md](learning_system.md) | Pedagogy, placement, gamification, spaced review |
| [monetization.md](monetization.md) | Free / Premium / One-Time Purchase tiers, AdMob rules, entitlements |
| [technical_requirements.md](technical_requirements.md) | Day 1 architecture baseline and non-functional requirements |
| [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) | Pre-A1 (A0) foundation + A1–C2 outcomes |
| [architecture.md](architecture.md) | Day 2 system architecture |
| [project_structure.md](project_structure.md) | Day 2 repository/module layout |
| [architecture_decisions.md](architecture_decisions.md) | Day 2 ADRs ADR-001…ADR-020 — the decisions behind this stack |

---

## 1. Stack principles

1. **Boring and operable beats novel.** One solo developer + AI agent must
   build, deploy, debug, and upgrade everything in §2. Each technology is
   mainstream, documented, and hireable-for if the team grows.
2. **One tool per job.** Exactly one state-management solution (Riverpod),
   one HTTP client (Dio), one local database (Drift), one audio player
   (just_audio), one backend framework (Django), one primary database
   (PostgreSQL). Duplicates are removed, not accumulated (§4).
3. **Excessive packages are a liability.** Every dependency is supply-chain
   surface, upgrade work, build time, and a potential abandonment. A new
   package needs a named job, a check that the SDK/framework does not
   already do it, a license check, and a maintenance check — recorded in
   the PR that adds it. "It was already in `pubspec.yaml`" is not a
   justification; the current 13 unused dependencies are technical debt
   ([technical_requirements.md](technical_requirements.md) §1.1), and §4
   pays it down on paper before code does.
4. **Server authority, offline-capable client.** Entitlements, XP, and
   scoring truth live in Django/PostgreSQL; the client caches and queues
   (Drift outbox) so downloaded learning works offline
   ([architecture_decisions.md](architecture_decisions.md) ADR-012).
5. **Content quality > learning effectiveness > retention > revenue**
   constrains tech choices too: e.g. Django Admin workflow and media
   delivery (content quality) outrank ad SDK convenience, and the home
   feature structurally cannot import ad code (BR-ADS-01, ADR-018).
6. **Levels and content rules are data constraints, not copy.** CEFR level
   is an enum `A0` (Pre-A1 foundation), `A1`…`C2` in client and server
   models; content items carry original/licensed rights records — no
   copyrighted textbook reproduction, including any Interchange-aligned
   material (syllabus alignment only, with original or licensed content).

## 2. Mandated technology stack

`MVP/Future` key: **MVP** = required for the Phase 1/MVP build;
**MVP (shape)** = architecture adopted at MVP, provider/scale choices
finalized later; **Rejected** = explicitly not adopted.

### 2.1 Client (Flutter app)

| Technology | Purpose | Layer | Reason | MVP/Future |
|---|---|---|---|---|
| Flutter | Single Android + iOS codebase | Client platform | One codebase for both stores at premium quality; Day 1 platform decision ([PRD.md](PRD.md)); fast iteration for solo dev | MVP |
| Dart | Language for the Flutter app | Client language | Flutter's language; sound null safety and strong typing catch defects early; shared by app, tests, and codegen | MVP |
| Material 3 | Design system (components, tokens, dark mode) | Client UI | Premium, accessible, maintained UI without a second UI kit (ADR-019) | MVP |
| Riverpod | State management + dependency injection | Client application | Compile-time-safe async state, testable providers, replaces unused `get` + `provider` (ADR-002) | MVP |
| GoRouter | Declarative routing, deep links, auth redirects, tab shell | Client navigation | Auditable route graph; notification/deep-link entry shares one path; supports BR-ADS-01 proof (ADR-003, ADR-018) | MVP |
| Dio | HTTP client for `/api/v1/` (interceptors, cancellation, uploads) | Client data | Auth-refresh, idempotency-key, and error-mapping seam; already declared, retained (ADR-004) | MVP |
| Freezed | Immutable models, sealed unions, `copyWith`, equality | Client domain/data | Exhaustive loading/empty/success/error and tier states; predictable Riverpod rebuilds (ADR-005) | MVP |
| json_serializable | Generated JSON (de)serialization for DTOs | Client data | Removes hand-written parsing bugs against the `/api/v1/` contract (ADR-005) | MVP |
| Drift | Local SQLite database: cache, downloads metadata, review queue, sync outbox, bookmarks | Client data | Type-safe SQL, explicit migrations, relational model mirroring PostgreSQL, in-memory testability (ADR-006) | MVP |
| Isar | — (local NoSQL database, considered and rejected) | Client data (rejected) | Maintenance risk and NoSQL fit for relational progress/outbox data; Drift chosen instead (ADR-006). Shall not be added. | Rejected |
| flutter_secure_storage | Encrypted storage for JWT access/refresh tokens | Client security | Tokens must not live in Drift or plain preferences; platform keychain/keystore backing (ADR-007) | MVP |
| just_audio | Audio playback: listening exercises, pronunciation models, lesson audio | Client media | Mature player with background/loop/speed control needs for language audio; single-player decision supersedes `audioplayers` (§4) | MVP |
| record | Microphone recording for speaking practice | Client media | Speaking exercises need capture with permission handling and file output for upload/self-compare ([SRS.md](SRS.md) FR-029 area); feedback approach itself is still TBD | MVP (capture); scoring Future/TBD |
| google_mobile_ads | AdMob ads on allow-listed surfaces only | Client monetization | Day 1 ad network ([monetization.md](monetization.md)); structurally excluded from HomeScreen (BR-ADS-01, ADR-018); Premium = no ad requests | MVP |
| in_app_purchase | Play Billing / StoreKit subscriptions + One-Time Purchase packs | Client monetization | Store-native billing; server verifies receipts and owns entitlements (ADR-011) | MVP |
| FCM (Firebase Cloud Messaging) | Push notifications on Android + iOS (via APNs) | Client + backend notifications | One transport for both platforms; backend enforces opt-in, quiet hours, caps (ADR-010) | MVP |

### 2.2 Backend (Django service)

| Technology | Purpose | Layer | Reason | MVP/Future |
|---|---|---|---|---|
| Python | Backend language | Backend platform | Django's language; readable, testable, strong ecosystem for content/media jobs | MVP |
| Django | Web framework, ORM, migrations, auth, Admin | Backend application | Batteries-included modular monolith (ADR-001); Admin doubles as CMS (ADR-015) | MVP |
| DRF (Django REST Framework) | `/api/v1/` REST API: serializers, permissions, pagination, throttling | Backend API | Standard Django API layer; versioning and error envelope per ADR-017 | MVP |
| PostgreSQL | System-of-record database | Backend data | Transactions, constraints, JSONB; protects progress/entitlement integrity (ADR-008) | MVP |
| Redis | Cache, rate-limit store, Celery broker | Backend infrastructure | Protects PostgreSQL from catalog/home read load; one operated component for cache + broker (ADR-009) | MVP |
| Celery | Asynchronous tasks: push dispatch, store-notification processing, media jobs, cache invalidation | Backend jobs | Retries/backoff for work that must not block requests; idempotent tasks (ADR-009) | MVP |
| Celery Beat | Periodic schedules: daily plans, streak rollover, cleanup, reconciliation | Backend jobs | Schedules versioned in code instead of hand-rolled cron (ADR-009) | MVP |
| JWT | API authentication: ~15-min access + rotating ~30-day refresh with blacklist | Backend + client security | Stateless API with real revocation; tokens in flutter_secure_storage (ADR-007) | MVP |
| Django Admin | Content management: author/review/publish, roles, rights records, audit | Backend CMS | Already in stack; editorial workflow without building a custom CMS (ADR-015) | MVP |

### 2.3 Infrastructure and delivery

| Technology | Purpose | Layer | Reason | MVP/Future |
|---|---|---|---|---|
| Docker | Container images for Django/Gunicorn, Celery worker, Beat; reproducible dev/prod parity | Infrastructure | One image for the monolith (ADR-001); dev at `127.0.0.1:8000` mirrors production shape | MVP |
| Nginx | Reverse proxy, TLS termination, static/media edge rules, request limits | Infrastructure | Standard front door for Gunicorn; routing for `/api/v1/` and Admin | MVP (production); local dev may run without it |
| Gunicorn | WSGI application server for Django | Infrastructure | Mature, simple process model for a solo-operated monolith | MVP (production) |
| Cloud storage (object storage) | Lesson audio/images, offline packs; signed URLs for entitled media | Infrastructure / media | Bytes out of git and PostgreSQL; entitlement-aware delivery (ADR-016). Provider TBD with hosting ([PRD.md](PRD.md) Q8) | MVP (shape); provider TBD |
| CDN | Global cache/delivery of public media; purge on unpublish | Infrastructure / media | Low-latency audio/images for distant, low-bandwidth learners (ADR-016) | MVP (shape); provider TBD |
| CI/CD | Automated analyze/test/build/deploy for Flutter + Django; BR-ADS-01 regression gate | Delivery | Every change proves tests incl. `home_screen_never_shows_ads` (ADR-018); path-filtered monorepo pipelines (ADR-014) | MVP |
| Logging / monitoring | Structured logs, health checks, error/alert visibility for API, workers, Beat | Operations | Solo dev needs to see failures (sync, entitlements, push) before learners report them; vendor TBD ([SRS.md](SRS.md) Q-11) | MVP (structured logging + health); vendor TBD |

## 3. Supporting technologies (justified, minimal, optional/future)

Only the following supporting technologies are pre-justified. Each is
marked optional or future; adopting one still requires the §1 package
check in its PR. Anything not in §2 or §3 needs a new justification — and,
if it shapes architecture, a new ADR in
[architecture_decisions.md](architecture_decisions.md).

| Technology | Purpose | Layer | Reason / justification | MVP/Future |
|---|---|---|---|---|
| build_runner | Runs Freezed / json_serializable / Riverpod / Drift code generation | Client build tooling | Required by ADR-002/005/006 codegen; dev-dependency only, never shipped | MVP (dev only) |
| drf-spectacular (OpenAPI tooling) | Generates OpenAPI schema/docs from DRF for the `/api/v1/` contract | Backend API docs | Contract visibility for client DTOs and future contributors; generated, not hand-maintained (ADR-017) | Optional — adopt when API surface stabilizes |
| Sentry (crash/error reporting) | Client + server crash/error aggregation | Operations | Crash-free rate is a release gate ([PRD.md](PRD.md) §14); vendor/consent decision is still open ([SRS.md](SRS.md) Q-11), so this is a candidate, not a commitment | Future / TBD vendor |
| Connectivity detection (e.g. connectivity_plus) | Hint for online/offline UI state and sync triggers | Client data | Offline UX must be honest (ADR-012); detection is a hint only — real sync success/failure comes from Dio results, never from connectivity state alone | Optional — only if platform APIs prove insufficient |
| cached_network_image | Disk/memory caching of catalog/lesson images | Client media | Image-heavy catalog on slow connections; already in pubspec — see disposition in §4 (keep, pinned, if image surfaces need it) | Optional (keep candidate, §4) |

Explicitly **not** pre-approved: analytics SDKs (vendor/consent TBD),
ad mediation, entitlement vendors (e.g. RevenueCat), speech-scoring
vendors, search services, and any second state-management/HTTP/database/
audio package. Each returns through the owner-decision/ADR path.

## 4. Current `pubspec.yaml` disposition (no edits in this document)

Baseline inspected: package `learn_english1`, Dart SDK constraint
`^3.10.8`, 13 third-party dependencies plus `cupertino_icons`, all
currently unused by the demo app
([technical_requirements.md](technical_requirements.md) §1.1). Several
have no version constraint (`cached_network_image`,
`permission_handler`) or `any` (`flutter_secure_storage`) — all retained
packages must be pinned per §5 when the disposition is implemented in a
later code task. This section decides; it does not edit `pubspec.yaml`.

| Package (as declared) | Disposition | Reason |
|---|---|---|
| `get` (^4.6.5) | **Remove** | Competing state management; replaced by Riverpod (ADR-002). Its routing/DI are replaced by GoRouter/Riverpod. |
| `provider` (^6.0.5) | **Remove** | Competing state management; replaced by Riverpod (ADR-002). Keeping both invites split-brain state. |
| `audioplayers` (6.0.0) | **Remove** | Superseded by just_audio (§2.1). Exactly one audio player: just_audio, for language-audio playback control. Do not ship two players. |
| `cached_network_image` (unpinned) | **Keep (pin version)** | Justified supporting tech (§3) for image-heavy catalog/lesson surfaces on slow connections. Pin a version; wrap usage so it can be dropped if CDN + Flutter image caching prove sufficient. |
| `animations` (^2.0.7) | **Defer / remove until needed** | Material 3 motion defaults first (ADR-019). Re-add only for a named transition the framework cannot do; unused animation packages are pure upgrade cost. |
| `shimmer` (^3.0.0) | **Defer / remove until needed** | Loading states are required everywhere, but a simple shared skeleton component may suffice. Re-add pinned only if design adopts shimmer loading broadly. |
| `dio` (^5.4.0) | **Keep (pin/verify version)** | Mandated HTTP client (ADR-004), behind a project-owned API client interface. |
| `workmanager` (0.5.2) | **Defer** | Background sync is opportunistic under OS scheduling and must not be the primary sync mechanism (ADR-012: foreground + connectivity-regain triggers first). Reconsider pinned only for a measured background need (e.g. large pack downloads), with platform background-mode review. |
| `permission_handler` (unpinned) | **Keep (pin version)** | Microphone (`record`), notifications (FCM), and possibly storage/photos permissions need one consistent permission UX. Pin a version; request permissions contextually, never at first launch. |
| `path_provider` (^2.0.11) | **Keep (pin/verify version)** | Required to locate Drift database, downloaded packs, and recording files in platform directories. Small, foundational, maintained. |
| `flutter_secure_storage` (`any`) | **Keep (pin version — `any` is forbidden)** | Mandated token storage (ADR-007). The `any` constraint is a supply-chain and reproducibility hazard and must become an explicit pinned constraint. |
| `photo_view` (^0.15.0) | **Defer / remove until needed** | Zoomable image viewing is not an MVP lesson requirement. Re-add pinned only if a named surface (e.g. diagram/map reading exercises) needs pinch-zoom beyond framework gestures. |
| `extended_image` (^10.1.0) | **Remove** | Overlaps `cached_network_image` + framework image handling; one image stack only (§1 principle 2). Revisit only if it replaces, rather than supplements, the kept image package. |
| `cupertino_icons` (^1.0.8) | **Keep** | Default Flutter icon font; harmless, and iOS-style icons may be used sparingly within the Material 3 system (ADR-019). |
| `flutter_lints` (^6.0.0, dev) | **Keep** | Baseline lint set; CI analyze gate depends on it. Tighten rules in `analysis_options.yaml` as the codebase grows. |

Net effect when implemented: the client dependency list becomes the §2.1
mandated packages + kept supporting packages above, each pinned — a
smaller, single-purpose-per-job set than today's 13 unused declarations.

## 5. Version policy

- **No invented versions in documentation.** This document names
  technologies, not "latest" version numbers. Versions are chosen at
  implementation time from the package registries, checked for
  compatibility (Flutter/Dart SDK, Django/Python, each other), and pinned
  then.
- **Pinning:** `pubspec.yaml` uses explicit caret constraints with a
  committed `pubspec.lock`; `any` and missing constraints are forbidden
  (§4). Python dependencies are pinned with hashes where the tooling
  supports it, in a committed lock/requirements file under `backend/`
  (ADR-014). Docker base images are pinned by tag (digest preferred for
  production). Generated code (Freezed/json_serializable/Riverpod/Drift)
  is regenerated and committed or verified in CI — never hand-edited.
- **Lockfiles are source of truth** for reproducible builds: CI installs
  from lockfiles, and lockfile changes are reviewed like code, with the
  changelog of major upgrades read before merging.
- **Upgrade cadence:** patch/minor upgrades in a regular (e.g. monthly)
  maintenance PR with full test suite incl. BR-ADS-01 regression
  (ADR-018); major upgrades one package at a time with migration notes;
  security fixes out-of-band immediately. Flutter/Dart and Django major
  upgrades are planned tasks with device-matrix and migration testing, not
  drive-by bumps.
- **Compatibility gates:** a version is adoptable only if analyze/lints
  pass, unit/widget/integration tests pass, Android + iOS builds succeed,
  Django migrations apply cleanly, and offline-sync + entitlement scenario
  tests stay green ([technical_requirements.md](technical_requirements.md)
  §8).
- **Abandonment watch:** if a §2/§3 package stalls maintenance (the Isar
  lesson, ADR-006), raise a superseding ADR early while migration is
  cheap — do not wait for a forced, rushed replacement.

## 6. Why each major technology is needed (summary)

- **Flutter/Dart/Material 3** — one premium Android+iOS app from a solo
  developer; without it, two native codebases or a compromised UI.
- **Riverpod/GoRouter/Dio/Freezed/json_serializable/Drift** — the client
  correctness core: predictable state, auditable navigation (incl.
  BR-ADS-01), resilient networking, type-safe models, and durable offline
  storage. Removing any one reintroduces a class of bugs Day 1
  requirements explicitly forbid (silent progress loss, gated-content
  leaks, untestable state).
- **flutter_secure_storage/JWT** — account and entitlement security with
  real revocation; without it, paid access and learner data are exposed.
- **just_audio/record** — listening and speaking are core language skills,
  not extras; audio playback/capture quality directly serves learning
  effectiveness (priority 2).
- **google_mobile_ads/in_app_purchase + server verification** — revenue
  that funds content quality (priority 1) without corrupting entitlements
  or the HomeScreen trust rule.
- **FCM** — retention (priority 3) through capped, quiet-hours-respecting
  reminders that the backend controls.
- **Django/DRF/PostgreSQL/Django Admin** — API, integrity, and the
  editorial CMS in one operable monolith; content workflow is product
  infrastructure, not back-office afterthought.
- **Redis/Celery/Beat** — push, reconciliation, daily plans, and cache
  invalidation happen reliably off the request path.
- **Docker/Nginx/Gunicorn/cloud storage/CDN/CI-CD/logging-monitoring** —
  reproducible deploys, safe media delivery, and the ability for one
  person to see and fix production failures. Hosting/provider choices
  remain TBD ([PRD.md](PRD.md) Q8); the shapes are decided so that choice
  is procurement, not redesign.
