# Learn English — Architecture Decision Records (ADRs)

| Field | Value |
|---|---|
| Status | Day 2 — Accepted decisions for owner review; implementation not yet started |
| Date | 2026-12-14 |
| Product | Learn English (working title; final store name TBD) |
| Platforms | Flutter app for Android and iOS; premium Material 3 UI |
| Backend | Django + Django REST Framework (DRF) + PostgreSQL; Django Admin as CMS |
| Development backend | `127.0.0.1:8000` (local development only); Android emulator `10.0.2.2:8000` |
| API | Versioned REST under `/api/v1/` |
| Absolute rule | **HomeScreen NEVER displays ads** (BR-ADS-01; see ADR-018) |
| Priorities | 1) Content quality 2) Learning effectiveness 3) Retention |
| Team constraint | Solo developer + AI agent; every decision is judged on operability by one person |
| Scope | Architecture decisions only. This document changes no code, no `pubspec.yaml`, and no Day 1 requirement. |

> **How to read this document:** Each ADR records one decision, why it was
> made, what was rejected, and what it costs. "Accepted" means the Day 2
> architecture work proceeds on that basis; it does not mean the code
> exists. Anything marked **TBD** or **Deferred** is an explicit open
> decision, not a default to invent in code. If an ADR and a Day 1 document
> appear to conflict, the Day 1 business rules win (especially BR-ADS-01)
> and the conflict must be raised, not silently resolved.

### Companion documents

| Document | Contents |
|---|---|
| [PRD.md](PRD.md) | Product requirements, phased scope, business rules (incl. BR-ADS-01), open questions Q1–Q12 |
| [product_vision.md](product_vision.md) | Vision, mission, segments, principles, differentiators, roadmap |
| [SRS.md](SRS.md) | Software/functional requirements (FR/NFR/BR IDs) and system behaviour |
| [feature_list.md](feature_list.md) | Feature catalogue by category, level, and tier |
| [application_pages.md](application_pages.md) | Page/screen inventory, incl. HomeScreen |
| [learning_system.md](learning_system.md) | Pedagogy, placement, gamification, spaced review (§7.4), feedback |
| [monetization.md](monetization.md) | Free / Premium / One-Time Purchase tiers, AdMob rules, entitlements |
| [technical_requirements.md](technical_requirements.md) | Day 1 architecture baseline, stack, environments, non-functional requirements |
| [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) | Pre-A1 foundation + A1–C2 outcomes and exit criteria |
| [architecture.md](architecture.md) | Day 2 system architecture |
| [project_structure.md](project_structure.md) | Day 2 repository/module layout |
| [technology_stack.md](technology_stack.md) | Day 2 technology inventory, pubspec disposition, version policy |

---

## 1. Decision principles (apply to every ADR below)

These principles are inherited from Day 1 and are not re-decided here:

1. **Content quality > learning effectiveness > retention > revenue.**
   No architecture choice may trade content correctness or learning
   outcomes for ad yield or engagement mechanics ([PRD.md](PRD.md) §2,
   [product_vision.md](product_vision.md)).
2. **BR-ADS-01 is absolute.** The HomeScreen must NEVER display
   advertisements — any format, any tier, any locale, any experiment, any
   remote-config state. ADR-018 makes this structural, not conventional.
3. **Original or licensed content only.** Interchange-style course
   integration, if pursued, means original or properly licensed material
   aligned to a syllabus structure — never reproduction of copyrighted
   textbook text, audio, exercises, or artwork ([PRD.md](PRD.md) risk R1,
   [SRS.md](SRS.md) BR-CONTENT-01). The CMS records a rights source per
   content item (ADR-015).
4. **Levels are A0/Pre-A1 foundation, then A1–C2.** "A0" is the internal
   code for the Pre-A1 foundation track defined in
   [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md); learner-facing copy
   calls it a foundation track into A1, never an official CEFR level
   ([PRD.md](PRD.md) §5.2, [SRS.md](SRS.md) FR-011). Data models store the
   level as an enum `A0, A1, A2, B1, B2, C1, C2` so sorting and filtering
   are total and unambiguous.
5. **Solo developer + AI agent.** Prefer boring, well-documented,
   single-process-where-possible technology with strong typing and
   testability. Operational surface area is a cost, not a virtue.
6. **Server is the authority** for entitlements, XP totals, streaks, and
   scoring reconciliation; the client is the authority for nothing except
   unsynced local work, which it must never silently lose
   ([technical_requirements.md](technical_requirements.md) §4.7).
7. **No fake production implementations** ([SRS.md](SRS.md) BR-DEV-06):
   no mock entitlements, stub scores, or placeholder content in
   production paths. Undecided things stay visibly TBD.
8. **Development addresses are configuration, never literals in feature
   code.** Dev default `http://127.0.0.1:8000`; Android emulator
   `http://10.0.2.2:8000`; physical devices use the dev machine's LAN
   address or a tunnel. None of these may appear in staging/production
   config ([technical_requirements.md](technical_requirements.md) §4.9).

## 2. ADR index

| ADR | Title | Status |
|---|---|---|
| ADR-001 | Modular monolith backend (not microservices) | Accepted |
| ADR-002 | Riverpod for state management and dependency injection | Accepted |
| ADR-003 | GoRouter for declarative routing and deep links | Accepted |
| ADR-004 | Dio as the HTTP client | Accepted |
| ADR-005 | Freezed + json_serializable for immutable models | Accepted |
| ADR-006 | Drift (SQLite) for local persistence; Isar rejected | Accepted |
| ADR-007 | JWT auth: ~15-minute access + rotating ~30-day refresh with blacklist | Accepted |
| ADR-008 | PostgreSQL as the system-of-record database | Accepted |
| ADR-009 | Redis + Celery + Celery Beat for cache, queues, and schedules | Accepted |
| ADR-010 | Firebase Cloud Messaging (FCM) for push notifications | Accepted |
| ADR-011 | AdMob + in-app purchase with server-side verification and entitlements | Accepted |
| ADR-012 | Offline-first client with sync outbox and idempotency | Accepted |
| ADR-013 | Feature-first Flutter structure with layered features | Accepted |
| ADR-014 | Monorepo: Flutter at repository root, Django under `backend/` | Accepted (proposed layout) |
| ADR-015 | Django Admin as the content management system | Accepted |
| ADR-016 | Cloud object storage + CDN for media delivery | Accepted |
| ADR-017 | URL API versioning under `/api/v1/` | Accepted |
| ADR-018 | HomeScreen no-ads enforcement (BR-ADS-01) | Accepted (non-negotiable) |
| ADR-019 | Material 3 design system | Accepted |
| ADR-020 | Spaced-repetition algorithm deferred (SM-2 vs FSRS) behind an interface | Deferred by design |

---

## ADR-001 — Modular monolith backend (not microservices)

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** The backend must serve accounts, CEFR A0/Pre-A1–C2 content
  across 15 categories, progress/XP/streaks, spaced review, entitlements,
  ads policy, and push scheduling ([SRS.md](SRS.md),
  [technical_requirements.md](technical_requirements.md) §3.2). The team is
  a solo developer plus an AI agent, with no production traffic yet and
  hosting still TBD ([PRD.md](PRD.md) Q8).
