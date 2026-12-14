# Technical Requirements — Learn English

| Field | Value |
|---|---|
| Document | Technical requirements and architecture baseline |
| Product | Learn English (working title; final store name TBD) |
| Version | 0.1 — Day 1 specification baseline |
| Status | Draft for owner review; TBD items are explicit decisions, not defaults to invent |
| Client | Flutter (Android + iOS), Material 3 premium UI |
| Backend | Django + Django REST Framework (DRF) |
| Database | PostgreSQL |
| CMS | Django Admin with role/lifecycle customizations |
| Development backend | `127.0.0.1:8000` by default, configurable per environment/flavor (§4.9) |
| Monetization | AdMob, Premium subscriptions, One-Time Purchase packs; prices TBD |
| Absolute rule | **HomeScreen NEVER displays ads** (SRS BR-ADS-01; enforced in §4.10 and tested in §8.6) |

This document specifies *how* the system shall be built so that the requirements in [SRS.md](SRS.md) are met. Companion documents: [PRD.md](PRD.md), [product_vision.md](product_vision.md), [feature_list.md](feature_list.md), [application_pages.md](application_pages.md), [learning_system.md](learning_system.md), [monetization.md](monetization.md), [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md). Sibling documents not yet in the repository are planned deliverables; links to them are forward references.

**Language:** "shall" = mandatory, "should" = strong recommendation (waive only with recorded reason), "may" = allowed option. "One-Time Purchase" is abbreviated OTP in product documents and means a non-recurring purchase, not a one-time password.

---

## 1. Scope, baseline, and development rules

### 1.1 Current baseline (honest starting point)

- The repository currently contains only the default Flutter counter demo: package `learn_english1`, a single `lib/main.dart`, and one default widget test. No backend, database, CMS, or product feature exists yet.
- `pubspec.yaml` declares **13 unused third-party dependencies**: `audioplayers`, `get`, `cached_network_image`, `provider`, `animations`, `shimmer`, `dio`, `workmanager`, `permission_handler`, `path_provider`, `flutter_secure_storage`, `photo_view`, `extended_image` (plus `cupertino_icons`). Several have no version constraint (`cached_network_image`, `permission_handler`) or `any` (`flutter_secure_storage`).
- This is **technical debt to resolve, not a foundation to build on blindly**: before feature work depends on any of them, each dependency shall be kept (pinned, justified, license-checked), replaced, or removed. In particular `get` and `provider` are competing state-management solutions; exactly one state-management approach shall be chosen (§4.3) and the other removed.
- Nothing in this document authorizes treating the demo or unused packages as implemented features (SRS BR-DEV-06: no fake production implementations).

### 1.2 Binding development rules

Every task, human or agent, shall follow SRS §7.5 (BR-DEV-01…BR-DEV-11). In engineering terms:

1. **Inspect before changing** — read existing code, architecture, and docs first.
2. **Follow existing architecture** — extend established patterns; propose changes explicitly.
3. **Never rewrite unrelated files; never remove working features without approval.**
4. **Modular, maintainable, testable** — small modules, clear interfaces, deliberate dependencies.
5. **Separate UI / business logic / data layers** on the client (§4.2) and bounded apps on the backend (§3.2).
6. **Proper error handling** — typed failures, user-safe messages, no leaked internals.
7. **Loading / empty / success / error states everywhere** a surface loads data.
8. **Secure authentication and authorization** — enforced server-side on every operation.
9. **Tests for important features** — auth, entitlements, ads placement, progress/XP/streak, sync, purchases (§8).
10. **Fix errors before done** — analysis clean, relevant tests green, project runnable after every task.
11. **No fake production implementations** — no mock data, stub entitlements, invented scores, or placeholder content in production paths.
12. **No invented copyrighted content** — original/licensed/public-domain only, source recorded (SRS BR-CONTENT-01).
13. **No hardcoded secrets or API keys** — environment/flavor configuration and secret stores only (§7.4).

### 1.3 Product priorities as engineering constraints

Content quality, learning effectiveness, and retention (in that order) outrank revenue mechanics. Engineering consequences: content versioning and review workflow are core infrastructure (§5, §6), progress/review data integrity is protected like financial data (§5.6), and ad integration is structurally incapable of reaching HomeScreen (§4.10).

---

## 2. Architecture overview

### 2.1 System context

```mermaid
flowchart TB
    subgraph Client["Flutter app (Android / iOS)"]
        UI["Presentation layer<br/>HomeScreen, lessons, review, paywall"]
        Domain["Domain layer<br/>use cases, entities, policies"]
        Data["Data layer<br/>API client, local DB, secure storage"]
        UI --> Domain --> Data
    end
    subgraph Backend["Django backend"]
        API["DRF API /api/v1/"]
        CMS["Django Admin CMS (staff only)"]
        Workers["Celery workers + beat"]
        API --> DB[("PostgreSQL")]
        CMS --> DB
        Workers --> DB
        Workers --> Broker[("Redis broker/cache")]
        API --> Broker
    end
    Data -->|"HTTPS REST/JSON (dev: 127.0.0.1:8000)"| API
    Data --> Media["Object storage + CDN<br/>audio / images"]
    API --> Media
    UI --> AdMob["AdMob SDK<br/>(allow-listed placements only;<br/>never HomeScreen)"]
    UI --> Billing["Play Billing / StoreKit"]
    API -->|"receipt verification +<br/>server notifications"| Billing
    Workers --> Push["FCM / APNs"]
    Push --> Client
```

### 2.2 Architectural principles

- **Server-authoritative state:** identity, entitlements, XP, streaks, badges, progress, and review scheduling truth live in PostgreSQL; the client caches and queues, never invents.
- **API-first:** every learner feature is an API capability first; the CMS and any future web client reuse the same domain rules.
- **Offline-capable client:** downloaded entitled content, review, and bookmarks work offline; mutations queue and sync idempotently (§4.7).
- **Content as data:** courses/lessons/exercises are versioned database content published via CMS, not hardcoded in the app binary.
- **Replaceable third parties:** ads, billing, push, analytics, and media sit behind internal interfaces so vendors can change without rewriting features.
- **Boring technology:** Django/DRF/PostgreSQL/Redis/Celery and Flutter with one state-management approach; novelty requires justification.
- **Security and privacy by design:** least privilege, data minimization, auditability (§7).

