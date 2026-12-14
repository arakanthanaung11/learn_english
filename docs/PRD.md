# Learn English — Product Requirements Document (PRD)

| Field | Value |
|---|---|
| Status | v1.0 — Day 1 PRD, for owner review (supersedes Draft v0.1; see §1) |
| Date | 2026-12-14 |
| Repository | `arakanthanaung11/learn_english` |
| Baseline inspected | `main` @ `31ce6a3`, clean working tree before this change |
| Platforms | Flutter app for Android and iOS; premium Material 3 UI |
| Backend | Django REST Framework + PostgreSQL; Django Admin as CMS |
| Development backend | `127.0.0.1:8000` (local development only; production hosting TBD) |
| Priorities | 1) Content quality 2) Learning effectiveness 3) Retention |
| Scope of this document | Product requirements, phased scope, business rules, assumptions, risks, decisions, metrics, acceptance criteria. No app code is changed by this task. |

> **How to read this document:** The owner's Day 1 specification
> **supersedes Draft v0.1 wherever the two conflict** (§1 records every
> material change and why). Anything marked **Assumption** or **TBD** is a
> working hypothesis, not a validated fact. All prices are **TBD /
> assumptions only**; no price stated anywhere in the Day 1 document set is a
> committed price. Detailed requirements live in the companion documents —
> this PRD summarises and links rather than duplicating them.

### Companion documents

| Document | Contents |
|---|---|
| [product_vision.md](product_vision.md) | Vision, mission, segments, principles, differentiators, roadmap |
| [SRS.md](SRS.md) | Software/functional requirements and system behaviour |
| [feature_list.md](feature_list.md) | Feature catalogue by category, level, and tier |
| [application_pages.md](application_pages.md) | Page/screen inventory, incl. HomeScreen |
| [learning_system.md](learning_system.md) | Pedagogy, placement, gamification, spaced review, feedback |
| [monetization.md](monetization.md) | Free / Premium / One-Time Purchase tiers, AdMob rules, entitlements |
| [technical_requirements.md](technical_requirements.md) | Architecture, stack, environments, non-functional requirements |
| [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) | Pre-A1 foundation + A1–C2 outcomes and exit criteria |

---

## 1. Document control, version history, and supersession

### 1.1 Version history

| Version | Date | Baseline | Summary |
|---|---|---|---|
| Draft v0.1 | 2026-12-14 | `main` @ `21b2fe5` | Offline-first, no-account, no-ads, Android-first app for Burmese-speaking beginners; 10-lesson MVP; bundled content. |
| **v1.0 (Day 1)** | 2026-12-14 | `main` @ `31ce6a3` | **This document.** International, account-based, monetized English-learning platform: Flutter Android + iOS, Django REST Framework + PostgreSQL backend, Django Admin CMS, premium Material 3 UI, gamification, CEFR A1–C2 across 15 categories, AdMob + Premium subscriptions + One-Time Purchase packs. |

### 1.2 Supersession record — what changed and why

The Day 1 specification is an owner-directed expansion of ambition from a
single-segment offline MVP to a complete commercial learning platform. Where
v0.1 and v1.0 conflict, **v1.0 governs**; v0.1 text must not be used to
constrain Day 1 design, scope, or estimates.