- **Decision:** One Django project deployed as a single service (plus
  Celery workers/Beat from the same codebase, ADR-009), internally split
  into bounded Django apps (e.g. accounts, content, learning, commerce,
  notifications) with explicit interfaces between them. Modules communicate
  in-process; cross-module writes go through service functions, not direct
  model poking from views.
- **Reason:** A monolith gives one deployable, one database transaction
  boundary, one log stream, and one thing to back up — the only operable
  shape for one person. Modular boundaries preserve the option to extract
  a service later if a measured bottleneck demands it.
- **Alternatives considered:** Microservices per domain (rejected:
  distributed transactions for entitlements/XP, N deployments, N on-call
  surfaces, premature); serverless functions (rejected: Django Admin CMS
  and Celery Beat fit poorly, cold-start and local-dev friction at
  `127.0.0.1:8000`); a single unstructured Django app (rejected: boundary
  erosion makes later extraction and testing painful).
- **Advantages:** Fast local development; atomic entitlement + progress
  updates; simple CI/CD (one image); refactoring across modules is cheap.
- **Disadvantages:** Whole-service deploys; a runaway query can affect all
  features; discipline is required to keep module boundaries real.
- **Consequences:** [architecture.md](architecture.md) defines module
  boundaries and allowed dependencies; code review (human or agent) checks
  for boundary violations. Scaling is vertical first, then read replicas /
  worker scaling, before any service split is even proposed. A split
  requires a new ADR superseding this one, with measured evidence.

## ADR-002 — Riverpod for state management and dependency injection

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** `pubspec.yaml` currently declares two competing, unused
  state-management packages, `get` and `provider`
  ([technical_requirements.md](technical_requirements.md) §1.1, §4.3). Day 1
  left the choice open (technical_requirements Q-1) with criteria:
  testability without widget pumping, compile-time safety, async/error
  modelling, DI story, maintenance, migration cost.
- **Decision:** Riverpod is the single state-management and
  dependency-injection solution. `get` and `provider` are removed (see
  [technology_stack.md](technology_stack.md) pubspec disposition; removal
  happens in a later code task, not this document).
- **Reason:** Riverpod models async state (loading/empty/success/error —
  required on every data surface) as first-class values, is compile-time
  safe without `BuildContext` lookups, supports provider overrides for
  tests and flavors, and is actively maintained. It replaces both the
  state and the service-locator roles, so no second DI package is needed.
- **Alternatives considered:** Provider (rejected: `BuildContext`-coupled,
  runtime lookup failures, weaker async modelling; keeping it only because
  it is already declared would entrench an unused dependency); GetX/`get`
  (rejected: global mutable state and navigation/DI coupling fight the
  layered architecture in ADR-013 and hurt testability); Bloc/Cubit
  (credible, rejected for MVP: more boilerplate per feature for a solo
  developer; revisit only via superseding ADR); plain `setState` +
  `ValueNotifier` (rejected: does not scale to auth, entitlements, sync,
  and catalog state shared across screens).
- **Advantages:** One mental model for state + DI; providers are unit
  testable in isolation; auto-dispose and family providers fit per-lesson
  and per-level state; overrides make fake repositories trivial in tests.
- **Disadvantages:** Learning curve and code-generation step for annotated
  providers; provider graph mistakes surface as subtle rebuild behaviour;
  another codegen tool alongside Freezed (ADR-005) lengthens build setup.
- **Consequences:** Feature code exposes providers from its application
  layer (ADR-013); widgets never construct repositories or call Dio/Drift
  directly. The BR-ADS-01 regression test (ADR-018) overrides ad-policy
  providers to prove HomeScreen renders no ad under any state. Generated
  provider code is committed or regenerated in CI per
  [technology_stack.md](technology_stack.md) version policy — never
  hand-edited.

## ADR-003 — GoRouter for declarative routing and deep links

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** The app has a large screen inventory
  ([application_pages.md](application_pages.md)), tabbed home navigation,
  auth-gated routes, notification and deep-link entry points, and a hard
  rule that HomeScreen reached by any path (cold start, tab, back, deep
  link, notification tap, resume) shows no ads (ADR-018).
- **Decision:** GoRouter owns all navigation: a single declarative route
  table, typed route parameters where practical, redirect logic for
  auth/onboarding/placement gating, and shell routes for the tabbed
  scaffold.
- **Reason:** Declarative routes make the full navigation graph auditable
  in one place — essential for proving no route renders an ad on
  HomeScreen and no gated content is reachable without entitlement.
  Deep links and web-style URLs come for free if a web companion is ever
  approved ([SRS.md](SRS.md) §9.2).
- **Alternatives considered:** Navigator 1.0 imperative pushes (rejected:
  route graph invisible, deep-link handling hand-rolled); `get` routing
  (rejected with GetX in ADR-002); auto_route (credible, rejected: extra
  codegen for marginal gain over GoRouter for this team size).
- **Advantages:** Central redirect guards; testable route table; deep-link
  and notification routing share one code path; shell routes keep tab
  state (including HomeScreen) predictable.
- **Disadvantages:** Redirect loops are a real failure mode and need
  tests; nested shell + modal flows require care; version upgrades have
  historically changed APIs, so pinning matters
  ([technology_stack.md](technology_stack.md)).
- **Consequences:** No feature calls `Navigator.push` with ad-hoc routes
  outside the table except for ephemeral dialogs/sheets. Every new screen
  in [application_pages.md](application_pages.md) gets a route entry and,
  if gated, a redirect test. Notification payloads carry route paths, not
  screen class names.

## ADR-004 — Dio as the HTTP client

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** The client talks to the DRF API at `/api/v1/` (ADR-017),
  dev default `http://127.0.0.1:8000`, Android emulator
  `http://10.0.2.2:8000`. It needs JWT attachment and refresh (ADR-007),
  idempotency keys for outbox sync (ADR-012), timeouts, cancellation, and
  typed error mapping. `dio` is already declared in `pubspec.yaml`
  (unused) and Day 1 asked whether to retain it
  ([technical_requirements.md](technical_requirements.md) Q-11).
- **Decision:** Keep Dio as the single HTTP client, wrapped behind a
  project-owned API client interface so feature code never imports Dio
  directly.
- **Reason:** Interceptors are exactly the seam needed for auth headers,
  single-flight token refresh, idempotency keys, request logging
  (redacted), and retry-with-backoff policy. It is mature and already in
  the dependency list, so retention costs less than replacement.
- **Alternatives considered:** `http` package (rejected: interceptors,
  cancellation, and upload progress would be hand-built); Chopper/Retrofit
  codegen clients (rejected for MVP: another generator; the API surface is
  still moving); raw `dart:io` HttpClient (rejected: too low-level).
- **Advantages:** One place for base-URL/flavor config, timeouts, and error
  taxonomy; multipart uploads for speaking recordings; cancellation on
  screen dispose; testable via adapter fakes.