### 2.3 Request and data flows (representative)

| Flow | Path | Integrity rule |
|---|---|---|
| Sign-in | App → API auth → tokens → secure storage | Rate-limited; generic errors (SRS FR-002) |
| HomeScreen load | App → `GET /api/v1/home/` (aggregated) + cache | No ad request is made for HomeScreen, ever |
| Lesson completion | App → `POST …/attempts/` with idempotency key → XP/progress/review updates in one transaction | Exactly-once effect under retries |
| Purchase | Store sheet → receipt → API verification → entitlement grant | Client claim alone grants nothing |
| Content publish | CMS lifecycle → published version → API/CDN cache invalidation | Learners see only published versions |
| Push reminder | Celery beat → preference/quiet-hour check → FCM/APNs | No send to opted-out learners |

### 2.4 Environments at a glance

| Environment | Purpose | API base URL | Data |
|---|---|---|---|
| dev | Local development | Default `http://127.0.0.1:8000`, configurable (§4.9) | Seed/demo data only, clearly fake |
| staging | Pre-release verification, store sandbox testing | HTTPS staging domain (TBD) | Production-like, no real learner PII |
| production | Public learners | HTTPS production domain (TBD) | Real data; backups, monitoring, audit |

---

## 3. Django backend requirements

### 3.1 Stack and project structure

- Python and Django/DRF versions shall be currently supported releases, pinned in dependency files with a lockfile; upgrades are scheduled work, not surprises.
- Settings shall be split by environment (base/dev/staging/production) and read secrets/hosts from environment variables; `DEBUG=False` outside dev is enforced by checks.
- The project shall run under an ASGI/WSGI server behind a reverse proxy/load balancer in staging/production; the dev server (`runserver` on `127.0.0.1:8000`) is development-only.
- Code style, linting, formatting, and type checking (where adopted) run in CI (§8.7).

### 3.2 Apps / modules

Bounded Django apps; cross-app access goes through services/selectors, not random model imports:

| App | Responsibility |
|---|---|
| `accounts` | Custom user model, profile, auth, sessions/tokens, account deletion/export |
| `content` | Categories, courses, units, lessons, exercises, questions, options, vocabulary, media metadata, content versions |
| `learning` | Enrollments, lesson progress/attempts, daily plan, review items (spaced repetition), mistake review |
| `gamification` | XP events, levels, streaks, badges, quests, leagues |
| `commerce` | Products, subscriptions, purchases, receipts, entitlements, store notifications |
| `notifications` | Device tokens, preferences, push sending, in-app announcements |
| `ads` | Ad placement allow-list configuration, eligibility policy (no HomeScreen placement exists) |
| `cms` | Admin customizations, lifecycle workflow, bulk import, audit log views |
| `analytics` | Defined product events, aggregate reporting for Analyst role |
| `core` | Shared utilities, error envelope, pagination, permissions, health checks |

- Business logic shall live in service functions (write) and selectors (read), not in views, serializers, or admin classes alone, so API, CMS, and Celery tasks share one implementation.
- The 15 categories (SRS FR-019) are seeded reference data with stable slugs; renaming a category is a data migration plus SRS change, not an admin typo.

### 3.3 API design with DRF

- REST resources under `/api/v1/`; JSON only for learner API; content negotiation beyond JSON requires justification.
- Serializers validate input; views stay thin; permission classes are explicit on every view (default-deny).
- OpenAPI schema (e.g., drf-spectacular or equivalent) is generated and reviewed; breaking schema changes fail CI or require a version bump.
- Response payloads include only fields the client needs; personal data of other learners is never serialized (league display name/avatar only, opt-in).

### 3.4 Authentication: JWT vs session decision

The mobile API needs token auth; the CMS uses Django sessions. Decision criteria and default:

| Criterion | JWT (access + refresh) | Opaque token / session-backed |
|---|---|---|
| Revocation | Hard for access tokens; needs denylist/short expiry | Immediate server-side revocation |
| Offline verification | Possible, rarely needed here | Requires server round-trip |
| Complexity | Rotation, reuse detection, clock skew | Simpler; stateful lookup per request |
| Fit | Stateless API scaling | Fine with Redis/DB lookup at expected scale |

- **Default decision:** short-lived JWT access tokens with rotating refresh tokens, reuse detection, and server-side revocation records — *or* opaque tokens if the team prefers immediate revocation; the chosen option, lifetimes, and revocation behavior shall be recorded in an ADR before auth implementation. Either way: tokens are stored in platform secure storage on device (§4.6), never in plain preferences/logs.
- Social sign-in (Google/Apple), if approved, verifies provider tokens server-side and maps to the same account model; email collision rules are defined and tested.
- Password hashing uses Django's current recommended hasher; password policy and breached-password checks follow §7.2.
- CMS staff authentication is separate: Django admin sessions, MFA for privileged roles (§7.2), never the learner token.

### 3.5 Permissions and authorization

- Default permission: authenticated learner for learner endpoints; public endpoints (health, published catalog preview if approved) are an explicit allow-list.
- Object-level checks on every learner-owned resource (progress, bookmarks, downloads, entitlements, recordings): ownership is verified in querysets/services, tested with cross-account attempts (SRS FR-008).
- Entitlement checks gate paid content delivery server-side; serializers for locked content return metadata + lock reason, not lesson bodies/answers.
- Staff roles map to Django groups/permissions (§6.2); API staff endpoints, if any, reuse the same permissions.

### 3.6 Pagination, filtering, ordering, search

- Cursor or page-number pagination on all list endpoints with a maximum page size; response includes count/next/previous or cursor metadata consistently.
- Filtering uses explicit allow-listed fields (category, CEFR level, tier, skill); arbitrary ORM lookups from query params are forbidden.
- Search (SRS FR-051) starts with PostgreSQL full-text/trigram indexes; a dedicated search engine is added only when measured need exists.
- Ordering is deterministic (stable tie-breaker) so pagination cannot duplicate/skip rows.

### 3.7 Caching

- Redis cache for: published catalog fragments, home aggregation components, entitlement snapshots (short TTL), rate-limit counters, and Celery broker.
- Cache keys include content version and locale; publishing content invalidates affected keys (§6.5).
- Personalized responses are never shared-cacheable; `Cache-Control` headers distinguish public catalog data from private data.
- Cache failure degrades to database reads, not learner-facing errors, for read paths.