| # | Topic | Draft v0.1 (superseded) | v1.0 Day 1 (governing) | Why it changed |
|---|---|---|---|---|
| S1 | Audience | Burmese-speaking beginners only | International users; 7 segments (§4), Burmese beginners retained as one early segment | Owner Day 1 spec: international product |
| S2 | Platforms | Android first; iOS release out of scope | Android **and** iOS from Phase 1 | Owner Day 1 spec: Flutter Android + iOS |
| S3 | Accounts | No account, no sign-up, on-device progress only | User accounts with server-side progress and entitlements | Cross-device progress, subscriptions, and personalisation require identity |
| S4 | Connectivity / backend | Offline-first, bundled content, no server | Django REST Framework + PostgreSQL backend; content served/managed server-side via Django Admin CMS; dev backend `127.0.0.1:8000` | Catalogue scale (15 categories, A1–C2), accounts, and monetization require a backend/CMS |
| S5 | Monetization | No payments, subscriptions, or ads | AdMob ads (permitted surfaces only), Premium subscriptions, One-Time Purchase packs | Sustainable funding for content production |
| S6 | Advertising | No ads anywhere | Ads permitted on defined surfaces, but **HomeScreen must never display advertisements** (BR-ADS-01, §7) | Monetization with a hard trust boundary |
| S7 | Curriculum scope | Pre-A1/early-A1, 10 lessons | CEFR A1–C2 catalogue across 15 categories (§5), phased (§9); Pre-A1 retained as foundation/onboarding track into A1, not marketed as a separate CEFR level | Complete learner journey in one product |
| S8 | Exam preparation | Explicit non-goal (no IELTS/TOEFL) | Categories 12–13: IELTS Preparation, TOEFL Preparation | Exam candidates are a named segment with willingness to pay |
| S9 | Gamification | Out of scope (no streaks/gamification) | XP, streaks, levels, achievements as core retention system | Retention is a top-3 priority |
| S10 | Content operations | Bundled data files; CMS a post-MVP question | Django Admin CMS from Phase 1 for authoring/review/publishing | Content quality (priority 1) needs an editorial workflow |
| S11 | UI ambition | Simple lesson list; platform-default theming | Premium Material 3 UI as a differentiator | Premium positioning vs. ad-heavy competitors |
| S12 | Teachers | Secondary persona, no MVP implication | Named segment; assignment/progress in Phase 2, classroom tools Phase 3 | Teacher segment in Day 1 spec |

### 1.3 Material retained from v0.1 (adapted, still valid)

- **Burmese beginner persona** — retained as an early segment within
  Absolute Beginners / International Users (§4; full treatment in
  [product_vision.md](product_vision.md) §5.1/§5.7), including first-language
  support and low-end-device/limited-data considerations.
- **Content-rights risk (old R1)** — retained and strengthened as R1 (§12):
  original or properly licensed content only, now also covering exam and
  media content.
- **Dependency risk (old R2/R3)** — retained as R2/R3 (§12): `pubspec.yaml`
  still declares 13 third-party packages, none imported by the current
  counter-demo `lib/main.dart`, some unpinned.
- **App-identity debt (old R7)** — retained as R7 (§12): package name
  `learn_english1`, template application ID/labels, debug release signing.
- **CEFR outcome mapping** — [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md)
  remains the curriculum authority (Pre-A1–C2 outcomes); v1.0 changes only
  how Pre-A1 is positioned (§5.2).
- **Short lessons, immediate-feedback quizzes, visible progress, mastery
  threshold concept** — retained inside the learning system
  ([learning_system.md](learning_system.md)).

### 1.4 Current repository state (baseline `31ce6a3`)

- `lib/main.dart` is the default Flutter counter demo; no learning feature,
  account, backend client, or monetization code exists yet.
- `pubspec.yaml` package name is `learn_english1` with 13 unused third-party
  dependencies (see R2/R3).
- No Django backend, PostgreSQL schema, or CMS exists in this repo yet; the
  backend is to be built per [technical_requirements.md](technical_requirements.md).
- Therefore Phase 1 (§9) is a build-from-scratch programme, not an
  enhancement of existing features. Estimates must not assume reusable app code.

## 2. Executive summary

Learn English v1.0 is a premium, CEFR-aligned English-learning platform for
international users: a Flutter Android/iOS app (Material 3) backed by Django
REST Framework, PostgreSQL, and a Django Admin CMS. Learners create an
account, take a placement diagnostic, set a goal, and follow a structured
path across **15 categories** and **CEFR A1–C2** (Pre-A1 as a foundation
track into A1), with short lessons, audio, exercises, spaced review, and
gamification designed for measurable learning gain.

