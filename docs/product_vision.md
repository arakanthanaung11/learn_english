# Learn English — Product Vision

| Field | Value |
|---|---|
| Status | v1.0 — Day 1 product vision, for owner review |
| Date | 2026-12-14 |
| Repository | `arakanthanaung11/learn_english` |
| Baseline inspected | `main` @ `31ce6a3`, clean working tree before this change |
| Companion documents | [PRD.md](PRD.md) · [SRS.md](SRS.md) · [feature_list.md](feature_list.md) · [application_pages.md](application_pages.md) · [learning_system.md](learning_system.md) · [monetization.md](monetization.md) · [technical_requirements.md](technical_requirements.md) · [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) |

> **How to read this document:** This is the long-term "why and for whom"
> document. It does not specify screens, APIs, or release scope — see
> [PRD.md](PRD.md) for scope and acceptance criteria, [SRS.md](SRS.md) for
> functional requirements, and [technical_requirements.md](technical_requirements.md)
> for the technical design. Anything marked **Assumption** or **TBD** is a
> working hypothesis, not a validated fact. Prices are **TBD / assumptions
> only** wherever mentioned; no price in this document is a committed price.

---

## 1. Vision

**Anyone, anywhere, can build real English ability — from their first words
to confident academic and professional use — through a beautifully crafted,
structured, and motivating learning experience on their phone.**

The product is a complete English-learning platform aligned to CEFR levels
A1–C2 (with a Pre-A1 foundation/onboarding track feeding into A1; see §7.3),
organised into 15 learning categories, delivered as a premium Material 3
Flutter app for Android and iOS, backed by a Django REST Framework service
with PostgreSQL and a Django Admin CMS for content operations. It serves
international users with accounts, gamification, and a sustainable business
model (Free tier, Premium subscription, and One-Time Purchase packs; see §9).

## 2. Mission

To make high-quality, CEFR-aligned English learning accessible and effective
for learners at every level by:

1. **Teaching what matters** — original, expert-reviewed content mapped to
   CEFR can-do outcomes (see [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md)),
   across listening, speaking, reading, writing, vocabulary, grammar, and
   pronunciation.
2. **Making progress visible and motivating** — clear learning paths,
   immediate feedback, and gamification (streaks, XP, achievements, levels)
   that reward consistency without distorting learning.
3. **Respecting the learner** — a premium, trustworthy experience in which
   the HomeScreen never displays advertisements, monetization is transparent,
   and free users still get a genuinely useful product.
4. **Serving learners globally** — international users, multiple first
   languages over time, and content for general, professional, academic, and
   exam (IELTS/TOEFL) goals.

## 3. The problem

English learners worldwide face a fragmented, low-trust learning landscape:

| # | Problem | Who feels it most |
|---|---|---|
| P1 | Materials are scattered across PDFs, videos, and social posts with no structured path or progress tracking. | Beginners, general learners |
| P2 | Explanations are often only in English, so true beginners cannot follow them; support in the learner's first language (e.g. Burmese) is rare or poor quality. | Absolute beginners, incl. the Burmese beginner segment (§5.1) |
| P3 | Free apps are frequently ad-heavy, gamified without pedagogy, or capped so aggressively that real progress requires paying before value is proven. | All free-tier learners |
| P4 | Learners plateau at intermediate level: plenty of beginner content exists, but structured B1–C2, academic, professional, and exam content with feedback is scarce or expensive. | Intermediate/advanced learners, professionals, IELTS/TOEFL candidates |
| P5 | Speaking and pronunciation practice is hard to get without a teacher or partner, and feedback is inconsistent. | General learners, professionals, exam candidates |
| P6 | Teachers lack a structured, level-mapped content library they can assign and track against. | Teachers |
| P7 | Learners cannot tell whether they are actually improving — scores are vanity metrics, not measured learning gain against CEFR outcomes. | All learners |

There is currently no product in this repository that addresses this: as of
the baseline commit, `lib/` contains only the default Flutter counter demo
and no English-learning feature exists yet. This document and its companions
define the product to be built from that starting point.

## 4. Value proposition

**For learners:** one premium app that takes you from first words to C2 —
a clear CEFR path across 15 categories, original high-quality lessons with
audio and feedback, gamification that keeps you coming back, and progress you
can trust. Start free; upgrade to Premium or buy a One-Time Purchase pack
only when the value is clear. Your HomeScreen is always ad-free.

**For teachers:** a CEFR-mapped content library (see
[CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md)) that can be assigned by
level and category, with learner progress visible against defined outcomes.