### 3.8 Async jobs (Celery)

- Celery workers + beat (or equivalent) handle: push sending, receipt re-verification/renewal reconciliation, daily-plan precomputation if needed, streak/day-boundary jobs, media processing, bulk-import processing, analytics aggregation, account-deletion execution, and backup verification tasks.
- Jobs are idempotent, retry with backoff and jitter, dead-letter/alert on repeated failure, and log job IDs without personal data.
- Scheduled jobs are timezone-aware; per-learner day boundaries use the learner's stored timezone, not server time.
- No request/response cycle waits on push, email, or store verification retries.

### 3.9 Media handling

- Uploads go to object storage (S3-compatible) via the CMS; the API serves metadata and signed/protected URLs for entitled media (§2.1, SRS EI-MEDIA-02).
- Validation: file type by content sniffing, size limits, malware scanning where available, image dimension/format normalization, audio format/bitrate standards.
- Required metadata before publish: alt text (images), transcript/captions (audio), license/source, CEFR/tier inheritance check.
- CDN caching with versioned URLs; replacing media creates a new version, never mutates a published lesson's audio silently.

### 3.10 API versioning and compatibility

- URL versioning (`/api/v1/`); additive changes within a version; breaking changes create `/api/v2/` with a deprecation window covering app versions still active in stores.
- The client sends app version/platform headers; the backend can return a minimum-supported-version signal for forced upgrade in security emergencies only.
- Content schema versioning is separate from API versioning (§5.5): older clients must skip/message unknown exercise types safely (SRS FR-026).

### 3.11 Error format

One envelope for all API errors:

```json
{
  "error": {
    "code": "entitlement_required",
    "message": "This lesson is part of Premium.",
    "fields": {"lesson_id": ["Not included in your plan."]},
    "request_id": "req_…"
  }
}
```

- `code` is a stable machine-readable string from a documented registry; `message` is safe to show (localized by client via code where needed); `fields` carries validation errors; `request_id` matches server logs.
- HTTP status codes are semantically correct (400/401/403/404/409/422/429/5xx); 404 vs 403 policy avoids leaking other learners' resource existence.
- Stack traces, SQL, and internal exception text never reach clients.

### 3.12 Rate limiting and abuse controls

- Per-IP and per-account limits on auth, password reset, search, purchase verification, and write-heavy endpoints; stricter limits with lockout/backoff on credential endpoints.
- 429 responses include `Retry-After`; legitimate offline-sync bursts are sized into limits.
- Bot/abuse signals (impossible XP velocity, receipt replay, token reuse) are logged and alerted (§7.6).

### 3.13 Logging, monitoring, health

- Structured JSON logs with request ID, endpoint, status, latency, app version; no passwords, tokens, receipts, recordings, or free-text writing in logs.
- Metrics: request rate/latency/errors per endpoint, DB connections/slow queries, Celery queue depth/failures, push success, purchase verification outcomes, entitlement grants.
- Health endpoints: liveness (process) and readiness (DB/Redis/storage) for load balancers; detailed health is staff-only.
- Error tracking (Sentry or equivalent, vendor TBD) with PII scrubbing; alerts per §11.6.

---

## 4. Flutter frontend requirements

### 4.1 Stack and project hygiene

- One Flutter codebase for Android and iOS; Dart/Flutter SDK versions pinned and upgraded deliberately with full test runs.
- Package/bundle IDs, app name, and signing are owner decisions (TBD) recorded before store setup; the demo identity (`learn_english1`, "Flutter Demo") shall not ship.
- `flutter analyze` with the project's lint set passes with zero errors; warnings are fixed or explicitly waived in code review.
- Dependencies: each package is pinned, justified, license-checked, and actually used; unused packages are removed (resolves the 13-dependency debt in §1.1).

### 4.2 Layered architecture

```text
lib/
  app/            # MaterialApp, theme, routing, flavors, DI composition root
  core/           # errors, result types, network client, storage, utils, design tokens
  features/
    home/         # HomeScreen (no ads — structurally)
    auth/  onboarding/  courses/  lesson_player/  daily_review/
    progress/  search/  bookmarks_downloads/  notifications/
    paywall/  settings/  ads/   # ads feature exposes allow-listed placements only
      presentation/   # widgets + state holders; no API/DB calls
      domain/         # entities, use cases, repository interfaces, policies
      data/           # API DTOs, local DB, repository implementations, mappers
  l10n/           # ARB files (§9)
```

- **Presentation** renders state and forwards intents; it contains no business rules beyond formatting.
- **Domain** is pure Dart where feasible: entities, use cases, entitlement/ad-placement policies; unit-testable without Flutter bindings.
- **Data** implements repository interfaces against API/local storage; DTOs never leak into presentation.
- Features depend on domain interfaces, not on each other's data layers; shared code moves to `core/` only when genuinely shared.

### 4.3 State management decision

Current state: both `get` and `provider` are declared and unused. Requirements:

- Exactly **one** state-management approach shall be chosen and recorded in an ADR before feature implementation; the unused package(s) are removed from `pubspec.yaml` in the same change.
- Decision criteria: testability without widget pumping, compile-time safety, boilerplate vs team familiarity, async/error state modeling, dependency-injection story, community maintenance, and migration cost. Candidates may include Provider, Riverpod, Bloc/Cubit, or GetX — evaluated against the criteria, not fashion.
- Whichever is chosen: loading/empty/success/error states are modeled explicitly (sealed states or equivalent); global mutable singletons for feature state are forbidden; state holders are created/disposed with clear ownership.

### 4.4 Routing and navigation

- Declarative routing with named routes/deep links for HomeScreen, course, lesson, review, progress, paywall, settings, and notification targets.
- Auth/onboarding guards are centralized: signed-out and not-onboarded states cannot reach learner pages by deep link.
- Back-stack behavior is specified per flow in [application_pages.md](application_pages.md) and covered by navigation tests.
- HomeScreen is a stable root destination; returning to it never triggers an ad (there is no ad code path to trigger).

### 4.5 Networking