The business model has three tiers — **Free** (ad-supported on permitted
surfaces), **Premium** (subscription), and **One-Time Purchase packs** — with
one absolute rule: **the HomeScreen never displays advertisements**
(BR-ADS-01). Priorities are content quality, learning effectiveness, and
retention, in that order; monetization must fund, not undermine, those
priorities. Delivery is phased: Phase 1 proves the core learning loop and
monetization plumbing, Phase 2 completes catalogue depth (incl. IELTS/TOEFL),
Phase 3 adds advanced and teacher/classroom scale (§9).

## 3. Goals and non-goals

### 3.1 Goals

| ID | Goal | Measured by (§14) |
|---|---|---|
| G1 | A new user can register, complete placement, and finish a first lesson in their first session. | Activation |
| G2 | Learners make measurable progress against CEFR outcomes, not just XP. | Learning gain, lesson completion |
| G3 | Learners return habitually: daily goals, streaks, spaced review, visible path. | D1/D7/D30 retention, review adherence |
| G4 | Content is original/licensed, CEFR-tagged, and editorially reviewed before publishing. | Content-quality metrics, R1 controls |
| G5 | Premium Material 3 experience on Android and iOS, reliable on varied devices/networks. | Crash-free rate, store ratings (TBD targets) |
| G6 | Sustainable revenue from Premium, One-Time Purchase packs, and permitted-surface AdMob ads — with zero HomeScreen ads. | Conversion, revenue quality, BR-ADS-01 audits |
| G7 | Teachers/content team can author, review, and publish via Django Admin without app releases. | Publishing lead time, % content CMS-managed |

### 3.2 Non-goals (all phases unless a later PRD version adds them)

| ID | Non-goal | Rationale |
|---|---|---|
| NG1 | Live 1-to-1 classes / tutoring marketplace | Different business; content platform first |
| NG2 | Guaranteeing CEFR certification or IELTS/TOEFL scores/bands | Dishonest and non-compliant claim (vision PP-07) |
| NG3 | Reproducing copyrighted course, exam, dictionary, news, or media content | Legal risk R1; original/licensed only |
| NG4 | Advertisements on the HomeScreen, for any tier, in any release | BR-ADS-01 trust rule |
| NG5 | Open social network / public user-generated content feeds | Moderation and child-safety burden (R12) |
| NG6 | Desktop/web learner apps in Phase 1–2 | Mobile-first; revisit in Phase 3 (§10) |
| NG7 | Offline-first as the primary architecture (v0.1 position) | Superseded (S4); any offline caching is a scoped feature, not the architecture |

## 4. Target users (summary)

Full segment definitions — needs, goals, pain points, success — are in
[product_vision.md](product_vision.md) §5. Summary:

| # | Segment | CEFR focus | Primary categories | Tier expectation (assumption) |
|---|---|---|---|---|
| 1 | Absolute Beginners (incl. Burmese beginner segment) | Pre-A1 track → A1 | 1, 2, 3, 6, 10 | Free first; Premium later |
| 2 | General English Learners | A1–B1 | 1–8, 14 | Free → Premium |
| 3 | Intermediate and Advanced Learners | B2–C2 | 4, 5, 7, 8, 11, 14, 15 | Premium |
| 4 | IELTS / TOEFL Candidates | B1–C1 | 12, 13 (+ 4, 5, 7, 8) | Premium and/or One-Time Purchase exam pack |
| 5 | Teachers | All (assigning) | All 15 | TBD (teacher offering, Phase 2–3) |
| 6 | Professionals | A2–C1 | 9 (+ 1, 5, 8) | Premium / business pack |
| 7 | International Users | All | All 15 | Mixed; regional pricing TBD |

## 5. Product overview

### 5.1 The 15 categories

Exactly these categories structure the catalogue, navigation, content
tagging, and packs. Renaming/merging/splitting a category requires a PRD
change, because content, entitlements, and analytics key off this list.

| # | Category | # | Category |
|---|---|---|---|
| 1 | Everyday Communication | 9 | Business & Professional English |
| 2 | Vocabulary Builder | 10 | Travel & Survival English |
| 3 | Grammar Foundations | 11 | Academic English |
| 4 | Listening Comprehension | 12 | IELTS Preparation |
| 5 | Speaking Fluency | 13 | TOEFL Preparation |
| 6 | Pronunciation Lab | 14 | Idioms, Phrasal Verbs & Natural Expressions |
| 7 | Reading Comprehension | 15 | Culture, News & Media English |
| 8 | Writing Workshop | | |