- **Disadvantages:** Interceptor ordering bugs (e.g. refresh loops) are
  subtle; Dio types must not leak into domain layer, which requires
  discipline; retries must be restricted to idempotent requests.
- **Consequences:** The wrapper maps every failure to typed domain
  failures (offline, unauthorized, validation, server, rate-limited with
  `Retry-After`). Cleartext HTTP is permitted only in development builds
  against `127.0.0.1:8000` / `10.0.2.2:8000` / LAN dev addresses;
  production is HTTPS only ([SRS.md](SRS.md) EI-API-01).

## ADR-005 — Freezed + json_serializable for immutable models

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** API DTOs, domain entities, and UI state need value equality,
  `copyWith`, exhaustive unions for async/result states, and reliable JSON
  (de)serialization against the `/api/v1/` contract. Hand-written
  boilerplate across 15 categories × A0–C2 content types would be a defect
  farm for a solo developer.
- **Decision:** Freezed for immutable data classes and sealed unions;
  json_serializable for JSON mapping. Generated files are produced by
  build_runner and are never hand-edited.
- **Reason:** Compile-time exhaustiveness on states such as
  loading/empty/success/error and entitlement tiers prevents whole classes
  of UI bugs; generated equality makes Riverpod rebuild behaviour
  predictable (ADR-002); generated JSON code removes typo-driven parsing
  bugs.
- **Alternatives considered:** Hand-written classes with manual
  `==`/`hashCode`/`fromJson` (rejected: boilerplate, drift, review
  burden); `equatable` + manual JSON (rejected: still manual JSON);
  built_value (credible, rejected: heavier API, smaller current momentum
  than Freezed for this use).
- **Advantages:** Less code to review; unions model domain states honestly;
  DTO/domain separation is cheap, so API changes do not ripple into UI.
- **Disadvantages:** Code-generation step in every build/CI run; generated
  code inflates diffs; version skew between Freezed, json_serializable,
  and build_runner must be managed by pinning.
- **Consequences:** Models live in feature domain/data layers (ADR-013);
  DTOs mirror `/api/v1/` payloads and map to domain entities at the
  repository boundary. CI fails if generated code is stale. Unknown enum
  values from the server (e.g. a future CEFR or tier value) must degrade
  gracefully, not crash older app versions.


## ADR-006 — Drift (SQLite) for local persistence; Isar rejected

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Offline-first behaviour (ADR-012) needs structured local
  storage: downloaded lesson metadata, review queue, sync outbox,
  bookmarks, entitlement snapshot, and daily-plan cache
  ([technical_requirements.md](technical_requirements.md) §4.6–4.7,
  [SRS.md](SRS.md) FR-053–FR-055). Day 1 left the local-DB choice open
  (technical_requirements Q-11).
- **Decision:** Drift over SQLite is the local database. Isar is rejected
  and shall not be added. Secrets (tokens) do **not** live in Drift; they
  live in flutter_secure_storage (see
  [technology_stack.md](technology_stack.md)).
- **Reason:** Drift gives type-safe SQL with compile-time-checked queries,
  explicit schema migrations, relational modelling that mirrors the
  PostgreSQL schema (ADR-008), and straightforward unit testing against
  in-memory SQLite. SQL skills transfer directly between client and
  server. Isar's maintenance trajectory and native-core dependency are a
  risk a solo developer should not take on for the app's most
  loss-sensitive data (unsynced progress).
- **Alternatives considered:** Isar (rejected: maintenance risk,
  NoSQL model fits relational progress/review/outbox data poorly, harder
  to inspect/debug on device); sqflite raw SQL (rejected: stringly-typed
  queries, manual mapping); Hive/shared_preferences for structured data
  (rejected: no relational integrity, no migrations story — acceptable
  only for trivial flags, and even then prefer Drift/secure storage);
  Realm (rejected: vendor/SDK weight, sync product not needed).
- **Advantages:** Migrations are explicit and testable; queries are
  type-checked; reactive streams feed Riverpod providers; the database
  file is inspectable with standard SQLite tools during support.
- **Disadvantages:** Code generation (another build_runner consumer);
  schema design up front is real work; SQLite threading/isolate behaviour
  must be respected for large catalog writes.
- **Consequences:** Every schema change ships with a migration and a
  migration test from the previous released schema; destructive migration
  (dropping unsynced outbox rows) is forbidden. The outbox table is the
  durability boundary for offline work (ADR-012). Local data is treated as
  a cache + outbox, never as the system of record — PostgreSQL is
  (ADR-008).

## ADR-007 — JWT auth: ~15-minute access + rotating ~30-day refresh with blacklist

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Account-based product with cross-device progress and paid
  entitlements ([PRD.md](PRD.md) S4, [SRS.md](SRS.md) FR-007 area). Day 1
  left JWT vs opaque/session open
  ([technical_requirements.md](technical_requirements.md) §3.4, Q-2).
  Guest mode and social sign-in providers remain open product questions
  ([PRD.md](PRD.md) Q1) and are **not** decided by this ADR.
- **Decision:** Stateless JWT access tokens with a short lifetime
  (~15 minutes) plus rotating refresh tokens (~30 days) with server-side
  blacklisting of used/revoked refresh tokens. Refresh rotation: each
  refresh issues a new refresh token and blacklists the old one; reuse of
  a blacklisted refresh token revokes the token family and forces
  re-authentication. Tokens are stored client-side only in
  flutter_secure_storage. Exact lifetimes are configuration values, tuned
  within these orders of magnitude, not literals scattered in code.
- **Reason:** Short-lived access tokens limit the blast radius of a leaked
  token while keeping the API stateless behind Gunicorn/Nginx; rotating,
  blacklisted refresh tokens give real revocation (logout, password
  change, account deletion, suspected theft) that pure stateless JWT
  lacks — essential when entitlements and child-safety decisions
  ([PRD.md](PRD.md) Q5) may require immediate session kill.
- **Alternatives considered:** Opaque server-side session tokens
  (credible, rejected: a database/Redis lookup per request and more moving
  parts for the same revocation story; revisit if token introspection
  needs grow); long-lived access tokens (rejected: unrevocable window too
  large); Django session cookies for the mobile API (rejected: cookie
  handling and CSRF posture fit the Admin CMS, not the mobile client —
  Admin keeps its own session auth, ADR-015).
- **Advantages:** API scales horizontally without session affinity;
  revocation is real; Dio interceptor refresh (ADR-004) is a well-trodden
  pattern; per-device sessions can be listed/revoked.
- **Disadvantages:** Blacklist storage and cleanup (Celery Beat job,
  ADR-009); clock-skew sensitivity; refresh-race handling on the client
  must be single-flight or users get logged out spuriously.
- **Consequences:** 401 handling, refresh, and forced re-auth are tested
  paths ([SRS.md](SRS.md) BR-DEV-09); an expired/revoked session returns
  the learner to sign-in **without deleting locally saved unsynced
  progress** ([SRS.md](SRS.md) acceptance criteria). Social sign-in, if
  approved later, issues the same token pair after provider verification —
  it does not create a second auth system.