- One HTTP client abstraction in `core/` (package choice justified; `dio` is a candidate only if retained deliberately) with: base URL from flavor config (§4.9), auth header injection, token refresh with single-flight semantics, timeouts, retry only for idempotent requests, and error mapping to the §3.11 envelope.
- Requests carry app version, platform, locale, and a client request ID.
- Certificate validation is never disabled; cleartext HTTP is allowed only in dev flavor builds (§4.9).
- API DTOs are versioned with the API; unknown fields are ignored, missing required fields produce a handled error state, not a crash.

### 4.6 Secure storage and local data

- Tokens and other secrets use platform secure storage (Keychain/Keystore via a maintained plugin, e.g. `flutter_secure_storage` if retained and pinned); never `SharedPreferences`/plain files.
- Structured local data (downloaded content metadata, review queue, sync outbox, bookmarks) uses a local database (SQLite via Drift/sqflite or equivalent, decision in ADR) with migrations.
- Downloaded media files live in app-private storage with size accounting and deletion (SRS FR-053).
- Logout clears tokens and personal caches per policy; account deletion clears local personal data.

### 4.7 Offline cache and sync

- Cache policy per data type: catalog (stale-while-revalidate), home (short TTL + offline snapshot), entitlements (time-bounded snapshot), lesson content (downloaded = durable until deleted/expired).
- Mutations offline (attempts, review grades, bookmarks, writing drafts) enter an **outbox** with idempotency keys and client timestamps; sync uploads in order, handles conflicts deterministically (server wins for entitlements/XP totals; documented merge for progress), and surfaces failures with retry.
- The UI shows offline/sync state honestly; no silent data loss (SRS FR-054, NFR-014…NFR-016).

### 4.8 Material 3 design system

- A single theme definition: color schemes (light/dark) from brand seed colors (TBD), typography scale, spacing/radius/elevation tokens, component themes (buttons, cards, chips, progress, dialogs, snackbars).
- Premium finish criteria: consistent iconography, purposeful motion (respecting reduced-motion), skeleton loading that matches layout, empty states with illustration/copy, and no default-demo styling anywhere.
- Design tokens are code constants/theme extensions, not magic numbers scattered in widgets.
- HomeScreen layout follows SRS FR-014; it contains **no ad slot, placeholder, or reserved ad space** in any theme or state.

### 4.9 Flavors and environments

- Flavors/build configurations: `dev`, `staging`, `prod` for Android and iOS, each with its own app ID suffix (non-prod), name, icon badge, API base URL, AdMob test/prod IDs, and analytics keys — supplied via `--dart-define`/config files, never hardcoded secrets.
- **Dev default base URL: `http://127.0.0.1:8000`.** This is a configuration default, not a literal in feature code.
- **Android emulator:** `127.0.0.1` inside the emulator is the emulator itself; reaching the host dev server uses the host alias `10.0.2.2` (i.e., `http://10.0.2.2:8000`) set in dev config.
- **iOS simulator:** shares the host network, so `127.0.0.1:8000` normally reaches the dev server directly.
- **Physical devices:** `127.0.0.1` is the device itself; developers configure the dev machine's LAN IP (e.g., `http://192.168.x.x:8000`) or a tunnel, with Django `ALLOWED_HOSTS`/bind address adjusted for dev only.
- Cleartext-HTTP exceptions (Android network security config / iOS ATS) exist **only** in dev flavor; staging/prod are HTTPS-only.
- A developer README section shall document these cases so "cannot connect to backend" is a known configuration step, not a bug hunt.

### 4.10 Ads integration (client structure)

- The `ads` feature exposes a placement API keyed by allow-listed placement IDs (SRS FR-068). There is **no HomeScreen placement ID, ad unit, widget, or preload call**; HomeScreen code does not import the ads feature.
- Ad eligibility (tier, consent, age signals, frequency caps) is decided by a domain policy fed by server entitlement state; Premium = no ad requests (SRS BR-ADS-03).
- Ad load failure collapses the placement without breaking layout; interstitials never interrupt exercises/recording/purchase (SRS FR-069).
- Test ad IDs in dev/staging; production IDs only via prod flavor config; consent flow (UMP or equivalent) gates personalized ads where required (SRS FR-071).

### 4.11 Billing integration (client structure)

- Store billing behind a domain interface; product catalog, prices, and offers come from the stores at runtime — no hardcoded prices (prices TBD until store configuration).
- Purchase flow: fetch products → store sheet → send receipt/token to backend → await entitlement confirmation → update UI; pending/deferred states are first-class.
- Restore purchases, subscription management deep links, and purchase history entry points per SRS FR-064/FR-066.

### 4.12 Push, permissions, media playback

- FCM/APNs token registration after sign-in, refresh handling, foreground/background/terminated tap routing to deep links.
- Permissions (notifications, microphone) requested in context with rationale (SRS FR-013); denial paths keep the app usable.
- Audio playback/recording behind interfaces with interruption handling (calls, other apps), speed control, and transcript display (SRS FR-028, FR-086).

---

## 5. Database requirements (PostgreSQL)

### 5.1 General

- PostgreSQL is the system of record; version is a currently supported release, pinned per environment.
- All tables have primary keys (UUID or bigint — one convention, recorded), `created_at`/`updated_at` timestamps (timezone-aware, UTC storage), and soft-delete only where a retention rule requires it.
- Foreign keys enforce referential integrity; `ON DELETE` behavior is explicit per relationship (cascade for owned progress, restrict/protect for published content and transactions).
- Money/price fields, if stored, use integer minor units + currency code; store prices remain authoritative.
- JSONB is used sparingly (exercise payloads, audit diffs, provider payloads) with schema validation in application code; queryable fields are real columns.

### 5.2 Key entities and relationships