**For the business:** a sustainable freemium model — AdMob advertising on
permitted surfaces (never the HomeScreen), Premium subscriptions, and
One-Time Purchase packs — funding continuous content production, which is
the product's core asset.

### 4.1 The 15 learning categories

The catalogue is organised into exactly these 15 categories. Every lesson,
exercise, and pack belongs to one primary category and one CEFR level
(A1–C2, or the Pre-A1 foundation track).

| # | Category | Primary outcome |
|---|---|---|
| 1 | Everyday Communication | Handle daily conversations and transactions |
| 2 | Vocabulary Builder | Grow usable vocabulary with spaced review |
| 3 | Grammar Foundations | Use grammatical patterns accurately |
| 4 | Listening Comprehension | Understand spoken English at increasing speed/complexity |
| 5 | Speaking Fluency | Speak at length, spontaneously and coherently |
| 6 | Pronunciation Lab | Be understood clearly; master sounds, stress, intonation |
| 7 | Reading Comprehension | Understand texts from notices to academic articles |
| 8 | Writing Workshop | Write from messages to structured essays/reports |
| 9 | Business & Professional English | Communicate effectively at work |
| 10 | Travel & Survival English | Travel independently and handle problems abroad |
| 11 | Academic English | Study, research, and present in English |
| 12 | IELTS Preparation | Prepare for IELTS task types and band criteria |
| 13 | TOEFL Preparation | Prepare for TOEFL task types and scoring criteria |
| 14 | Idioms, Phrasal Verbs & Natural Expressions | Sound natural and understand informal English |
| 15 | Culture, News & Media English | Understand English in real cultural/media contexts |

Detailed feature and content definitions per category live in
[feature_list.md](feature_list.md) and [learning_system.md](learning_system.md).
All example content in the product is original or properly licensed; no
copyrighted course, exam, or media content is reproduced (see PRD risk R1).

## 5. Target users

Seven segments. The Burmese-speaking beginner from the original Draft v0.1
PRD is retained as an important early segment within §5.1/§5.7, not as the
whole market: the Day 1 product is international, account-based, and
monetized (see the supersession record in [PRD.md](PRD.md)).

### 5.1 Absolute Beginners

- **Who:** Little or no English (Pre-A1 foundation track into A1). Includes
  the original Burmese beginner persona: Burmese first language, possibly a
  low-to-mid-range Android phone, limited/intermittent data, studying in
  10–20 minute gaps. Equivalent beginners in other first languages are in
  scope as localization expands.
- **Needs:** First-language support for instructions/meanings where available;
  very short lessons; audio for every phrase; encouragement, not intimidation.
- **Goals:** Greet people, introduce themselves, handle numbers, shopping,
  directions, and daily routine basics.
- **Pain points:** English-only explanations (P2); sign-up/paywalls before any
  value; lessons that are too long; fear of speaking.
- **Success:** Completes a first lesson in one sitting, hears and repeats
  correct pronunciation, returns the next day, and graduates from the Pre-A1
  foundation track into A1.

### 5.2 General English Learners

- **Who:** A1–B1 learners improving overall English for life, travel, and work.
- **Needs:** A clear "what next" path across the 15 categories; balanced
  skills practice; review that fights forgetting.
- **Goals:** Independent everyday communication (B1): travel, work basics,
  opinions, narration.
- **Pain points:** Scattered materials (P1); not knowing their level or next
  step; vocabulary forgetting; no speaking feedback (P5).
- **Success:** Steady weekly progress, visible CEFR-stage advancement, and
  measurable learning gain on level checks (see §10).

### 5.3 Intermediate and Advanced Learners

- **Who:** B2–C2 learners who already function in English and want precision,
  range, and nuance.
- **Needs:** Demanding content (abstract topics, register, idiom, academic/
  professional discourse), detailed feedback, and authentic-style material
  that is original or licensed.
- **Goals:** Fluent, flexible, precise English for study, career, or migration.
- **Pain points:** Beginner-heavy catalogues (P4); content that is too easy;
  no credible way to verify C1/C2 progress (P7).
- **Success:** Completes B2–C2 paths, improves on advanced writing/speaking
  rubrics, and can evidence progress for employers/institutions.

### 5.4 IELTS / TOEFL Candidates

- **Who:** Learners preparing for IELTS or TOEFL for study, work, or migration,
  typically B1–C1, often with a deadline and target score/band.
- **Needs:** Exam-format practice for all four skills, timed tasks, scoring
  criteria explained in plain language, and a study plan to test day.