## ADR-008 — PostgreSQL as the system-of-record database

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Relational, integrity-sensitive data: users, enrollments,
  lesson attempts, review history (full timestamp/grade/interval history
  required by ADR-020), XP ledger, streaks, subscriptions, one-time
  purchases, entitlements, content catalogue with CEFR levels A0–C2
  ([technical_requirements.md](technical_requirements.md) §5). Day 1
  already named PostgreSQL; this ADR records why and what it binds.
- **Decision:** PostgreSQL is the only system-of-record database. Django
  ORM migrations are the schema change mechanism. Check constraints
  enforce domain invariants in the database (CEFR level enum, tier enum,
  score ranges, non-zero XP, subscription period ordering), not only in
  application code.
- **Reason:** Transactions protect entitlement + purchase + XP updates;
  constraints and foreign keys protect progress data that learners
  experience as irreplaceable; JSONB is available for genuinely
  semi-structured content payloads without abandoning relational
  integrity; Django's PostgreSQL support is first-class.
- **Alternatives considered:** MySQL/MariaDB (rejected: weaker constraint/
  JSON story for this schema, no advantage for this team); SQLite in
  production (rejected: concurrent writers, Celery workers, and Admin
  editing outgrow it immediately — SQLite's place is on-device via Drift,
  ADR-006); a NoSQL primary store (rejected: relational integrity is the
  point; see ADR-006 reasoning mirrored server-side); separate databases
  per module (rejected: that is microservice data ownership without
  microservices, ADR-001).
- **Advantages:** One backup/PITR story; mature indexing for catalog,
  leaderboard, and due-review queries; full-text search available before
  any external search service is justified.
- **Disadvantages:** Operational care (backups, vacuum, connection limits)
  is on the solo developer until hosting is chosen ([PRD.md](PRD.md) Q8);
  schema migrations on large tables need planning.
- **Consequences:** No feature may keep authoritative state only in Redis
  (ADR-009) or on device (ADR-006). Backup/restore is rehearsed before
  real accounts exist; retention periods remain an open owner decision
  ([technical_requirements.md](technical_requirements.md) Q-12).

## ADR-009 — Redis + Celery + Celery Beat for cache, queues, and schedules

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Work that must not block requests: push dispatch (ADR-010),
  store-notification processing and entitlement reconciliation (ADR-011),
  daily-plan generation, streak/goal rollover, review-due computation,
  media processing, cache invalidation on content publish (ADR-015),
  token-blacklist cleanup (ADR-007), and rate-limit/cache storage
  ([technical_requirements.md](technical_requirements.md) §3.7–3.8).
- **Decision:** Redis serves as cache, rate-limit store, and Celery broker;
  Celery workers execute asynchronous tasks; Celery Beat schedules
  periodic tasks. All three run from the same codebase/image as the
  monolith (ADR-001). Tasks are idempotent and safe to retry.
- **Reason:** Django + Celery + Redis is the most documented async stack
  for a solo Django developer; Beat replaces hand-rolled cron scripts with
  schedule definitions in code; Redis caching protects PostgreSQL from
  catalog/home read load.
- **Alternatives considered:** Synchronous-only request handling (rejected:
  push, reconciliation, and media work would time out requests and lose
  work on deploy); cron + management commands only (rejected: no retry,
  visibility, or queueing); RabbitMQ broker (credible, rejected: one more
  system to operate when Redis is already required for cache); cloud
  queues (deferred: hosting is TBD, [PRD.md](PRD.md) Q8 — revisit at
  hosting decision without changing task code).
- **Advantages:** Retries with backoff; scheduled jobs versioned with code;
  cache and broker share one operated component; workers scale
  independently of web processes.
- **Disadvantages:** Redis is another production component to monitor and
  secure; Beat must run as exactly one instance or jobs double-fire;
  task idempotency is a design obligation on every task author.
- **Consequences:** Every Celery task documents its idempotency key and
  retry policy; Beat schedules are reviewed like code. Redis data is
  always reconstructible from PostgreSQL — losing Redis degrades
  performance, never correctness. Quiet-hours and notification caps from
  [learning_system.md](learning_system.md) §7.5 are enforced in the
  dispatch task, not trusted to the client.

## ADR-010 — Firebase Cloud Messaging (FCM) for push notifications

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Daily-plan reminders, streak-at-risk, review-due summaries,
  and optional league/teacher updates, under strict opt-in, quiet-hours
  (default 22:00–07:00 local), and anti-spam caps
  ([learning_system.md](learning_system.md) §7.5). Both Android and iOS must
  be served by one backend path.
- **Decision:** FCM is the push transport for Android and iOS (via APNs).
  The backend owns scheduling, caps, quiet hours, and copy; the client
  owns permission UX and route handling (ADR-003). Device tokens are
  stored server-side per user/device and pruned on FCM invalid-token
  feedback.
- **Reason:** One integration covers both platforms; FCM is free at this
  scale and is the default path AdMob/analytics-adjacent tooling assumes;
  server-side dispatch through Celery (ADR-009) makes caps enforceable.
- **Alternatives considered:** Direct APNs + FCM separately (rejected:
  double integration for no gain); OneSignal or similar vendor (rejected
  for MVP: another data processor and privacy-label surface,
  [SRS.md](SRS.md) Q-11, when FCM suffices); local notifications only
  (rejected as sole mechanism: cannot reflect server state such as league
  results or teacher updates — may still complement FCM for on-device
  reminders if justified later).
- **Advantages:** Single token model; topic/condition sends available if
  needed; delivery feedback loop for token hygiene.
- **Disadvantages:** Google dependency and FCM/APNs credential management;
  notification permission denial must degrade gracefully; payload size and
  priority limits require data-minimal messages.
- **Consequences:** Notification payloads carry IDs and route paths, never
  personal learning data. Tapping a notification may land on HomeScreen —
  which still shows no ads (ADR-018). Analytics/crash vendor choice
  remains open ([SRS.md](SRS.md) Q-11); FCM adoption does not silently
  adopt Firebase Analytics.

## ADR-011 — AdMob + in-app purchase with server-side verification and entitlements

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Revenue is Premium subscriptions + One-Time Purchase packs +
  permitted-surface AdMob ads; Premium sees no ads anywhere; HomeScreen
  sees no ads ever (BR-ADS-01, ADR-018). Prices, periods, trials, and pack
  catalogue are TBD ([PRD.md](PRD.md) Q2, [monetization.md](monetization.md)).
  Client-reported purchase state is forgeable and must never grant access
  by itself.
- **Decision:** Client uses `google_mobile_ads` for AdMob and
  `in_app_purchase` for Play Billing / StoreKit. The server is the
  entitlement authority: purchase receipts/tokens are verified server-side
  with the stores, store server notifications (renewal, cancel, refund,
  revoke, grace period) are processed via Celery (ADR-009), and the
  resulting entitlement state is what the API returns and the client
  caches (time-bounded snapshot for offline, ADR-012). Ad eligibility is
  decided by a domain policy fed by server entitlement state; Premium =
  no ad requests at all. Rewarded ads, if ever approved
  ([SRS.md](SRS.md) Q-8), grant benefits only after server-side callback
  verification, and never award XP/progress ([SRS.md](SRS.md) BR-ADS-04).