| Entity | Key fields (summary) | Relationships |
|---|---|---|
| User | email (unique, normalized), password hash, status, locale, timezone, age-gate fields | 1–1 Profile; 1–many most learner data |
| Profile | display name, avatar ref, native language, goal, target CEFR, daily goal | Belongs to User |
| Category | slug (unique), name, sort order, icon ref | 1–many Course (via course.category or M2M if approved) |
| Course | title, description, CEFR level, tier, status, sort order | Belongs to Category; 1–many Unit |
| Unit | title, sort order, status | Belongs to Course; 1–many Lesson |
| Lesson | title, CEFR level, tier, skill tags, est. minutes, status, version | Belongs to Unit; 1–many Exercise |
| Exercise | type, prompt, payload (validated JSONB), sort order, skill | Belongs to Lesson; 1–many Question |
| Question | prompt, explanation, media refs | Belongs to Exercise; 1–many Option |
| Option | text, is_correct, sort order, feedback | Belongs to Question |
| VocabularyItem | term, part of speech, CEFR, meaning(s), example, audio ref, source | M2M Lesson; 1–many ReviewItem (per learner) |
| Enrollment | enrolled_at, status, last_lesson | User × Course (unique pair) |
| LessonProgress | status, best score, attempts, completed_at, content_version | User × Lesson (unique pair) |
| LessonAttempt | answers summary, score, XP awarded, idempotency key (unique) | Belongs to User + Lesson |
| ReviewItem | due_at, interval, ease, repetitions, lapses, state | User × (VocabularyItem or exercise/grammar ref) |
| XPEvent | amount, reason code, source ref, idempotency key | Belongs to User; append-only ledger |
| Badge | code (unique), criteria definition, name/description | M2M User via UserBadge |
| UserBadge | earned_at, context | User × Badge (unique pair) |
| Streak | current, longest, last_active_date, freezes | 1–1 User (plus daily activity rows) |
| League / LeagueMember | period, cohort, XP in period, opt-in status | User M2M League via member row (if shipped) |
| Product | store product IDs, type (subscription/pack), tier/pack mapping | 1–many Subscription/Purchase |
| Subscription | store, original transaction ID, status, period start/end, auto-renew | Belongs to User + Product |
| Purchase | store, transaction ID (unique), product, status, purchased_at | Belongs to User + Product |
| Receipt | raw provider payload (restricted), verification status/result | Belongs to Purchase/Subscription |
| Entitlement | scope (premium/pack/course), source, valid_from/until, status | Belongs to User; derived from verified commerce |
| AdImpression (optional) | placement ID, format, timestamp, tier segment | Aggregate-first; no HomeScreen placement can exist; store only if analytics need justifies it |
| Notification | category, title/body keys, deep link, sent/read state | Belongs to User; DeviceToken separate |
| DeviceToken | platform, token (unique), last_seen, invalidated_at | Belongs to User |
| Bookmark | target type/id, created_at | User × target (unique) |
| DownloadRecord (optional) | lesson/pack, size, downloaded_at, entitlement snapshot | Belongs to User (client may own detail) |
| ContentVersion | entity ref, version number, snapshot/hash, published_by/at | Belongs to content entities |
| AuditLog | actor, action, entity, diff summary, IP, timestamp | Append-only; staff actions |
| ConsentRecord | type (ads/analytics/terms), status, version, timestamp | Belongs to User/device |

- **XPEvent is an append-only ledger:** learner XP total is the sum (or a cached aggregate reconciled against) events; corrections are compensating events, never edits.
- **Entitlement is derived, not purchased directly:** store transactions → verification → entitlement rows; manual grants create entitlement + audit log with reason.
- **AdImpression is optional and aggregate-first:** AdMob reporting is the primary source; if stored, it contains placement IDs from the allow-list only — a HomeScreen row is impossible by construction and any such row is a sev-1 bug.

### 5.3 Indexing

- Unique indexes: user email, category slug, badge code, store transaction IDs, idempotency keys, (user, course) enrollment, (user, lesson) progress, (user, review target).
- Query indexes: content (status, category, CEFR level, tier, sort order); review items (user, due_at); progress (user, status); XP events (user, created_at); entitlements (user, status, valid_until); notifications (user, read_at); device tokens (user, platform).
- Full-text/trigram indexes for search fields (course/lesson titles, vocabulary term/meaning) per §3.6.
- Slow-query logging and `EXPLAIN` review for home/catalog/review hot paths before launch; indexes are added via migrations with concurrent creation where needed.

### 5.4 Constraints and integrity

- Check constraints: CEFR level in (Pre-A1, A1, A2, B1, B2, C1, C2); tier in (free, premium, one_time_purchase); scores/percentages in range; XP amount non-zero; subscription period end after start.
- Published content must have category, CEFR tag, tier, and required media/transcripts — enforced in service layer + DB constraints where expressible.
- One active Premium entitlement per user per scope; overlapping grants merge deterministically.
- Review scheduling fields maintain algorithm invariants (interval ≥ minimum, ease within bounds) enforced in domain code and tested.

### 5.5 Migrations and content versioning policy

- Every schema change is a reviewed Django migration; migrations are backward-compatible for one deploy step (expand → migrate → contract) so rollback does not require DB restore.
- Data migrations are idempotent and tested on production-like volume; destructive migrations require explicit owner approval and a backup checkpoint.
- Content edits to published lessons create a new ContentVersion; in-flight attempts reference the version they started (SRS FR-033).
- Seed data (15 categories, badge definitions, placement items) is version-controlled fixtures/migrations, identical across environments.

### 5.6 Backups, PITR, retention

- Automated backups with point-in-time recovery (WAL archiving or managed equivalent); retention window TBD by owner (recommend ≥ 7–30 days) and recorded.
- Restore drills on a schedule into staging; a backup that has never been restored is treated as no backup.
- Data retention schedule per category: account/profile (until deletion), progress/XP (until deletion), receipts/transactions (legal/tax period), audit logs (defined period), analytics events (defined period), recordings/writing (until learner deletes or account deletion), logs (short, defined).
- Account deletion executes the retention schedule: delete or anonymize personal data, retain only legally required records (SRS FR-006, NFR-022).

---

## 6. Admin CMS requirements (Django Admin)

### 6.1 Scope

- Django Admin is the CMS for launch; customizations (inlines for units/lessons/exercises/options, list filters, search, actions) are built within Django Admin rather than a separate front end.
- The CMS is staff-only, served on a non-publicized path/host, behind MFA for privileged roles, and never linked from the learner app.
- Admin performance: list views use `select_related`/`prefetch_related`, pagination, and filters so large catalogs stay usable.

### 6.2 Roles and permission matrix

| Capability | Super Admin | Content Editor | Reviewer | Teacher | Support | Analyst |
|---|---|---|---|---|---|---|
| Manage staff/roles | ✅ | — | — | — | — | — |
| Create/edit draft content | ✅ | ✅ | ✅ | ✅ | — | — |
| Submit for review | ✅ | ✅ | ✅ | ✅ | — | — |
| Approve/reject | ✅ | — | ✅ | — | — | — |
| Publish/archive | ✅ | — | ✅ | — | — | — |
| Curate paths/placement | ✅ | — | — | ✅ | — | — |
| View learner support data | ✅ | — | — | — | ✅ | — |
| Manual entitlement grant (audited) | ✅ | — | — | — | ✅* | — |
| View aggregate analytics | ✅ | — | — | ✅ | — | ✅ |
| Export personal data | ✅ | — | — | — | ✅* | — |