- **Goals:** Reach a target band/score by a fixed date.
- **Pain points:** Expensive prep courses; inaccurate or copied practice
  material; no feedback on writing/speaking; anxiety about readiness.
- **Success:** Completes mock-style practice under timed conditions, improves
  rubric scores over time, and sits the real exam prepared. The product must
  never guarantee a band/score, and exam content must be original — not
  reproduced from official or commercial exam materials (PRD risks R1, R13).

### 5.5 Teachers

- **Who:** English teachers, tutors, and content curators, including the
  project owner acting as content lead via the Django Admin CMS.
- **Needs:** CEFR-mapped, category-organised content they can assign; learner
  progress by outcome; a CMS workflow to author, review, and publish content
  without app releases.
- **Goals:** Better learner outcomes with less preparation time; consistent
  level placement.
- **Pain points:** Preparing level-appropriate material from scratch (P6);
  tracking many learners manually; content quality/rights uncertainty.
- **Success:** Assigns a level/category path in minutes and sees completion
  and mastery per learner. (Full classroom management is a later phase; see
  §11 and PRD Phase 3.)

### 5.6 Professionals

- **Who:** Working adults who need English for meetings, email, presentations,
  customers, or career advancement (mainly Category 9, plus 1/5/8).
- **Needs:** Practical, scenario-based content; short sessions that fit a
  working day; formal/informal register guidance.
- **Goals:** Confident workplace communication and career mobility.
- **Pain points:** No time for classes; generic content that does not match
  their job; forgetting vocabulary between sessions.
- **Success:** Handles real workplace scenarios (meetings, calls, writing)
  with measurably improved fluency and accuracy.

### 5.7 International Users

- **Who:** Learners in any country/first language using the Android/iOS apps
  with an account; includes the Burmese beginner segment as an early,
  well-understood cohort within a global audience.
- **Needs:** Reliable accounts and cross-device progress; pricing/payment and
  advertising appropriate to their region; localization that expands over
  time; performance on varied devices/networks.
- **Goals:** The same CEFR progression as every other segment, in their
  context and currency (prices TBD per region; see §9).
- **Pain points:** Region-locked or poorly localized products; payment methods
  that do not work locally; privacy/consent experiences that ignore local law.
- **Success:** Activates, retains, and converts at rates comparable across
  regions, with support and content quality not dependent on geography.

## 6. Product principles

Priorities, in order: **content quality, learning effectiveness, retention.**
When principles conflict, the earlier principle wins unless the PRD states
otherwise.

| ID | Principle | What it means in practice |
|---|---|---|
| PP-01 | **Content quality first** | Original or properly licensed content only; every item mapped to a CEFR outcome ID; editorial review in the Django Admin CMS before publishing; no copied course/exam/media text or audio. |
| PP-02 | **Learning effectiveness over engagement theatre** | Gamification rewards real learning behaviours (completion, mastery, review). XP/streaks must never incentivise guessing, grinding trivial content, or avoiding hard skills. |
| PP-03 | **Retention through progress, not pressure** | Clear next steps, achievable daily goals, spaced review, and visible CEFR progress. No dark patterns, guilt mechanics, or manipulative notifications. |
| PP-04 | **Premium UX** | Material 3 design, fast and polished on Android and iOS, accessible (touch targets, text scaling, contrast), and respectful of low-end devices and limited data. |
| PP-05 | **Trust: no ads on the HomeScreen** | The HomeScreen must **never** display advertisements, for any user tier, in any release. Advertising, where used, is confined to permitted surfaces defined in [monetization.md](monetization.md) (PRD business rule BR-ADS-01). |
| PP-06 | **Free means useful; Premium means more** | The Free tier teaches real English and proves value. Premium and One-Time Purchase packs add depth, exam/professional content, and convenience — they do not ransom basic progress. |
| PP-07 | **Honest claims** | App levels are CEFR-aligned course stages, not certified CEFR results; exam preparation improves readiness but never guarantees a score/band. |
| PP-08 | **Privacy and safety by design** | Accounts collect the minimum necessary data; child safety, consent, and regional privacy law are designed in, not bolted on (PRD risks R11–R12). |

## 7. Differentiators