- **Reason:** Server-side verification is the only defence against receipt
  forgery, refund abuse, and cross-device entitlement drift; a single
  entitlement model serves subscriptions, packs, restores, and future
  teacher/family offerings without client forks.
- **Alternatives considered:** Client-only entitlement checks (rejected:
  trivially bypassed, fails store-policy and revenue-integrity needs);
  RevenueCat or similar entitlement vendor (credible, deferred: adds a
  data processor, cost, and dependency before scale justifies it — the
  server entitlement model keeps this adoptable later); web checkout
  (rejected for MVP: [monetization.md](monetization.md) A2, digital goods
  via store billing only); ad mediation/secondary networks (deferred:
  [monetization.md](monetization.md) A1).
- **Advantages:** One entitlement truth across devices, reinstalls, and
  refunds; ad policy and paywall logic testable server-side; store
  notification handling is auditable.
- **Disadvantages:** Store verification/notification plumbing is intricate
  and must be tested in sandboxes; entitlement snapshot expiry offline
  needs careful UX so progress is never deleted
  ([technical_requirements.md](technical_requirements.md) §8.6).
- **Consequences:** Entitlement scenario tests (purchase → verify → grant;
  renewal; cancel-until-period-end; grace; refund/revoke; restore;
  double-sell prevention) are merge-blocking
  ([SRS.md](SRS.md) BR-DEV-09). Prices live in store consoles, never
  hardcoded in app or server code. Whether One-Time Purchase packs remove
  ads globally/in-pack/not at all remains an owner decision
  ([PRD.md](PRD.md) Q6) — the policy module must encode whichever answer
  is chosen, with HomeScreen excluded regardless (ADR-018).

## ADR-012 — Offline-first client with sync outbox and idempotency

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Learners have intermittent connectivity
  ([SRS.md](SRS.md) A-1); downloaded entitled lessons, review queue, and
  bookmarks must work fully offline, with progress/XP/streak inputs
  queueing and syncing idempotently ([SRS.md](SRS.md) FR-053–FR-055,
  NFR-014–NFR-016; [learning_system.md](learning_system.md) §7.6). Day 1
  left offline caching scope open ([PRD.md](PRD.md) Q12); this ADR decides
  the mechanism, while scope (which packs, size limits) stays tunable.
- **Decision:** The client is offline-capable by design: catalog/home use
  stale-while-revalidate caching; lesson content downloads are durable
  until deleted/expired; every offline mutation (attempts, review grades,
  bookmarks, writing drafts) is written to a Drift **outbox** (ADR-006)
  with a client-generated idempotency key and client timestamp, then
  uploaded in order when connectivity returns. The server deduplicates on
  the idempotency key, so retries have exactly-once effect. Conflict
  policy is deterministic: server wins for entitlements and XP totals;
  documented merge rules for progress; streak/goal credit uses local
  completion time, not sync time. UI shows offline/sync state honestly;
  failures surface with retry and are never silently dropped.
- **Reason:** An outbox turns "offline support" from a pile of special
  cases into one mechanism every feature uses; idempotency keys make
  flaky-network retries safe; deterministic conflicts make two-device use
  testable ([SRS.md](SRS.md) FR-050).