\* Support grants/exports require a recorded reason and are audit-logged; owner may require Super Admin approval. Separation of duties: an editor shall not approve their own content when enabled (default recommended, SRS FR-073).

### 6.3 Content lifecycle

- States: **draft → in review → approved → published → archived**, with reject returning to draft with reviewer notes.
- Transitions are role-gated service operations (not raw field edits), validate completeness (CEFR, tier, category, answers, explanations, media, transcripts, license/source), and write audit logs.
- Only published content is API-visible to learners; scheduled publishing (publish_at) is supported if needed without manual timing.
- Archiving/unpublishing follows SRS BR-CONTENT-03 for pack owners and existing progress.

### 6.4 Authoring experience

- Inline editing of course → units → lessons → exercises → questions → options with ordering controls.
- Vocabulary bulk import (CSV/structured file) with dry-run validation report: row errors listed, no partial silent corruption, import is transactional or resumable with a report.
- Media library: upload with metadata (alt text, transcript, license/source, CEFR/tier), reuse across lessons, orphan detection.
- Duplicate/clone course/lesson for variants; slug/ID stability warnings when editing published content.

### 6.5 Preview and cache invalidation

- Preview renders content as learners see it (tier badge, lock state, level) via preview tokens/endpoints that create no progress/entitlements.
- Publish/archive triggers API/CDN cache invalidation for affected catalog/home keys (§3.7).

### 6.6 Audit log

- Every create/update/transition/grant/export by staff writes an AuditLog row: actor, role, action, entity, diff summary, timestamp, IP.
- Audit logs are append-only for all roles except break-glass Super Admin procedures; retention per §5.6.
- Support views of learner data are logged (who viewed whom, when).

---

## 7. Security requirements

### 7.1 Baseline

- OWASP ASVS (level 2 target) for backend/CMS and OWASP MASVS for the mobile client guide implementation and review checklists.
- Threat model maintained for: credential stuffing, account takeover, entitlement fraud, receipt replay, XP/streak cheating, content scraping of paid material, CMS compromise, and ad fraud.

### 7.2 Authentication and session security

- Passwords hashed with Django's recommended hasher; minimum length and breached-password screening; generic auth errors; rate limiting/lockout (§3.12).
- Token lifetimes, rotation, reuse detection, and revocation per §3.4 ADR; logout revokes refresh capability.
- Staff: MFA required for Super Admin and recommended/required for Reviewer/Support (owner decision), strong session settings, IP allow-listing considered for CMS.
- Account recovery tokens: single-use, short-lived, hashed at rest, invalidating sessions per policy.

### 7.3 Authorization and data protection

- Default-deny permissions; object-level ownership checks; entitlement-gated content bodies/answers never sent to unentitled clients (§3.5).
- TLS 1.2+ everywhere in staging/production; HSTS; secure cookies for CMS; cleartext only in dev flavor (§4.9).
- Encryption at rest for database/backups/object storage via provider controls; field-level encryption considered for sensitive tokens/receipts.
- Personal data minimization: collect only what SRS features need; recordings/writing private by default, access-logged for staff.

### 7.4 Secrets management

- No secrets in git, client binary, or docs: Django secret key, DB credentials, store shared secrets/keys, AdMob production IDs where sensitive, push credentials, and signing keys come from environment/secret manager/CI secrets.
- `.env` files are local-only and git-ignored; example files contain placeholders only.
- Secret rotation procedure documented; leaked-secret response includes rotation + audit review.
- Client-embedded identifiers (AdMob app ID, Firebase config) are treated as identifiers, not authorization secrets; backend never trusts them.

### 7.5 Commerce and ad-fraud security

- **Server-side receipt verification** for Play and App Store; verify bundle/package, product, transaction uniqueness, and environment (sandbox vs production); store notifications (RTDN/App Store Server Notifications) processed idempotently with signature verification.
- Refunds/revocations/chargebacks revoke entitlements promptly; grace-period/billing-retry states follow store rules.
- Manual grants are audited with reason and expiry (§6.2).
- Ad fraud: follow AdMob policies, `app-ads.txt`, invalid-traffic monitoring; never incentivize ad clicks; rewarded ads (if approved) verify server-side callbacks where supported before granting benefits; no XP for ads (SRS BR-ADS-04).

### 7.6 Abuse, privacy, and compliance engineering

- Rate limits, anomaly detection (XP velocity, receipt replay, token reuse, scraping patterns), and alerting (§3.12–§3.13).
- Privacy: consent records (§5.2), export/deletion pipelines (SRS FR-006), GDPR/CCPA rights handling, COPPA/age-gating per owner decision (SRS NFR-024 — TBD, blocks launch).
- Store privacy declarations (App Privacy/Data Safety) generated from an SDK/data inventory reviewed on every dependency change.
- Dependency and container vulnerability scanning in CI; critical findings block release (SRS NFR-021).
- Security headers, CSRF protection for CMS/session surfaces, XSS-safe admin customizations, SQL-injection-safe ORM usage (no raw string SQL with user input).

---

## 8. Testing requirements

### 8.1 Test strategy

| Layer | Scope | Tools (candidates) |
|---|---|---|
| Flutter unit | Domain use cases, policies (ads/entitlement), review scheduling, mappers | `flutter_test`, mocking library TBD |
| Flutter widget | HomeScreen, lesson player, paywall, states (loading/empty/error) | `flutter_test`, golden tests for design system |
| Flutter integration/E2E | Onboarding → placement → lesson → review; purchase sandbox; offline sync | `integration_test` on device matrix |
| Django unit | Services, selectors, permissions, lifecycle transitions | Django test runner / pytest-django |
| Django API | Endpoint contracts, authz cross-account, error envelope, pagination | DRF test client |
| Contract | OpenAPI schema stability; client DTO compatibility | Schema diff in CI |
| Performance | API load on hot paths; app start/scroll on low-end device | k6/locust or equivalent; Flutter profiling |
| Accessibility | Semantics, contrast, text scaling, screen-reader flows | Automated checks + manual TalkBack/VoiceOver |
| Security | Authz matrix, receipt replay, token reuse, rate limits | Automated tests + periodic review |