| # | Differentiator | Against the typical alternative |
|---|---|---|
| D1 | **Full CEFR span A1–C2 in one product**, with a Pre-A1 foundation track, mapped outcome-by-outcome in [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md). | Beginner-only apps that learners outgrow; exam-only apps with no foundation. |
| D2 | **15-category catalogue** spanning everyday, skills, professional, academic, exam, and culture content under one progress system. | Single-skill or single-topic apps requiring multiple subscriptions. |
| D3 | **Ad-free HomeScreen, always** (PP-05 / BR-ADS-01), with restrained advertising elsewhere for Free users and none for Premium. | Ad-heavy free apps where the home experience is an ad surface. |
| D4 | **Content quality system:** original/licensed content, CEFR outcome tagging, CMS editorial workflow, and measured learning gain — not volume for its own sake. | Scraped, copied, or unreviewed content of uncertain rights and accuracy. |
| D5 | **Premium Material 3 experience** on Android and iOS with accounts and cross-device progress. | Dated, single-platform, or account-less apps that lose learner progress. |
| D6 | **Flexible monetization:** Free, Premium subscription, or One-Time Purchase packs for learners who prefer owning a pack (e.g. an exam pack) over subscribing. | Subscription-only models that exclude price-sensitive or short-horizon learners. |
| D7 | **First-language support where it matters most** (starting with Burmese beginners), fading as learners advance — exact fade-out point TBD (see §12). | English-only explanations that exclude true beginners. |

### 7.1 What we will not do

- Reproduce copyrighted course, exam, dictionary, news, or media content.
- Guarantee CEFR certification, IELTS bands, or TOEFL scores.
- Put advertisements on the HomeScreen, or use dark-pattern monetization.
- Ship gamification that rewards activity over learning (PP-02).

### 7.2 Platform and stack (summary)

Flutter (Android + iOS), premium Material 3 UI; Django REST Framework
backend; PostgreSQL database; Django Admin as the content CMS; development
backend at `127.0.0.1:8000`. Detail lives in
[technical_requirements.md](technical_requirements.md) and [SRS.md](SRS.md);
this vision does not duplicate it.

### 7.3 Pre-A1 decision

Pre-A1 is **retained as a foundation/onboarding track feeding into A1**. It
is not marketed as a separate CEFR level, does not appear as a purchasable
level, and its outcomes (see [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md)
§3.1) exist to get absolute beginners to A1 readiness.

## 8. Learning experience (vision level)

- **Placement:** a short diagnostic plus goal selection (general, work,
  travel, academic, IELTS, TOEFL) recommends a starting CEFR stage and path;
  learners can change path at any time. Placement is a course aid, not an exam.
- **Path:** the HomeScreen shows today's goal, continue-learning, streak/XP,
  and category entry points — and never advertisements (PP-05).
- **Lessons:** short, single-outcome lessons with audio, examples, and
  immediate-feedback exercises across all four skills over a unit.
- **Review:** spaced repetition of vocabulary and weak outcomes, driven by
  actual errors, not just elapsed time. Detail: [learning_system.md](learning_system.md).
- **Gamification:** XP, streaks, levels, achievements, and (later) leagues —
  always tied to completion/mastery/review (PP-02).
- **Feedback:** instant correction with explanations; writing/speaking
  feedback depth grows by phase (see §11), with honest limits stated in-app.

## 9. Business model summary

Full rules, surfaces, and entitlements: [monetization.md](monetization.md).
Summary only here. All prices are **TBD / assumptions only**.

| Tier | What the user gets | Revenue |
|---|---|---|
| **Free** | Core A1–B1 path across selected categories, daily goals, gamification, limited review; AdMob ads on permitted surfaces only — **never on the HomeScreen**. | Advertising (AdMob) |
| **Premium** (subscription) | Full A1–C2 catalogue access per plan terms, all 15 categories, unlimited review, advanced feedback features, no ads anywhere. | Recurring subscription (price/periods TBD) |
| **One-Time Purchase packs** | Permanent access to a defined pack (e.g. an IELTS pack, a Business English pack) without subscribing; exact pack catalogue TBD. | One-time in-app purchase (prices TBD) |

Business rules that bind every tier: BR-ADS-01 (no HomeScreen ads) and the
honest-claims principle (PP-07). Store policy, ad policy, refunds, trials,
regional pricing, and tax handling are specified in
[monetization.md](monetization.md) and tracked as PRD risks R10–R11.

## 10. Success metrics

Targets are **assumptions to be set after baseline measurement**; definitions
are fixed here so phases can be compared. Instrumentation/consent requirements
are in [SRS.md](SRS.md) / [technical_requirements.md](technical_requirements.md).