### 5.2 CEFR levels and the Pre-A1 decision

- Marketed levels: **A1, A2, B1, B2, C1, C2**, aligned to outcomes in
  [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md). App levels are course
  stages aligned to CEFR descriptors, not certified CEFR results.
- **Pre-A1 is retained as a foundation/onboarding track feeding into A1.**
  It is not marketed as a separate CEFR level and is not a purchasable level.
- Every lesson/exercise is tagged with category + level + CEFR outcome ID(s)
  so coverage and learning gain can be audited.

### 5.3 Platform and stack summary

| Layer | Day 1 decision |
|---|---|
| Mobile app | Flutter, Android + iOS, premium Material 3 UI |
| Backend API | Django REST Framework |
| Database | PostgreSQL |
| Content CMS | Django Admin (authoring, review, publishing workflow) |
| Development backend | `127.0.0.1:8000` (local only; production hosting TBD, Q8) |
| Advertising | AdMob, permitted surfaces only, never HomeScreen (BR-ADS-01) |
| Purchases | Platform in-app purchase for Premium subscriptions and One-Time Purchase packs (store mechanics in [monetization.md](monetization.md)) |

Architecture, environments, security, and non-functional requirements:
[technical_requirements.md](technical_requirements.md) and [SRS.md](SRS.md).

## 6. Core features (summary)

Authoritative catalogue: [feature_list.md](feature_list.md). Behavioural
detail: [SRS.md](SRS.md), [learning_system.md](learning_system.md),
[application_pages.md](application_pages.md). Summary of the core loop:

| ID | Feature area | Summary | Phase |
|---|---|---|---|
| F-01 | Accounts & profile | Register/sign in, profile, goal + first-language selection, cross-device progress/entitlements | 1 |
| F-02 | Placement & path | Diagnostic recommending CEFR stage/path; learner can override | 1 |
| F-03 | HomeScreen | Daily goal, continue learning, streak/XP, category entry points; **no ads ever** (§7) | 1 |
| F-04 | Lessons & exercises | Short single-outcome lessons, audio, varied exercise types, immediate feedback with explanations | 1 |
| F-05 | Vocabulary & spaced review | Vocabulary Builder + review queue driven by errors and intervals | 1 (basic), 2 (mature) |
| F-06 | Gamification | XP, streaks, levels, achievements tied to completion/mastery/review | 1 (core), 2–3 (leagues/social) |
| F-07 | Listening / Speaking / Pronunciation | Listening Comprehension, Speaking Fluency, Pronunciation Lab with recording/feedback depth by phase | 1–2 |
| F-08 | Reading / Writing | Reading Comprehension, Writing Workshop with rubric-based feedback by phase | 1–2 |
| F-09 | Exam preparation | IELTS Preparation and TOEFL Preparation: format practice, timed tasks, criteria guidance; original content only | 2 (foundations may start Phase 1) |
| F-10 | Progress & learning gain | CEFR-stage progress, outcome mastery, level re-checks, history | 1 |
| F-11 | Monetization | Free/Premium/One-Time Purchase entitlements, paywalls, restore purchases, AdMob on permitted surfaces | 1 |
| F-12 | Content CMS | Django Admin authoring/review/publish workflow with CEFR/category tagging | 1 |
| F-13 | Notifications | Opt-in reminders for goals/review; frequency-capped, no dark patterns | 1–2 |
| F-14 | Teacher tools | Assignment and learner-progress views; classroom management later | 2–3 |
| F-15 | Settings, privacy, support | Account/data controls, consent, help, legal pages | 1 |

## 7. HomeScreen and the no-ads rule

The canonical page name is **HomeScreen** (inventory:
[application_pages.md](application_pages.md)). It is the signed-in landing
surface: greeting/goal, today's progress, continue-learning, streak/XP,
review due, and entry points to the 15 categories and the learner's path.