### 8.2 Coverage and quality gates

- Coverage targets (owner may raise): domain/business logic ≥ 80% line coverage on both stacks; overall ≥ 70%; critical paths (auth, entitlements, ads policy, XP/streak, sync, purchases) require scenario tests regardless of percentage.
- Coverage is a floor, not the goal: untested acceptance criteria from the SRS are defects even at 100% coverage.
- CI gates (§8.7) block merge on: analysis/lint errors, failing tests, coverage drop below target for changed critical code, OpenAPI breaking change without version bump, and the HomeScreen-no-ads test (§8.6).

### 8.3 Django testing specifics

- Factories/fixtures for users, content at each lifecycle state, entitlements, and store payloads (sandbox receipts/notifications recorded as test fixtures with secrets removed).
- Permission-matrix tests for every CMS role (§6.2) and API endpoint, including cross-account ID guessing.
- Migration tests: migrate from previous release schema with representative data.
- Celery tasks tested eagerly/unit-wise plus idempotency/retry behavior.

### 8.4 Flutter testing specifics

- Widget tests for every data-driven surface in loading, empty, success, and error states (SRS BR-DEV-04).
- Golden tests for Material 3 components, HomeScreen, lesson player, and paywall in light/dark and large-text variants (reviewed diffs, not blind updates).
- Offline/sync tests: queue mutations offline, reconnect, assert exactly-once server effect with a fake or staging backend.
- Navigation/deep-link tests for notification and guard behavior (§4.4).

### 8.5 Device and OS matrix

- Minimum matrix before release: one low-end Android (entry RAM/storage), one mid-range Android, one current Android flagship-class, one older supported iPhone, one current iPhone; exact OS minimums TBD by owner (SRS Q-3).
- Emulator/simulator coverage in CI where feasible; physical-device passes for billing, push, audio recording, and ads.
- Network profiles: offline, 3G-class throttling, flaky reconnect during lesson completion and purchase.

### 8.6 Ad and entitlement test cases (mandatory)

- **HomeScreen-no-ads regression test** (`home_screen_never_shows_ads`): with a Free-tier account and test ads configured to fill on approved placements, open HomeScreen via cold start, tab navigation, back navigation, deep link, notification tap, and resume-from-background; assert no ad widget/SDK view/placeholder/reserved space exists in the HomeScreen tree and no HomeScreen ad impression is recorded. Runs in CI on every change; failure blocks merge/release; deletion/skip requires explicit owner approval (SRS BR-ADS-01).
- Placement allow-list tests: each approved placement renders only for eligible tiers; non-listed surfaces render nothing.
- Premium ad-free test: after entitlement grant, ad requests stop; after expiry, eligibility follows policy.
- Entitlement tests: purchase → verify → grant; renewal; cancel (access until period end); grace period; refund/revoke; restore; pack ownership; double-sell prevention; offline snapshot expiry without progress loss.
- Paywall tests: store-localized price/period displayed, close affordance works, no purchase without store confirmation, pending state grants nothing early.

### 8.7 CI pipeline

- On every pull request: backend lint/type/test, Flutter analyze/test, OpenAPI diff, dependency vulnerability scan, secret scanning, and build checks for Android/iOS (at least debug/profile; release builds on release branches).
- The project remains runnable after every task: a change that breaks build, analysis, or tests is not done (SRS BR-DEV-08).
- Test data/seeds never contain real learner data or production secrets.

---

## 9. Internationalization (i18n) requirements

- **UI strings:** all learner-facing strings in Flutter ARB files (`lib/l10n/`), generated localizations, no hardcoded widget strings; CI reports missing/untranslated keys per shipped locale.
- **Initial locales:** English plus Burmese as an explicit **assumption (TBD by owner)**; architecture shall support adding locales without code restructuring.
- **Pluralization and formatting:** ICU plural/select rules in ARB; dates/numbers/currency via locale-aware formatters; store prices use store localization, never manual conversion.
- **RTL readiness:** directional layout (`EdgeInsetsDirectional`, `AlignmentDirectional`), mirrored icons where appropriate, and an RTL pseudo-locale test build even before an RTL language ships.
- **Content localization model:** UI locale ≠ content scaffolding language. Vocabulary meanings/explanations are stored per target/scaffolding language in the CMS (translation rows keyed by language), English target content stays English, and scaffolding can fade by CEFR level (SRS FR-082).
- **CMS:** editors see translation completeness per content item; publishing rules define which locales must be complete.
- **Quality:** instructional copy translations are human-reviewed; machine translation alone does not ship for learner-facing teaching content (SRS NFR-034).
- **Backend:** API error codes are stable for client localization; server-sent notification copy is localized per learner locale at send time.

---

## 10. Accessibility requirements

- **Target:** WCAG 2.2 AA for mobile surfaces (SRS FR-083); conformance claims are made only after audit, not by intention.
- **Semantics:** every interactive element has label/role/state; images have alt text or are decorative; headings/focus order follow visual order; custom widgets expose semantics explicitly.
- **Screen readers:** TalkBack (Android) and VoiceOver (iOS) passes for onboarding, HomeScreen, lesson player, review, paywall, and settings before release.
- **Visual:** contrast ratios meet AA in light/dark themes; information is never conveyed by color alone (correct/incorrect also uses icon/text); touch targets ≥ 48dp/pt guidance.
- **Text scaling:** layouts survive system text scaling to the defined maximum (at least 200% where feasible) without clipping critical actions; tested on HomeScreen, lesson player, paywall.
- **Motion and audio:** respect reduced-motion settings; captions/transcripts for all listening audio (CMS-required); speaking exercises offer alternatives where feasible (SRS FR-086).
- **Testing:** automated semantics/contrast checks in CI plus manual assistive-technology passes in the release checklist (§8.1).

---

## 11. Production deployment requirements

### 11.1 Environments and configuration

- dev / staging / production fully separated: databases, storage buckets, AdMob units (test vs prod), store sandboxes vs production, push credentials, analytics properties.
- All configuration via environment variables/secret manager; production config changes are reviewed and auditable.
- Dev default backend `127.0.0.1:8000` with emulator/LAN variants (§4.9) never appears in staging/production config.