| Metric | Definition | Why it matters |
|---|---|---|
| Activation | % of new accounts completing placement + first lesson within 24 h of install. | Proves first-run value (PP-06). |
| D1 / D7 / D30 retention | % of activated users active on day 1 / 7 / 30 after activation. | Core retention priority; D7/D30 separate novelty from habit. |
| Lesson completion | % of started lessons completed; % completed at mastery (score threshold in [learning_system.md](learning_system.md)). | Content fit and difficulty calibration. |
| Learning gain | Improvement on CEFR-outcome level checks between entry and re-test (same outcome IDs, unseen items). | The product's reason to exist (PP-01/PP-02); guards against vanity XP. |
| Review adherence | % of due spaced-review items completed within 48 h. | Predicts retention of vocabulary/outcomes. |
| Conversion | % of Free active users converting to Premium or a One-Time Purchase pack; trial-to-paid rate if trials are offered (TBD). | Business sustainability without harming Free value. |
| Revenue quality | Subscription retention/churn, refund rate, ad revenue per Free active user (never from HomeScreen inventory). | Detects monetization that damages trust. |
| Crash-free rate | % of sessions/users crash-free per release, Android and iOS separately. | Premium UX floor (PP-04); release gate. |
| Content quality | % of published items with CEFR outcome tag + editorial approval; reported-error rate per 1,000 completions. | Operationalises PP-01. |

North-star candidate (to confirm, §12): **weekly learners making measurable
learning gain** — active learners who complete lessons/review *and* improve
on outcome checks. Engagement without gain does not count as success.

## 11. Long-term roadmap phases

Phases are directional; committed scope per phase is in [PRD.md](PRD.md) §8.

| Phase | Theme | Illustrative contents |
|---|---|---|
| Phase 1 — MVP | Prove the core loop | Accounts, placement, HomeScreen, A1–A2 core categories, lessons/quizzes/audio, gamification basics, Free + Premium + first One-Time Purchase pack(s), AdMob on permitted surfaces, Django Admin CMS. |
| Phase 2 — Depth | Complete the catalogue | B1–B2 breadth, IELTS/TOEFL preparation depth, speaking/pronunciation feedback, spaced repetition maturity, more first languages, teacher assignment basics. |
| Phase 3 — Scale | Advanced + ecosystem | C1–C2 depth, academic/professional specialisations, classroom/teacher tools, leagues/social learning, partnerships, additional platforms as justified. |
| Beyond | Platform | APIs/integrations, institutional offerings, adaptive personalisation — only where learning gain evidence supports it. |

## 12. Assumptions and open questions

| ID | Assumption / question | Validation / decision needed |
|---|---|---|
| VA-01 | **Assumption:** International learners will create accounts for cross-device progress and Premium value. | Funnel analytics from Phase 1; guest-mode decision in PRD open questions. |
| VA-02 | **Assumption:** Content can be produced originally (or licensed) at the quality/pace the 15-category, A1–C2 catalogue requires. | Content production plan and unit economics before Phase 2 commitments (PRD risk R14). |
| VA-03 | **Assumption:** Free + ads (never HomeScreen) + Premium + One-Time Purchase packs can fund content production. | Pricing research; all prices TBD until then. |
| VA-04 | **Assumption:** Burmese beginner support is a strong early wedge within the international product. | Cohort retention/learning-gain comparison by first language. |
| VQ-01 | Which first languages beyond Burmese, in what order, and at which CEFR stage does first-language support fade to English-only? | Owner decision; affects content cost at every level. |
| VQ-02 | North-star metric confirmation (§10) and numeric targets per metric/phase. | Owner decision after baseline instrumentation exists. |
| VQ-03 | Teacher segment depth: assignment/progress only, or full classroom management, and in which phase? | Teacher interviews; PRD Phase 3 scoping. |
| VQ-04 | Speaking/writing feedback approach and honesty limits (automated vs. human vs. model answers) per phase. | Technical evaluation; see [learning_system.md](learning_system.md). |
| VQ-05 | Age policy: minimum age, child-safety and consent model, and whether a kids offering ever exists. | Legal/policy review before public launch (PRD risk R12). |

## 13. Related documents

- [PRD.md](PRD.md) — product requirements, phased MVP scope, risks, acceptance criteria.
- [SRS.md](SRS.md) — software/functional requirements.
- [feature_list.md](feature_list.md) — feature catalogue by category/tier.
- [application_pages.md](application_pages.md) — page/screen inventory incl. HomeScreen.
- [learning_system.md](learning_system.md) — pedagogy, gamification, review, feedback.
- [monetization.md](monetization.md) — tiers, ads (incl. BR-ADS-01), purchases.
- [technical_requirements.md](technical_requirements.md) — architecture and technical constraints.
- [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) — Pre-A1 foundation + A1–C2 outcomes.