- **Alternatives considered:** Online-only with error screens (rejected:
  fails the target learners' connectivity reality and Day 1 NFRs);
  last-write-wins full-state sync (rejected: silently loses progress);
  CRDT-based sync (rejected for MVP: complexity far beyond the data model
  needs); background-sync-only via workmanager as the primary mechanism
  (rejected as primary: OS scheduling is opportunistic — see pubspec
  disposition in [technology_stack.md](technology_stack.md); sync must
  also trigger on app foreground and connectivity regain).
- **Advantages:** Lessons completable offline end-to-end; exactly-once
  server effect under retries; sync behaviour is unit/integration
  testable with a fake backend.
- **Disadvantages:** Outbox schema and merge rules are real design work;
  entitlement snapshot expiry offline needs careful policy; storage
  management UX (download sizes, deletion) is required, not optional.
- **Consequences:** Every mutating API endpoint under `/api/v1/` accepts
  and deduplicates idempotency keys (ADR-017). Offline/sync tests
  (queue → reconnect → exactly-once) are merge-blocking. Downloaded
  content respects entitlement at download time and snapshot expiry
  thereafter, without ever deleting learner progress.


## ADR-013 — Feature-first Flutter structure with layered features

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Fifteen content categories, A0–C2 path, gamification,
  commerce, and social features must be built and maintained by a solo
  developer + AI agent without the codebase collapsing into a ball of
  cross-imports. Day 1 requires UI / business-logic / data separation
  ([technical_requirements.md](technical_requirements.md) §4.2, §1.2).
- **Decision:** Feature-first layout: each feature (auth, home, catalog,
  lesson, review, profile, commerce, …) owns its presentation,
  application (Riverpod providers/use-cases), domain (entities, failures),
  and data (DTOs, repositories, Drift/Dio adapters) layers. Shared code
  lives in a small `core/` (theme, routing, API client, errors) and
  `shared/` (reusable widgets) only when genuinely used by multiple
  features. Features depend on other features' domain interfaces, never on
  their data or presentation internals.
- **Reason:** Feature-first keeps everything about one capability in one
  place — the unit of work for both a solo human and an AI agent — while
  internal layering keeps widgets dumb, logic testable, and Dio/Drift
  replaceable behind repositories (ADR-004, ADR-006).
- **Alternatives considered:** Layer-first (`lib/screens`, `lib/models`,
  `lib/services` for the whole app — rejected: every feature change
  touches every folder; ownership invisible); no structure / single-file
  growth from the current demo `lib/main.dart` (rejected outright);
  package-per-feature monorepo (deferred: build/CI overhead unjustified
  until the team or compile times demand it).
- **Advantages:** Navigable by feature; test boundaries align with folders;
  deleting or deferring a feature is a folder operation; agent tasks can
  be scoped to one feature safely.
- **Disadvantages:** Some duplication across features before shared code is
  extracted; boundary discipline needs review/lint enforcement; `core/`
  can become a dumping ground if unguarded.
- **Consequences:** [project_structure.md](project_structure.md) is the
  normative layout; new features follow it or amend it by ADR. HomeScreen
  lives in the home feature, which has **no dependency on the ads feature
  or ad SDK wrappers** — a structural guarantee behind ADR-018.

## ADR-014 — Monorepo: Flutter at repository root, Django under `backend/`

- **Status:** Accepted (proposed layout; directory creation is a later
  implementation task)
- **Date:** 2026-12-14
- **Context:** The repository `arakanthanaung11/learn_english` currently
  contains only the Flutter project at its root (package `learn_english1`,
  demo `lib/main.dart`). The Django backend does not exist yet. API
  contract changes, docs, and client/server features evolve together.
- **Decision:** One repository (monorepo): Flutter app remains at the
  repository root; the Django project is created under `backend/`; shared
  documentation stays in `docs/`; CI configuration covers both stacks.
  This document proposes the layout; it does not create directories or
  move files.
- **Reason:** Atomic commits across API + client + docs prevent contract
  drift; one issue/PR history for a solo developer; the existing Flutter
  root layout (and its platform folders) is undisturbed, avoiding a
  disruptive move before any feature code exists.
- **Alternatives considered:** Separate backend repository (rejected:
  cross-repo contract changes and version skew for a team of one);
  moving Flutter into `app/` or `mobile/` now (rejected: churn, broken
  paths, no benefit until a second client exists); backend at root with
  Flutter nested (rejected: inverts the existing layout for no gain).
- **Advantages:** Single clone, single CI, docs beside code; API version
  changes (ADR-017) reviewed with their client impact in one PR.
- **Disadvantages:** CI must path-filter so docs-only or backend-only
  changes do not run full mobile builds; repository size grows with media
  fixtures if unmanaged (media belongs in cloud storage, ADR-016, not
  git).
- **Consequences:** [project_structure.md](project_structure.md) defines
  the exact tree, including `backend/` module layout (ADR-001) and where
  Docker/CI files live. Package/application ID renaming
  (`learn_english1` → final ID) remains an owner decision
  ([PRD.md](PRD.md) Q7) and is not smuggled into this layout decision.

## ADR-015 — Django Admin as the content management system

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Content quality is priority 1; authors need an
  author → review → publish workflow over 15 categories × A0–C2 with CEFR
  tagging, media, and a rights record per item (original/licensed only;
  no copyrighted textbook reproduction — §1 principle 3). Day 1 assumes
  Django Admin suffices for Phase 1 ([PRD.md](PRD.md) A5,
  [technical_requirements.md](technical_requirements.md) §6).
- **Decision:** Django Admin, with role/permission customizations,
  lifecycle states (draft / in-review / published / archived), audit log,
  and publish-time cache invalidation, is the CMS. No custom CMS frontend
  is built for MVP. Admin uses Django session auth with staff-only access,
  separate from learner JWT auth (ADR-007).
- **Reason:** It is already in the stack, operates directly on the
  PostgreSQL system of record (ADR-008), and gives permissions, history,
  and CRUD for free — the fastest path to a safe editorial workflow for a
  solo developer. Content-team trial in Phase 1 validates the assumption.
- **Alternatives considered:** Headless CMS product (rejected for MVP:
  another service, data sync between CMS and PostgreSQL, cost); custom
  React/Flutter-web CMS (rejected: a second frontend to build and secure
  before content exists); content as files in git (rejected: no editorial
  workflow, no rights/lifecycle enforcement, unusable for non-developer
  authors).
- **Advantages:** Zero extra infrastructure; lifecycle and rights fields
  enforced by model constraints; preview/publish can trigger Celery cache
  invalidation and CDN purge (ADR-009, ADR-016).
- **Disadvantages:** Admin UX is functional, not delightful, for rich
  lesson authoring; complex exercise editing may need custom admin views
  over time; Admin must be hardened (staff MFA policy TBD, IP/allowlist
  options at hosting decision).
- **Consequences:** If the Phase 1 content trial falsifies assumption A5,
  the escape hatch is targeted Admin extensions first, custom CMS only via
  superseding ADR. Interchange-aligned material, if any, enters through
  the same rights-record workflow as all content — alignment to a syllabus
  never implies permission to reproduce a textbook.

## ADR-016 — Cloud object storage + CDN for media delivery

- **Status:** Accepted (provider TBD with hosting, [PRD.md](PRD.md) Q8)
- **Date:** 2026-12-14
- **Context:** Lessons need audio (listening, pronunciation), images, and
  downloadable offline packs served to Android/iOS learners, many on slow
  connections. Media must not bloat git (ADR-014) or the Django app
  servers, and entitled downloads need access control.
- **Decision:** Media files live in cloud object storage; a CDN fronts
  public/cacheable media; entitled or pre-release media is served via
  signed, expiring URLs issued by the API. Django stores media metadata
  and rights records (ADR-015), never media blobs in PostgreSQL.
  Publish/unpublish triggers CDN invalidation via Celery (ADR-009).
- **Reason:** Object storage + CDN is the standard, cheap, scalable media
  path; signed URLs reconcile offline downloads (ADR-012) with entitlement
  control (ADR-011); keeping bytes out of the database keeps backups and
  migrations fast.
- **Alternatives considered:** Serving media from Django/Gunicorn local
  disk (rejected: does not scale, breaks with multiple instances, slow for
  distant learners); media in PostgreSQL (rejected: backup/restore and
  query performance harm); bundling all media in the app binary
  (rejected: store size limits, content updates would need app releases —
  a small bundled starter set for first-run/offline remains allowed if
  justified in [architecture.md](architecture.md)).
- **Advantages:** Global low-latency delivery; storage cost decoupled from
  compute; cache headers and versioned URLs make content updates safe.
- **Disadvantages:** Provider choice, egress pricing, and signed-URL
  plumbing are real work; CDN cache invalidation mistakes can serve stale
  or withdrawn content — rights takedown must purge reliably.
- **Consequences:** Media URLs in API payloads are versioned/immutable per
  content revision so clients and CDN cache safely. Provider selection is
  bundled with the hosting decision ([PRD.md](PRD.md) Q8,
  [SRS.md](SRS.md) Q-10); this ADR fixes the shape, not the vendor.

## ADR-017 — URL API versioning under `/api/v1/`

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Mobile clients in the stores cannot be force-upgraded
  instantly; backend and content must evolve without breaking installed
  app versions ([SRS.md](SRS.md) EI-API-02,
  [technical_requirements.md](technical_requirements.md) §3.10). Dev base
  URL is `http://127.0.0.1:8000` (emulator `http://10.0.2.2:8000`), so dev
  API root is `http://127.0.0.1:8000/api/v1/`.
- **Decision:** All learner API endpoints live under `/api/v1/`. Within a
  version, changes are additive/backward-compatible (new optional fields,
  new endpoints); breaking changes create `/api/v2/` with a deprecation
  window covering app versions still active in the stores. JSON only for
  the learner API. Errors use one documented envelope; mutating endpoints
  accept idempotency keys (ADR-012).
- **Reason:** URL versioning is explicit, cache-friendly, log-friendly, and
  trivially routable in Django/Nginx; it makes the supported-contract
  question answerable from any log line or bug report.
- **Alternatives considered:** Header/media-type versioning (rejected:
  invisible in logs and browser debugging, easy for clients to omit);
  unversioned API with "just don't break it" (rejected: unenforceable
  across store release lag); date-based versions (rejected: more versions
  to reason about than a solo developer needs).
- **Advantages:** Old app versions keep working during deprecation;
  contract tests can pin `/api/v1/` behaviour; CDN/cache rules per version
  are simple.
- **Disadvantages:** Two versions may need simultaneous maintenance during
  a deprecation window; discipline required to resist "small" breaking
  changes inside v1.
- **Consequences:** OpenAPI tooling (see
  [technology_stack.md](technology_stack.md), supporting tech) documents
  the v1 contract; client DTOs (ADR-005) tolerate unknown fields/enum
  values. Minimum supported app version policy and forced-upgrade UX are
  release decisions, recorded when first needed — never used to smuggle
  BR-ADS-01 changes (ADR-018).

## ADR-018 — HomeScreen no-ads enforcement (BR-ADS-01)

- **Status:** Accepted — non-negotiable business rule, not a preference
- **Date:** 2026-12-14
- **Context:** BR-ADS-01 ([PRD.md](PRD.md) §7, [SRS.md](SRS.md) §7.1,
  [monetization.md](monetization.md) §1): **the HomeScreen must NEVER
  display advertisements** — banner, interstitial, rewarded, native,
  app-open, or house/promotional creative presented as an ad — for any
  learner, tier, locale, experiment, or environment, at any time,
  including first launch, return from background, notification entry, and
  deep-link entry. No ad slot, placeholder, or reserved ad space may exist
  on HomeScreen ([SRS.md](SRS.md) EI-UI-05). Changing this rule requires a
  PRD version increment with a change record; no flag, experiment, or
  monetization change may override it.
- **Decision:** Enforcement is structural and layered:
  1. **Code structure:** the home feature has no dependency on the ads
     feature, ad-policy providers, or `google_mobile_ads` wrappers
     (ADR-013). HomeScreen cannot render what it cannot import.
  2. **Policy allowlist:** ads render only on surfaces explicitly
     allow-listed in [monetization.md](monetization.md) (BR-ADS-02);
     unlisted surfaces are ad-free by default. HomeScreen is not, and
     cannot be added to, the allowlist by configuration.
  3. **Remote config / feature flags cannot enable HomeScreen ads.** Flag
     schemas have no HomeScreen ad key; server ad-policy responses never
     include HomeScreen; client policy code treats any such value as
     invalid and ignores it. Experiments must never test BR-ADS-01
     ([technical_requirements.md](technical_requirements.md) §11.5).
  4. **No ad request is made for HomeScreen, ever** — not preload-and-show,
     not overlay on resume, not app-open over HomeScreen
     ([technical_requirements.md](technical_requirements.md) §2.3).
  5. **Regression test:** `home_screen_never_shows_ads` runs in CI on every
     change — Free-tier account, test ads configured to fill on approved
     placements, HomeScreen opened via cold start, tab navigation, back
     navigation, deep link, notification tap, and resume-from-background;
     asserts no ad widget/SDK view/placeholder/reserved space in the
     HomeScreen tree and no HomeScreen ad impression recorded. Failure
     blocks merge/release; deleting or skipping the test requires explicit
     owner approval ([technical_requirements.md](technical_requirements.md)
     §8.6, [SRS.md](SRS.md) BR-DEV-09).
  6. **Release audit:** BR-ADS-01 verification on release builds is on the
     release checklist; HomeScreen ad impressions target exactly 0 in
     analytics ([PRD.md](PRD.md) §14).
- **Reason:** The ad-free HomeScreen is a trust differentiator
  ([product_vision.md](product_vision.md) PP-05/D3) and a hard product
  rule. Convention ("developers must remember") fails under deadline and
  agent-generated code; structure, allowlists, and a blocking test do not
  rely on memory.
- **Alternatives considered:** Policy-by-convention + manual QA (rejected:
  one accidental placement breaches a non-negotiable rule); remote-config
  kill-switch that could also enable (rejected: any switch that can turn
  HomeScreen ads on eventually will, by mistake or experiment); showing
  "house ads"/promotions on HomeScreen (rejected: BR-ADS-01 covers
  promotional creative presented as an ad; genuine product announcements
  need owner-approved, non-ad design review, not an ad slot).
- **Advantages:** Breach requires deliberately breaking structure, policy,
  and tests simultaneously — visible in review; monetization elsewhere
  stays free to evolve within BR-ADS-02…05.
- **Disadvantages:** HomeScreen cannot be used for revenue experiments;
  app-open ad formats are effectively constrained away from the most
  common entry surface; the regression test must be maintained across
  navigation changes (ADR-003).
- **Consequences:** Any PR touching home, ads, routing, flags, or
  monetization must state its BR-ADS-01 impact. Ad SDK initialization must
  not preload formats that could surface over HomeScreen on resume.
  Premium ad-free-everywhere (BR-ADS-02/03 in Day 1 numbering) and
  no-ads-during-exercises rules remain separate, additional constraints —
  satisfying them never substitutes for this ADR.

## ADR-019 — Material 3 design system

- **Status:** Accepted
- **Date:** 2026-12-14
- **Context:** Day 1 mandates a premium Material 3 UI on Android and iOS
  from one Flutter codebase ([PRD.md](PRD.md), [SRS.md](SRS.md),
  [application_pages.md](application_pages.md)), with accessibility and
  i18n requirements (English + Burmese initially, TBD) and low-end Android
  devices in the audience.
- **Decision:** Material 3 (`useMaterial3`) with a project design-token
  layer (color schemes for light/dark, typography, spacing, shapes) built
  on Flutter's Material components. Custom widgets compose Material
  primitives; no second UI kit is adopted.
- **Reason:** Material 3 is Flutter's first-class, maintained design
  system; tokens give a premium, branded look without forking components;
  built-in accessibility semantics and adaptive components reduce solo-dev
  burden across phone sizes.
- **Alternatives considered:** Cupertino-first UI (rejected: doubles design
  surface; Day 1 specifies Material 3); a third-party UI kit (rejected:
  dependency and maintenance risk, visual inconsistency); fully custom
  rendered UI (rejected: accessibility and platform-behaviour cost).
- **Advantages:** Dynamic color and dark mode support; consistent
  components for catalog, lesson, and gamification surfaces; design tokens
  make brand changes (final name/logo TBD, [PRD.md](PRD.md) Q7) cheap.
- **Disadvantages:** Material look must be deliberately branded to feel
  premium rather than default; iOS users get Material idioms (accepted
  Day 1 trade-off); token discipline required to avoid hard-coded colors.
- **Consequences:** No hard-coded colors/text styles in feature widgets —
  theme tokens only. Loading/empty/error states use shared components
  ([technical_requirements.md](technical_requirements.md) §1.2). Animation
  and shimmer packages from the current pubspec are dispositioned in
  [technology_stack.md](technology_stack.md); Material motion defaults are
  preferred over extra animation dependencies.

## ADR-020 — Spaced-repetition algorithm deferred (SM-2 vs FSRS) behind an interface

- **Status:** Deferred by design (interface accepted; algorithm choice open)
- **Date:** 2026-12-14
- **Context:** Spaced review is core to learning effectiveness
  ([learning_system.md](learning_system.md) §7.4, [SRS.md](SRS.md) FR-037):
  cards move new → learning → review → lapsed/relearning, graded
  Again/Hard/Good/Easy, reviewable offline (ADR-012), never paywalled for
  already-earned items, never interrupted by ads. SM-2 is simple and
  well-understood; FSRS predicts retention better but needs review-history
  data to fit parameters. Launch choice is Day 1 open question Q1 in
  [learning_system.md](learning_system.md) §13.
- **Decision:** Defer the SM-2 vs FSRS choice; build behind a scheduling
  interface now. The data model stores **full review history** (timestamp,
  grade, interval, card state) from day one so either algorithm — and a
  later migration between them — is possible without data loss. Scheduling
  logic lives server-side in the learning module (ADR-001) with the client
  caching the due queue for offline review; offline grades sync through
  the outbox (ADR-012) and are reconciled server-side.
- **Reason:** Choosing now would be guessing: FSRS parameters cannot be
  validated without pilot review data, and SM-2's adequacy is an empirical
  question. The interface + full-history model keeps both options open at
  near-zero cost, while content quality (priority 1) is not blocked.
- **Alternatives considered:** Commit to SM-2 now (rejected as a permanent
  decision: risks entrenching ease-factor state that complicates FSRS
  migration — SM-2-style initial intervals may still be the launch
  *implementation* behind the interface); commit to FSRS now (rejected:
  unvalidatable parameters, explainability and implementation risk before
  pilot data); no spaced repetition at launch (rejected: violates Day 1
  learning requirements).
- **Advantages:** No data loss whichever way the decision lands; pilot
  retention data decides with evidence; client contract (due queue, grade
  submission) is stable across algorithm swaps.
- **Disadvantages:** Interface design must avoid leaking SM-2-specific
  concepts (ease factor) into API/DTOs; initial intervals/caps remain
  proposed/TBD values needing pilot tuning
  ([learning_system.md](learning_system.md) §7.4).
- **Consequences:** The algorithm decision is revisited with pilot data
  against the Day 1 criteria (implementation risk, data volume,
  explainability, measured retention) and recorded as a superseding ADR.
  Until then, no code or copy may claim a specific algorithm's benefits,
  and review history must never be pruned in a way that forecloses FSRS.

---

## 3. Day 1 open questions: resolved vs still open

### 3.1 Resolved by Day 2 ADRs (this document + [technology_stack.md](technology_stack.md))

| Day 1 question | Resolution |
|---|---|
| State-management choice; dependency keep/remove list ([technical_requirements.md](technical_requirements.md) Q-1) | Riverpod; `get` + `provider` removed (ADR-002; full pubspec disposition in [technology_stack.md](technology_stack.md)) |
| Auth token model: JWT vs opaque ([technical_requirements.md](technical_requirements.md) Q-2, in part) | JWT ~15-min access + rotating ~30-day refresh with blacklist (ADR-007). Social sign-in providers remain open. |
| Local DB choice, HTTP client retention, DI approach ([technical_requirements.md](technical_requirements.md) Q-11) | Drift (Isar rejected, ADR-006); Dio retained (ADR-004); DI via Riverpod (ADR-002) |
| Offline caching mechanism / scope shape ([PRD.md](PRD.md) Q12, in part) | Offline-first + outbox + idempotency (ADR-012). Exact pack scope/size limits remain tunable product decisions. |
| SRS algorithm ([learning_system.md](learning_system.md) Q1) | Explicitly deferred behind an interface with full review history (ADR-020) — resolved as a process decision, not an algorithm pick |
| Architecture shape implied across Day 1 (monolith vs services, repo layout, API versioning, CMS, media, push, async) | ADR-001, ADR-014, ADR-017, ADR-015, ADR-016, ADR-010, ADR-009 |

### 3.2 Still open (owner decisions; ADRs deliberately do not invent answers)

| Question | Source | Needed before |
|---|---|---|
| Guest mode vs account-at-first-launch; social sign-in providers | [PRD.md](PRD.md) Q1, [SRS.md](SRS.md) Q-6 | Onboarding/auth build |
| Premium prices/periods, pack catalogue/prices, trials, regional pricing | [PRD.md](PRD.md) Q2, [monetization.md](monetization.md) Q1–Q3 | Paywall build; store submission |
| Phase 1 category subset and content volume per category/level | [PRD.md](PRD.md) Q3, [SRS.md](SRS.md) Q-12 | Content production start |
| First-language order beyond Burmese; fade point to English-only | [PRD.md](PRD.md) Q4, [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) §7 | Authoring templates |
| Minimum age, parental consent, child-safety and ads/analytics consent model | [PRD.md](PRD.md) Q5, [SRS.md](SRS.md) Q-4 | Public launch (gate) |
| One-Time Purchase packs and ads (global / in-pack / none); exact Free limits | [PRD.md](PRD.md) Q6, [monetization.md](monetization.md) Q4–Q5 | Monetization build (HomeScreen excluded regardless, ADR-018) |
| Final app name, package/bundle IDs, signing owners, store accounts | [PRD.md](PRD.md) Q7, [SRS.md](SRS.md) Q-1 | Any public release (gate) |
| Production hosting provider/budget, domains, backups, monitoring, on-call; RPO/RTO | [PRD.md](PRD.md) Q8, [SRS.md](SRS.md) Q-10 | Closed beta with real accounts (ADR-016 provider follows this) |
| Speaking/writing feedback approach (self-compare vs validated scoring vs human) | [PRD.md](PRD.md) Q9, [SRS.md](SRS.md) Q-9 | Phase 2 feature build |
| Teacher offering scope and pricing | [PRD.md](PRD.md) Q10 | Phase 2–3 scoping |
| Numeric metric targets / north-star confirmation | [PRD.md](PRD.md) Q11 | Phase 1 launch readiness |
| Minimum Android/iOS versions, device matrix, target countries | [SRS.md](SRS.md) Q-3 | Release planning |
| Leagues/leaderboards and quests in MVP or later | [SRS.md](SRS.md) Q-7 | Gamification scope |
| Rewarded ads yes/no; exact ad placements, formats, frequency caps | [SRS.md](SRS.md) Q-8, [monetization.md](monetization.md) Q8 | Ads implementation (ADR-011/018 bound the answer) |
| Analytics/crash-reporting vendors and consent model | [SRS.md](SRS.md) Q-11 | SDK integration, privacy labels |
| Backup/log/audit retention periods | [technical_requirements.md](technical_requirements.md) Q-12 | Production launch |
| SM-2 vs FSRS final pick | [learning_system.md](learning_system.md) Q1 | After pilot review data (ADR-020) |

## 4. ADR process going forward

- New lasting decisions (hosting provider, analytics vendor, speaking
  feedback, SRS algorithm, any service extraction) get the next ADR number
  in this file, with the same Status/Date/Context/Decision/Reason/
  Alternatives/Advantages/Disadvantages/Consequences structure.
- Superseding an ADR means adding a new ADR and marking the old one
  Superseded — never editing history to pretend the old decision was not
  made. BR-ADS-01 (ADR-018) additionally requires a PRD version increment.
- Implementation tasks cite the ADRs they implement; a task that needs to
  violate an ADR stops and raises it instead of proceeding silently
  ([technical_requirements.md](technical_requirements.md) §1.2).