### 11.2 Hosting and containers

- Backend packaged as containers (API, Celery worker, beat, CMS served by same codebase) deployable to the owner's chosen host (managed container platform/VM/Kubernetes — TBD by budget and ops skill); PostgreSQL and Redis preferably managed with automated backups.
- Object storage + CDN for media; TLS certificates automated (e.g., ACME) with renewal monitoring.
- Infrastructure defined as code or documented runbooks sufficient to rebuild staging from scratch.

### 11.3 CI/CD

- CI per §8.7; CD deploys staging automatically on merge to the release branch and production via approved promotion with rollback.
- Database migrations run as a controlled deploy step with expand/contract compatibility (§5.5); failed migration halts deploy.
- Mobile releases: signed Android App Bundle and iOS archive via CI (fastlane or equivalent), store metadata/screenshots version-controlled, phased rollout with halt criteria.

### 11.4 Store release requirements

- Google Play and App Store listings: accurate descriptions (no score guarantees), age rating, privacy labels, data-safety form, ads declaration, target API levels, and review notes with test account.
- In-app purchase products configured and reviewed in both stores before monetized release; prices TBD until owner sets them in store consoles.
- Release checklist includes BR-ADS-01 verification on release builds, paywall policy review, consent flow check, and account-deletion flow check.

### 11.5 Feature flags and remote config

- Server-driven flags for: ad placements/caps, leagues/quests, new exercise types, paywall variants, and kill switches for faulty features.
- Flags have owners, defaults that fail safe (ads off, feature off), and removal dates; **no flag can enable ads on HomeScreen** — the placement does not exist to flag on.
- Experiments (A/B) require hypothesis, guardrail metrics (learning/retention), and never experiment with BR-ADS-01, pricing honesty, or entitlement correctness.

### 11.6 Monitoring, alerting, incident response

- Dashboards: API latency/errors, DB health, Celery queues, push/purchase/entitlement funnels, crash-free sessions, ad fill/revenue by placement (never HomeScreen).
- Alerts: API 5xx/latency breach, DB/storage saturation, Celery backlog, purchase-verification failures, entitlement-grant anomalies, backup failure, certificate expiry.
- Runbooks for: rollback, DB restore, store-notification outage, AdMob policy warning, compromised staff account, leaked secret.
- Status communication plan for learner-facing outages; post-incident reviews update this document where requirements change.

### 11.7 Backup, disaster recovery, scaling

- Backups/PITR and restore drills per §5.6; recovery point/time objectives set by owner (recommend RPO ≤ 1 hour, RTO ≤ 4 hours for launch, TBD).
- Scaling path: stateless API workers → read replica for catalog/analytics → Redis cache tuning → media CDN; load tests before marketing pushes (§8.1).
- Cost guardrails: budgets/alerts for hosting, storage/CDN egress, push/analytics tiers; audio bitrate and image sizes are cost as well as performance decisions.

---

## 12. Performance budgets

| Budget | Target | Measured how |
|---|---|---|
| Cold start to interactive HomeScreen | ≤ 2.5 s p75, mid-range device | Device-matrix profiling, production build |
| HomeScreen API aggregation | p95 ≤ 500 ms server-side | APM/metrics per endpoint |
| Catalog/search API | p95 ≤ 500 ms server-side | APM; slow-query log |
| Lesson answer feedback (local) | < 100 ms perceived | Widget/integration timing |
| App install size | Budget TBD by owner; monitor per release | CI size report, split/asset review |
| Audio file size | Bitrate standard per §3.9; size shown pre-download | CMS validation report |
| Image size | Responsive variants; no full-size originals in lists | CDN/media pipeline checks |
| Crash-free sessions | ≥ 99.5% target post-launch | Crash reporting |
| API availability | 99.5% monthly launch target (SRS NFR-010) | Uptime monitoring |

Budgets are release gates for regressions: a change that breaches a budget requires optimization or explicit owner waiver with a follow-up task.

---

## 13. Assumptions and open questions

### 13.1 Assumptions

- A-1: Initial locales English + Burmese (TBD); i18n architecture is required regardless (§9).
- A-2: AdMob, Play Console, App Store Connect, FCM/APNs accounts and credentials will be provisioned by the owner.
- A-3: Qualified content editors/reviewers are available; otherwise launch content scope shrinks (quality over quantity).
- A-4: One backend deployment serves both platforms; store-specific rules are handled in commerce code.
- A-5: Prices, subscription periods, pack contents, and trial policy are TBD and live in store consoles, not code.
- A-6: Pre-A1 is a foundation track into A1, not an official CEFR level; labeling reflects this.

### 13.2 Open questions (owner decisions)

| # | Question | Needed before |
|---|---|---|
| Q-1 | State-management choice (§4.3) and dependency keep/remove list (§1.1) | Feature implementation |
| Q-2 | Auth token model ADR: JWT vs opaque (§3.4); social sign-in providers | Auth implementation |
| Q-3 | Product name, package/bundle IDs, brand/design tokens | Store setup, UI build |
| Q-4 | Minimum Android/iOS versions; device matrix confirmation | Release planning |
| Q-5 | Age rating/minimum age; children in scope? (COPPA, ads, leagues) | **Launch sign-off** |
| Q-6 | Prices, periods, trials, pack contents | Store configuration, paywall |
| Q-7 | Exact ad placements, formats, frequency caps; rewarded ads yes/no | Ads implementation (HomeScreen excluded regardless) |
| Q-8 | Hosting provider/budget; RPO/RTO confirmation | Deployment build |
| Q-9 | Analytics/crash vendors and consent model | SDK integration, privacy labels |
| Q-10 | Speaking feedback approach (self-compare vs validated scoring) | Speaking feature scope |
| Q-11 | Local DB choice, HTTP client retention, DI approach | Client foundation |
| Q-12 | Backup retention, log retention, audit retention periods | Production launch |

### 13.3 Document control

- This document and [SRS.md](SRS.md) change together when behavior or architecture changes; requirement IDs in the SRS are never renumbered.
- Architecture decisions with lasting impact (state management, auth tokens, local DB, hosting) are recorded as ADRs referenced from the relevant section.
- TBD values shall not be replaced by invented production values in code, store listings, or learner-facing copy.