> **BR-ADS-01 (business rule, non-negotiable): The HomeScreen must NEVER
> display advertisements.** This applies to every user tier (including Free),
> every ad format (banner, interstitial, rewarded, native, sponsored content),
> every platform (Android and iOS), and every release. No experiment,
> remote-config flag, or monetization change may override BR-ADS-01 without
> a PRD version change approved by the owner. Sponsored/paid placements that
> function as advertising count as advertisements for this rule.

Supporting rules (detail in [monetization.md](monetization.md)):

| ID | Rule |
|---|---|
| BR-ADS-02 | Ads may appear only on surfaces explicitly listed as permitted in [monetization.md](monetization.md); unlisted surfaces are ad-free by default. |
| BR-ADS-03 | Premium subscribers see no ads anywhere; One-Time Purchase pack ownership does not by itself remove ads outside the pack unless [monetization.md](monetization.md) states otherwise (TBD, Q6). |
| BR-ADS-04 | Ads must never interrupt an active lesson/exercise or exam-timed task. |
| BR-ADS-05 | Ad loading failure must never block learning content or degrade the HomeScreen. |

## 8. Monetization (summary)

Authoritative rules, surfaces, entitlements, and store mechanics:
[monetization.md](monetization.md). Summary only; **all prices TBD**.

| Tier | Access (summary) | Ads | Price |
|---|---|---|---|
| Free | Core path in selected categories/levels, daily goals, core gamification, limited review (exact limits TBD) | AdMob on permitted surfaces only; **never HomeScreen** | Free |
| Premium (subscription) | Full catalogue access per plan terms, all 15 categories, unlimited review, advanced feedback, ad-free everywhere | None | TBD (periods/regional pricing TBD) |
| One-Time Purchase packs | Permanent access to a defined pack (e.g. IELTS pack, Business pack; catalogue TBD) | Per BR-ADS-03 / Q6 | TBD per pack |

Principles: Free must teach real English and prove value before any paywall
(vision PP-06); paywalls state price, period, renewal, and cancellation
plainly; no dark patterns; refunds/restore handled per store policy.

## 9. Phased scope

### 9.1 Phase 1 — MVP (prove the core loop)

**In scope:**

- Flutter Android + iOS app, premium Material 3 UI, replacing the counter demo.
- Accounts (register/sign in/profile), placement diagnostic, goal selection.
- HomeScreen per §7, including BR-ADS-01 enforcement and audit.
- Django REST Framework + PostgreSQL backend; Django Admin CMS with
  author/review/publish workflow; dev backend `127.0.0.1:8000`.
- Pre-A1 foundation track + A1–A2 core content across an initial category
  subset (exact subset/content volume TBD, Q3) with audio, exercises,
  immediate feedback, mastery tracking.
- Vocabulary review (basic spaced repetition), core gamification
  (XP/streaks/levels/achievements), progress/learning-gain views.
- Monetization plumbing: Free/Premium/One-Time Purchase entitlements,
  paywall, restore purchases, AdMob on permitted surfaces only.
- Analytics/crash reporting with consent, privacy/legal pages, account/data
  controls, opt-in notifications (basic).
- App-identity resolution (R7) and dependency clean-up (R2/R3) sufficient
  for store submission.

**Out of scope for Phase 1:** B1–C2 catalogue depth; full IELTS/TOEFL
programmes; advanced speaking/writing feedback; teacher/classroom tools;
leagues/social; web/desktop apps; live classes; kids offering.

### 9.2 Phase 2 — Depth

- B1–B2 breadth across all 15 categories; IELTS/TOEFL preparation depth
  (timed, format-faithful, original practice; rubric feedback).
- Mature spaced repetition; speaking/pronunciation and writing feedback depth.
- Additional first languages (order TBD, Q4); teacher assignment/progress basics.
- Monetization optimisation within BR-ADS-01–05 (pack catalogue expansion,
  trials if adopted — TBD).

### 9.3 Phase 3 — Scale

- C1–C2 depth; Academic/Business specialisations; Culture, News & Media
  English at scale with licensed/original material only.
- Classroom/teacher management; leagues/social learning with moderation and
  child-safety controls; institutional offerings as justified.
- Additional platforms (web/tablet optimisations) only on evidence.

### 9.4 Scope-change control

Moving an item between phases, adding a category/level, or changing any
BR-ADS rule requires a PRD version increment with a §1-style change record.
Scope creep (old R4) remains a named risk (R4, §12).

## 10. Future expansion (beyond Phase 3, directional)

- Adaptive personalisation driven by measured learning gain, not engagement alone.
- Partnerships (schools, employers, exam-prep providers) without compromising
  content rights or honest-claims rules.
- API/integrations for institutional customers; additional languages of
  instruction and UI localization.
- Any expansion must re-validate: content rights (R1), child safety/privacy
  (R12), store/ad policy (R10/R11), and BR-ADS-01.

## 11. Assumptions

| ID | Assumption | Validation | If false |
|---|---|---|---|
| A1 | International learners will create accounts for progress/Premium value. | Phase 1 funnel analytics; guest-mode decision Q1. | Add guest/trial entry; rework onboarding. |
| A2 | Original/licensed content can be produced at required quality/pace for 15 categories, A1–C2 (phased). | Content plan, author capacity, unit cost before Phase 2 commitments. | Narrow catalogue; delay levels/categories; raise prices (TBD). |
| A3 | Free + permitted-surface ads + Premium + One-Time Purchase packs fund content/operations. | Pricing research, conversion/ad-yield measurement; prices TBD until then. | Rebalance tiers/limits; seek partnerships/funding. |
| A4 | Burmese beginner segment is a strong early cohort within the international product. | Cohort activation/retention/gain by first language. | Reorder localization priorities (Q4). |
| A5 | Django Admin is sufficient as the Phase 1 CMS for author/review/publish. | Content-team trial during Phase 1 build. | Build custom CMS/admin extensions; schedule impact. |
| A6 | One Flutter codebase serves Android + iOS at premium quality without platform forks. | Phase 1 device/QA matrix, crash-free by platform. | Platform-specific work; release cadence split. |
| A7 | Learners value CEFR-mapped progress and learning-gain evidence over pure game mechanics. | Retention/gain correlation; user research. | Rebalance gamification vs. assessment. |
| A8 | Store billing + AdMob are available/compliant in launch regions. | Store/ad policy review per region (R10/R11). | Region gating; alternative payment approach where lawful. |

## 12. Risks

Old v0.1 IDs R1–R9 are retained where still valid (adapted); R10–R15 are new
for the Day 1 monetized, account-based, international product.

| ID | Risk | L / I | Mitigation |
|---|---|---|---|
| R1 | **Content rights:** lesson/exam/media text or audio copied from published courses (e.g. Interchange), official/commercial IELTS/TOEFL material, dictionaries, or news without permission. | M / H | Original-or-licensed policy; rights record per content item in CMS; editorial/legal review before publish; no example content beyond generic/original/minimal. |
| R2 | **Unused dependencies:** `pubspec.yaml` lists 13 third-party packages (audioplayers, get, provider, dio, cached_network_image, workmanager, permission_handler, flutter_secure_storage, etc.), none imported in `lib/` — bloat, conflicts, slower builds, store-review surface. | H (present) / M | Audit in Phase 1: keep only adopted packages (one state-management approach), remove the rest before store submission. |
| R3 | **Unpinned versions:** e.g. `cached_network_image` and `permission_handler` unversioned, `flutter_secure_storage: any` — future resolves may break builds. | M / M | Pin every adopted dependency; keep `pubspec.lock` committed; upgrade deliberately with tests. |
| R4 | **Scope creep:** 15 categories × A1–C2 × 7 segments invites building everything at once. | H / H | Phased scope (§9) + scope-change control (§9.4); Phase 1 proves the loop first. |
| R5 | **Content production bottleneck:** quality content + audio takes longer than app code. | H / H | Content workstream in parallel from Day 1; CMS workflow (F-12); phased catalogue; TTS only where quality/rights allow (TBD). |
| R6 | **Script/rendering:** Burmese (and future first-language) text rendering/font issues on some devices. | M / M | Real-device testing incl. low-end Android; bundle suitable fonts if needed. |
| R7 | **App-identity/signing debt:** package `learn_english1`, template application ID (`com.example.learn_english1`), template labels/title, debug release signing. Changing ID after launch means a different app for users. | H (present) / H | Decide final name/IDs/signing before any public release or store listing (Q7); treat as Phase 1 gate. |
| R8 | **Retention:** learners try one lesson and do not return. | M / H | Gamification tied to learning (vision PP-02), daily goals, spaced review, D1/D7/D30 measurement (§14). |
| R9 | **Single-maintainer bus factor:** only the owner can build/release/operate today. | M / M | Document build/release/operations in-repo; CMS reduces content dependency on developers. |
| R10 | **Payments/store policy:** subscription/pack billing, trials, refunds, price presentation, or regional rules breach Apple/Google policy; entitlement bugs lock out paying users. | M / H | Follow [monetization.md](monetization.md); store-policy review; entitlement tests incl. restore/refund/expiry; prices TBD until approved. |
| R11 | **Ads policy & trust:** AdMob policy breach, inappropriate ads, accidental HomeScreen ad (BR-ADS-01 breach), or ad load harming learning/retention. | M / H | Permitted-surface allowlist (BR-ADS-02); automated + manual HomeScreen ad audits; ad-category controls; frequency caps (TBD values). |
| R12 | **Child safety & privacy:** accounts, analytics, ads, and notifications create consent, data-protection, and age-appropriate-design obligations across regions; minors may use the app. | M / H | Minimum-age/consent model decided before launch (Q5); data minimisation; regional privacy review; no open UGC/social in early phases (NG5). |
| R13 | **Exam-content accuracy:** IELTS/TOEFL practice that misrepresents format, criteria, or difficulty harms candidates and trust; score guarantees would compound it. | M / H | Exam-specialist review; format/criteria source-checking without copying material; honest-claims rule (NG2); learner outcome tracking. |
| R14 | **Content production scale/economics:** A1–C2 × 15 categories quality content costs more than revenue supports (see A2/A3). | M / H | Phased catalogue; per-category/level unit economics; reuse across categories where pedagogically sound; pack pricing TBD from evidence. |
| R15 | **Backend/operations:** account, entitlement, or content service outage; data loss; security breach. Dev backend `127.0.0.1:8000` must never be mistaken for production. | M / H | Production hosting/backup/security per [technical_requirements.md](technical_requirements.md) (Q8); environment separation; incident process before launch. |

## 13. Open questions / decisions needed

| ID | Question | Needed before |
|---|---|---|
| Q1 | Guest mode before account creation, or account required at first launch? Social sign-in providers? | Phase 1 onboarding build |
| Q2 | Premium price/periods, pack catalogue/prices, regional pricing, trials — all currently TBD. Who approves final prices? | Paywall build; store submission |
| Q3 | Phase 1 category subset and content volume per category/level (lessons, audio minutes, exercise counts)? | Content production start |
| Q4 | First-language order beyond Burmese; CEFR stage at which first-language support fades to English-only? | Content authoring templates |
| Q5 | Minimum age, parental-consent and child-safety model, analytics/ads consent by region? | Public launch (R12 gate) |
| Q6 | Do One-Time Purchase packs remove ads (globally, in-pack, or not at all)? Free-tier limits exactly? | Monetization build ([monetization.md](monetization.md)) |
| Q7 | Final app name, package/application IDs (Android/iOS), signing owners, store accounts? | Any public release (R7 gate) |
| Q8 | Production hosting for Django/PostgreSQL, domains, backups, monitoring, on-call? | Closed beta with real accounts |
| Q9 | Speaking/writing feedback approach per phase (automated, model answers, human review) and in-app honesty wording? | Phase 2 feature build |
| Q10 | Teacher offering: assignment/progress only or classroom management; pricing (TBD)? | Phase 2–3 scoping |
| Q11 | Numeric targets for §14 metrics and north-star confirmation (vision §10)? | Phase 1 launch readiness |
| Q12 | Offline caching scope (downloaded lessons/packs) given S4/NG7? | Phase 1–2 architecture |

## 14. Success metrics

Definitions are fixed here and in [product_vision.md](product_vision.md) §10;
numeric targets are TBD pending Q11 and baseline measurement. No metric may
be optimised by violating BR-ADS-01 or honest-claims rules.

| Metric | Definition | Phase gate use |
|---|---|---|
| Activation | % new accounts completing placement + first lesson within 24 h | Phase 1 launch health |
| D1 / D7 / D30 retention | % activated users active on day 1 / 7 / 30 | Retention priority; phase progression |
| Lesson completion | % started lessons completed; % at mastery threshold | Content/difficulty calibration |
| Learning gain | Entry vs. re-test improvement on CEFR outcome checks (unseen items) | Core effectiveness proof (G2) |
| Review adherence | % due spaced-review items done within 48 h | Habit + memory predictor |
| Conversion | Free → Premium / One-Time Purchase rate; trial-to-paid if trials adopted (TBD) | Business sustainability (G6) |
| Revenue quality | Subscription churn, refund rate, ad revenue per Free active user (never HomeScreen) | Trust-compatible monetization |
| Crash-free rate | % sessions/users crash-free, per platform, per release | Release gate (G5) |
| Content quality | % published items CEFR-tagged + editorially approved; error reports / 1,000 completions | Priority-1 control (G4) |
| BR-ADS-01 compliance | HomeScreen ad impressions (target: exactly 0) via audit/analytics | Absolute gate, every release |

## 15. Acceptance criteria

### 15.1 Product acceptance (Phase 1, summary — detail in SRS/feature docs)

- [ ] AC-01: New user can register, complete placement, reach HomeScreen, and
      complete a first lesson with feedback in one session (G1).
- [ ] AC-02: **HomeScreen displays no advertisements** — verified on Android
      and iOS, Free and Premium accounts, fresh install and upgrade, online
      and offline, including banner/interstitial/rewarded/native/sponsored
      formats (BR-ADS-01). Any HomeScreen ad impression fails acceptance.
- [ ] AC-03: Ads appear only on [monetization.md](monetization.md) permitted
      surfaces, never interrupt lessons/timed tasks, and never block content
      on load failure (BR-ADS-02/04/05); Premium sees no ads anywhere.
- [ ] AC-04: Free, Premium, and One-Time Purchase entitlements grant/deny
      access correctly, including purchase, restore, expiry, and refund paths.
- [ ] AC-05: Lessons/exercises are tagged by category (of the 15), CEFR level,
      and outcome ID; progress, mastery, XP/streaks, and review queue persist
      server-side and sync across devices for the same account.
- [ ] AC-06: Content can be authored, reviewed, and published via Django Admin
      CMS and appears in-app without an app release; unpublished content is
      never visible to learners.
- [ ] AC-07: Pre-A1 foundation track feeds into A1 and is nowhere marketed or
      sold as a separate CEFR level (§5.2).
- [ ] AC-08: No published content reproduces copyrighted course/exam/media
      material; every item has a rights record (R1). No score/band/CEFR
      certification guarantee appears anywhere in-app or in store listings (NG2).
- [ ] AC-09: Privacy/consent, account/data controls, and age model per Q5 are
      implemented and reviewed before public launch (R12).
- [ ] AC-10: App identity/signing resolved (R7/Q7), unused/unpinned
      dependencies resolved (R2/R3), crash-free and performance gates met on
      the agreed device matrix (targets TBD, Q11).

### 15.2 Acceptance criteria for this document deliverable

- [x] Repo/status inspected before writing (baseline `31ce6a3` recorded above).
- [x] Draft v0.1 revised into v1.0 Day 1 PRD with explicit supersession
      record (§1.2) and retained material (§1.3).
- [x] HomeScreen no-ads rule stated as BR-ADS-01 (§7) with acceptance
      criterion AC-02 (§15.1).
- [x] Sibling documents cross-linked with relative links (§Companion documents).
- [x] Only documentation written; no app code, dependencies, or config changed,
      and nothing committed or pushed by this task.
