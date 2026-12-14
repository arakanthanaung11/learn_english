# Learn English — Monetization

| Field | Value |
|---|---|
| Status | Draft v0.1 — Day 1 specification, for owner review |
| Date | 2026-12-14 |
| Repository | `arakanthanaung11/learn_english` |
| Current baseline | Flutter counter demo only; no billing, ads, or entitlement code exists yet |
| Platform (Day 1 spec) | Flutter (Android + iOS), Material 3; Django REST API; PostgreSQL; Django Admin |
| Scope of this document | Business models, entitlements, advertisement system, store billing, paywall UX, metrics, fraud/abuse. No code, no prices set. |
| Companion docs | [PRD.md](PRD.md) · [SRS.md](SRS.md) · [product_vision.md](product_vision.md) · [feature_list.md](feature_list.md) · [application_pages.md](application_pages.md) · [learning_system.md](learning_system.md) · [technical_requirements.md](technical_requirements.md) · [CEFR_CURRICULUM_MAP.md](CEFR_CURRICULUM_MAP.md) |

> **Priorities, in order:** (1) content quality, (2) learning effectiveness,
> (3) retention. Monetization must never degrade any of the three. Where a
> revenue mechanic conflicts with learning — interrupting exercises,
> blocking review, pressuring a streak rescue — the mechanic loses.
>
> **All prices are TBD.** Every price, trial length, cap, and pack in this
> document is an assumption or placeholder for owner decision (§11), not a
> commitment. Store prices will be set in Google Play Console / App Store
> Connect with regional localization (§6.5).
>
> **Original content only.** Paid and free content alike is original
> material. IELTS Preparation and TOEFL Preparation packs contain
> **original practice material only** — no reproduced exam questions, and
> no claim of affiliation with or endorsement by the exam owners
> ([learning_system.md](learning_system.md) §3.4). Paid status never buys
> copyrighted content.

---

## 1. Business rules (non-negotiable)

These rules override any experiment, ad-network default, or revenue target.
Each has an acceptance test in §10.

### BR-ADS-01 — HomeScreen never displays advertisements

> **The HomeScreen NEVER displays advertisements.**
> - Applies to **all tiers**: Free, Premium, and One-Time Purchase.
> - Applies to **every ad format**: banner, interstitial, rewarded,
>   native, app open — and any future format.
> - **No placeholder:** no empty ad container, skeleton, reserved blank
>   space, "ad loading" area, or house-ad/promo styled to look like an ad
>   slot on the HomeScreen. The layout is designed ad-free, not
>   ad-removed.
> - Applies online and offline, on first launch and every return, before
>   and after login, and regardless of consent state, ad fill, or
>   experiment assignment.
> - Rationale: the HomeScreen is the daily learning hub (today's plan,
>   streak, continue learning — [learning_system.md](learning_system.md)
>   §7). It must be a calm, trusted starting point; ads there would tax
>   every session and undermine priorities (2) and (3).

### BR-ADS-02 — Premium is fully ad-free everywhere

A Premium subscriber sees **zero ads on every surface**, including surfaces
where the free tier may show ads. No "occasional" ads, no house ads for
other products styled as content, no rewarded-ad prompts. Acceptance test
in §10.

### BR-ADS-03 — Ads never block or interrupt learning

No ad during an exercise, lesson, check, or placement test; no ad that
must be watched to continue learning already started; ad loading failure
never blocks, delays, or degrades a learning flow (§5.3).

### BR-ENT-01 — Earned learning is never revoked

Progress, XP, streaks, badges, and SRS review of already-earned items are
never removed or locked because a subscription lapses, a refund occurs, or
a pack is not owned ([learning_system.md](learning_system.md) §3.6, §7.4).

### BR-PAY-01 — No dark patterns

Pricing, trial terms, renewal, and cancellation are presented plainly
(§7). No fake scarcity, countdowns, disguised close buttons, or
confirm-shaming, in paywalls, ads prompts, or streak flows.

---

## 2. Monetization models

Three models, usable in combination (a learner may hold Premium **and**
own packs; entitlements union, §3.2):

### 2.1 Free tier

- Genuinely useful forever: core CEFR path access per §3, daily plan,
  SRS review, gamification — funded by advertising on allowed surfaces
  only (§5.1). Free is a real product, not a demo that stops teaching.
- No payment method required; no trial that silently converts.

### 2.2 Premium subscription

- **Monthly** and **yearly** plans (prices TBD; yearly discounted vs
  monthly, discount TBD). Auto-renewing via Google Play Billing / Apple
  StoreKit only (§6).
- **Free trial:** offered or not, and length (e.g. 7 days), is TBD.
  If offered: eligibility, end date, post-trial price, and cancel path
  are shown before starting; reminder before trial converts (where store
  policy allows/requires); one trial per account/store account per policy.
- Premium value: full content access, zero ads everywhere (BR-ADS-02),
  offline downloads, expanded feedback, and convenience features per §3.
- Family/shared plans: TBD, not assumed at launch.

### 2.3 One-Time Purchase packs

- **Exam packs:** IELTS Preparation pack, TOEFL Preparation pack —
  original practice material only, no affiliation claim (§1 header).
- **Category packs:** one pack per category (of the 15 shared categories,
  [learning_system.md](learning_system.md) §1.1) or bundled category
  groups; catalog TBD. A pack unlocks that category's courses permanently
  (for the purchasing account) without a subscription.
- **Level packs** (e.g. "B1 complete"): possible, TBD — must not fragment
  the core path confusingly alongside category packs.
- **Lifetime option:** one-time "Premium forever" purchase — TBD. If
  offered, its scope (all current + future content? ads removed forever?)
  must be defined in writing before sale, and honored as sold.
- Packs are non-consumable, restorable (§6.3), and remain owned if a
  Premium subscription later lapses.

### 2.4 What is never sold

XP, streaks, leaderboard rank, mastery/level completion, placement
results, certificates of CEFR attainment, or exam scores. Cosmetic/
convenience items (extra streak freezes, profile flair) may be sold or
rewarded only within the anti-pressure rules of
[learning_system.md](learning_system.md) §7.3/§8.6 — TBD, not assumed.

---

## 3. Entitlement matrix

### 3.1 Feature × tier

"One-Time" = owning the relevant pack; features outside the owned pack
follow Free rules. Caps marked TBD are assumptions for owner decision.

| Feature | Free | Premium | One-Time Purchase |
|---|---|---|---|
| **HomeScreen ads** | **None — never (BR-ADS-01)** | **None — never (BR-ADS-01/02)** | **None — never (BR-ADS-01)** |
| Ads on other allowed surfaces (§5.1) | Yes, capped (§5.3) | **None anywhere (BR-ADS-02)** | Yes, capped — except inside owned-pack content, which is ad-free (TBD to confirm) |
| Core CEFR path (Pre-A1–C2 courses) | Full path browsable; lessons playable up to daily cap (TBD, e.g. 3 new lessons/day) with at least one free completable route per level | Unlimited | Unlimited within owned level/category packs; otherwise Free rules |
| 15 category courses | Preview lesson + limited lessons per category (TBD) | All categories, unlimited | Owned category pack(s) unlimited; others Free rules |
| IELTS / TOEFL Preparation | Preview + sample practice set | Full original practice courses | Full via exam pack |
| Daily plan, goals, streaks, gamification | Full | Full (identical XP rates) | Full (identical XP rates) |
| SRS review of earned items | **Unlimited, never locked (BR-ENT-01)** | Unlimited | Unlimited |
| New SRS cards/day from new lessons | Follows lesson cap | Unlimited | Follows owned-content access |
| Placement test | Full, free, ad-free | Full | Full |
| Speaking/writing automated feedback | Limited submissions/day (TBD) | Higher/unlimited (TBD) | Follows owned content; cap TBD |
| Teacher feedback (if offered) | Not included (TBD) | Included quota (TBD) | Add-on/pack quota (TBD) |
| Offline downloads | Limited (e.g. current unit; TBD) | All enrolled courses | Owned-pack courses |
| Certificates (course-stage completion) | TBD — if offered, wording per [learning_system.md](learning_system.md) §9.3 | TBD | TBD |
| Progress analytics / weekly summary | Basic | Full | Basic; full within owned content (TBD) |
| Leagues / badges / challenges | Full, opt-in | Full, opt-in, no advantage | Full, opt-in, no advantage |
| Notifications | Opt-in, capped (§7.5 of learning_system) | Same — premium buys no extra nagging | Same |

### 3.2 Entitlement resolution rules

- Entitlements are computed **server-side** (Django/PostgreSQL) from
  verified store state (§6.2); the client caches them for offline use with
  an expiry and never grants access on client assertion alone.
- Premium + packs union: the learner gets the most permissive applicable
  rule per feature. Buying a pack while Premium is allowed (it survives
  lapse) but the paywall must say Premium already includes it (§7).
- Lapse/expiry: access reverts to Free/pack rules at period end (after
  grace, §6.4); BR-ENT-01 protections apply; downloaded premium content
  becomes unplayable but progress/SRS remain.
- Account-based, cross-platform: entitlements follow the app account
  across Android/iOS where store rules permit; restore flow in §6.3.

---

## 4. Pricing principles (amounts TBD)

- Prices set per store/region with localized pricing (§6.5); no price is
  hard-coded in the app — display always comes from the store.
- Free tier must remain educationally complete enough to reach real
  progress; caps throttle volume, never correctness of feedback.
- Yearly plan anchored honestly against monthly (real saving, computed
  from actual store prices, no invented "was" price).
- Regional affordability is a first-class input (primary learners may be
  price-sensitive); consider regional price tiers and pack-first options
  for learners who cannot subscribe. Amounts: **TBD by owner**.
- Price changes: existing subscribers handled per store rules with advance
  notice where required; never silently raise a renewing price in-app copy.

---

## 5. Advertisement System (AdMob)

Network: Google AdMob (mediation/other networks TBD). Ad configuration —
placements, caps, cooldowns — is **server-driven** (Django) so rules can
be tightened without an app release, but BR-ADS-01/02/03 are compiled into
client behavior and cannot be loosened by remote config: the HomeScreen
contains no ad code path at all.

### 5.1 Placement rules by page

| Surface | Free tier | Premium | One-Time (non-owned content) |
|---|---|---|---|
| **HomeScreen** | **NEVER — no format, no placeholder (BR-ADS-01)** | **NEVER** | **NEVER** |
| Auth (sign-in/up, password reset) | Forbidden | Forbidden (no ads anywhere) | Forbidden |
| Paywall / checkout / purchase & restore flows | Forbidden | Forbidden | Forbidden |
| Placement test (all steps + results) | Forbidden | Forbidden | Forbidden |
| During exercises / lesson / lesson check | Forbidden (BR-ADS-03) | Forbidden | Forbidden |
| SRS review session | Forbidden | Forbidden | Forbidden |
| Daily plan completion / streak celebration | Forbidden (do not tax the reward moment) | Forbidden | Forbidden |
| Course catalog / category browse | Banner or native, capped (§5.3) | None | Banner or native, capped |
| Course detail (locked/free) | Banner or native, capped; never mimicking course content or buttons | None | Banner or native, capped |
| Post-lesson summary (after results shown) | Interstitial allowed, capped/cooldown (§5.3); dismissible immediately per policy | None | Interstitial allowed, capped; none after owned-pack lessons (TBD) |
| Progress / profile / settings | Banner allowed (TBD; keep settings calm) | None | Banner allowed (TBD) |
| App open / resume | App-open ad: **not at launch** (TBD); if ever enabled, never on cold start into HomeScreen flow in a way that covers/delays it, strict caps | None | Same as Free |
| Rewarded-ad entry points (explicit user tap only) | Allowed where §5.4 permits; never on HomeScreen | None — no rewarded prompts | Allowed outside owned content; never on HomeScreen |

Page inventory cross-reference: [application_pages.md](application_pages.md).
Any new page defaults to **no ads** until added to this table by review.

### 5.2 Formats: where each is allowed / forbidden

| Format | Allowed | Forbidden |
|---|---|---|
| Banner | Catalog, course detail, progress/profile (TBD) | HomeScreen, auth, paywall, placement, exercises, review |
| Interstitial | Post-lesson summary only, capped | HomeScreen, before/during lesson, placement, auth, paywall, app launch at launch |
| Rewarded | Explicit opt-in entry points (§5.4) | HomeScreen, forced/gated learning, premium users |
| Native | Catalog/course lists, clearly labeled "Ad", visually distinct from courses | HomeScreen, disguised as lesson/course/recommendation |
| App open | Not at launch (TBD) | HomeScreen arrival, first launch, return from paywall/auth |

### 5.3 Frequency caps, cooldowns, and failure behavior

Proposed starting caps (TBD, server-configurable within BR limits):

- Interstitials: max 1 per 3 completed lessons **and** max 4/day **and**
  ≥5 minutes between interstitials; never after a failed/below-mastery
  lesson check (do not punish struggle), never in a learner's first
  session/day-one onboarding.
- Banners/native: one per screen maximum; no auto-refresh faster than
  network policy allows; no banner + interstitial stacking on one screen.
- Rewarded: max 5/day (TBD); value granted only on verified completion
  callback (§5.4).
- **Loading failure / no fill / offline:** the surface renders exactly as
  designed without the ad — no blank reserved space (except a banner slot
  that collapses), no retry spinner blocking content, no error shown to
  the learner, and **learning is never blocked or delayed** waiting for an
  ad. Timeouts are short and silent.
- Ad SDK initialization must not delay HomeScreen interactivity; consent
  flow (§5.5) never gates first learning content behind an ad decision.

### 5.4 Rewarded-ad value exchange

- Rewarded ads are **explicit opt-in**: the learner taps a clearly labeled
  button stating the reward and that an ad will play. No accidental-tap
  placement, no rewarded prompt on the HomeScreen.
- Permitted rewards (TBD catalog): e.g. +1 bonus lesson beyond the free
  daily cap, a streak freeze, temporary unlock of one preview lesson.
  **Never:** XP multipliers that distort leagues, mastery, placement
  results, or anything sold as "never sold" (§2.4).
- Reward granted only on the network's verified completion callback,
  recorded server-side; partial viewing grants nothing and says so
  neutrally. Daily caps (§5.3) prevent ad-farming from replacing learning.
- Premium users are never shown rewarded prompts (BR-ADS-02); the reward
  equivalent is simply included or not offered.

### 5.5 Policy compliance

- **Google Play / AdMob policies:** follow current AdMob program policies
  and Play ads policy — no accidental-click layouts, no ads mimicking app
  UI/content, clear ad labeling, no incentivized clicks beyond permitted
  rewarded formats, valid `app-ads.txt` on the developer domain, and
  accurate Data safety declarations.
- **Apple App Store guidelines:** ads clearly distinguishable from content;
  no ads in a way that interferes with core functionality; subscription/
  IAP rules per §6; **App Tracking Transparency (ATT)** prompt before any
  tracking as defined by Apple, with full function if declined.
- **Consent (GDPR/EEA/UK etc.):** Google UMP (User Messaging Platform) or
  equivalent consent flow where required, shown at a non-blocking moment
  (never covering the HomeScreen learning entry on first launch in a way
  that prevents learning; exact timing TBD with legal review). Declining
  personalized ads still allows learning and non-personalized ads where
  permitted.
- **Children / age gate:** target audience and minimum age TBD by owner
  with legal review. If children are in scope: child-directed treatment
  (e.g. AdMob TFCD / Play Families policy / Apple kids rules), no
  personalized ads to children, age gate before ads/purchases, and
  parental-consent flows as required. Until decided, assume adult/teen
  audience and do not market to children.
- **Invalid traffic:** never click/test production ads on owned devices
  (use test ad units in development), no incentivized invalid activity,
  monitor AdMob invalid-traffic reports; staff accounts use test mode.
- **Privacy:** ad SDK data collection disclosed in privacy policy and store
  declarations; learning behavior is not sold or used to build ad profiles
  ([learning_system.md](learning_system.md) §9.5). `ads.txt`/`app-ads.txt`
  maintained with the published developer website/domain (TBD).

---

## 6. Store billing requirements

Digital content/subscriptions are sold **only** through Google Play
Billing (Android) and Apple StoreKit (iOS). No external payment links for
digital goods inside the app, per store policy. (Any future web sales are
out of scope/TBD and must be reviewed against current store rules.)

### 6.1 Products and lifecycle

- Product catalog (SKUs) defined in Play Console / App Store Connect:
  premium monthly, premium yearly, trial variants if offered, each
  one-time pack, lifetime if offered. SKU naming/IDs TBD, mirrored in
  Django for entitlement mapping.
- Handle full subscription lifecycle: purchase, renewal, upgrade/downgrade
  (monthly↔yearly proration per store), pause (Play, if enabled), cancel
  (access until period end), expiry, and resubscribe offers (TBD).

### 6.2 Server-side receipt verification

- Every purchase is verified **server-side** (Django) against Google Play
  Developer API / App Store Server API before entitlements are granted;
  client callbacks alone never grant access.
- Real-time notifications (Play RTDN / App Store Server Notifications)
  update entitlement state for renewals, cancellations, refunds, grace
  entry/exit; a periodic reconciliation job re-checks active subscriptions.
- Purchase tokens/transactions are stored securely, acknowledged/finished
  correctly per store, and never logged in plaintext analytics.

### 6.3 Restore purchases

- Visible "Restore purchases" in paywall and settings; restores packs and
  active subscription for the signed-in store account, then re-verifies
  server-side. Restore failure explains next steps without blaming the
  learner. Cross-platform restore follows §3.2 account rules.

### 6.4 Refunds, grace period, account hold

- Refunds are processed by the stores; on refund notification, the
  corresponding entitlement ends (packs/premium) while BR-ENT-01 learning
  protections remain. In-app copy directs refund requests to the store
  with clear instructions; support can explain but cannot promise store
  outcomes.
- **Grace period / account hold** (Play) and **billing retry/grace**
  (Apple): during store-defined grace, Premium access (including ad-free,
  BR-ADS-02) continues; the learner sees a calm "payment issue — update
  payment method" notice with a store deep link, never an ad or a locked
  HomeScreen. After grace without payment, revert per §3.2.
- Involuntary churn (failed payment) is measured separately from voluntary
  cancellation (§8).

### 6.5 Price localization and taxes

- Display prices always from the store in the learner's currency/region;
  regional pricing tiers reviewed for affordability (§4).
- Store-collected taxes/VAT handled by Google/Apple as merchant of record
  for IAP; finance reporting reconciles store payouts, fees, and taxes.
  Any tax obligation outside store IAP is TBD with professional advice —
  not assumed away.

---

## 7. Paywall UX rules

- **Clear pricing (amounts TBD):** plan name, price + period, trial terms
  and conversion price/date, renewal statement, and what Premium/pack
  includes — all on the paywall, readable without scrolling past the CTA.
  No pre-selected expensive plan disguised as default; monthly and yearly
  presented even-handedly with honest saving math (§4).
- **No dark patterns (BR-PAY-01):** visible close/skip ("Not now") as easy
  to tap as purchase; no countdowns, fake scarcity, confirm-shaming
  ("No, I hate learning"), disguised buttons, or ad-styled paywall
  elements. Paywalls never appear on the HomeScreen as a blocking modal on
  launch, during exercises, or inside placement/auth/checkout flows.
- **When paywalls may appear:** learner taps locked content/premium
  feature, taps Premium in profile/catalog, or a capped, dismissible
  post-value moment (e.g. after completing a preview lesson). Frequency
  cap for unsolicited paywall prompts: proposed max 1/day and never after
  a failed lesson (TBD). Free alternative is always named ("Continue free"
  with what remains available).
- **Cancel path:** paywall and settings link directly to store subscription
  management with plain instructions ("Cancel anytime in Google Play /
  App Store settings; access continues until period end"). No retention
  maze; a single optional save-offer screen maximum (TBD), skippable in
  one tap.
- **Already-owned honesty:** if Premium already includes a pack, say so
  before selling it (§3.2); if a pack is owned, show "Owned", never a buy
  button.
- Accessibility: Material 3, scalable text, contrast, screen-reader labels
  for price/period/CTA; purchase confirmation is the store's own sheet.

---

## 8. Analytics and metrics

Privacy-respecting: aggregate reporting, consent-aware SDK configuration,
no sale of learner data, no ad profiles from learning behavior (§5.5).
Metric definitions are fixed here so dashboards cannot quietly redefine
them.

| Metric | Definition (summary) | Guardrail |
|---|---|---|
| Paywall conversion | Purchases ÷ unique paywall viewers, by entry point | Optimize clarity, not pressure; watch refund rate alongside |
| Trial start → paid conversion | Paid after trial ÷ trials started (if trial offered) | Reminder + easy cancel; surprise-charge complaints = defect |
| ARPU / ARPPU | Revenue (net of store fees/taxes) ÷ active / paying users, monthly | Report by region/plan; never at expense of BR rules |
| Ad revenue & eCPM | AdMob revenue by format/surface; impressions per DAU | Impression growth from HomeScreen is impossible by design (BR-ADS-01); cap breaches = defect |
| Churn (voluntary / involuntary) | Cancellations and failed-payment expiries ÷ subscribers | Separate §6.4 causes; exit survey optional, one question |
| Refund rate | Refunded purchases ÷ purchases, by product | Rising refunds trigger paywall/quality review |
| Free-tier learning health | Lesson completion, D7/D30 retention, review adherence for free vs premium | Monetization changes must not degrade free learning health beyond agreed thresholds (TBD) |
| Rewarded-ad completion | Completed ÷ started rewarded ads, reward granted rate | Verify callback integrity (§5.4) |

Experiments (pricing, caps, paywall copy) require: hypothesis, primary
metric, learning-health guardrail, and pre-registered stop condition.
Experiments may never test violating §1 business rules.

---

## 9. Fraud and abuse

- **Receipt fraud:** server-side verification (§6.2) is the only grant
  path; replayed/shared receipts bound to one account; anomalous
  entitlement grants alerted and auditable in Django Admin.
- **Refund abuse / chargebacks:** entitlement ends on refund (§6.4);
  repeat abuse handled per store policy; learning data still protected by
  BR-ENT-01.
- **Ad fraud / invalid traffic:** §5.5 rules; rewarded rewards only on
  verified callbacks with daily caps and per-account rate limits;
  emulator/scripted ad viewing earns nothing.
- **Account sharing:** Premium is per account; reasonable device limits
  (TBD) enforced gently (sign-in management), never by locking learning
  mid-lesson.
- **Promo codes/offers:** store-managed only (Play promo codes / Apple
  offer codes), time-boxed, auditable; no in-app secret codes that bypass
  store billing.

---

## 10. Acceptance criteria

**Business rules**
- [ ] AC-ADS-01 (BR-ADS-01): On Free, Premium, and One-Time accounts,
  online and offline, first launch and return, the HomeScreen shows **no
  advertisement in any format and no ad placeholder/reserved space** —
  verified by UI test and by absence of any ad code path on that screen,
  including with remote ad config set to maximum fill.
- [ ] AC-ADS-02 (BR-ADS-02): A Premium account sees zero ads and zero
  rewarded-ad prompts on every surface, including catalog, course detail,
  post-lesson, and progress screens, during trial and grace period.
- [ ] AC-ADS-03 (BR-ADS-03): No ad appears during exercises, lessons,
  checks, SRS review, placement, auth, or paywall/checkout; forced ad
  load failure leaves every learning flow fully usable with no blank
  space or delay.
- [ ] AC-ENT-01 (BR-ENT-01): After lapse/refund, progress, XP, streak,
  badges, and SRS review of earned items remain intact and usable.

**Entitlements and billing**
- [ ] AC-BILL-01: Entitlement matrix (§3.1) holds per tier, including
  Premium+pack union and owned-pack ad-free content.
- [ ] AC-BILL-02: Purchases grant access only after server-side
  verification; renewals/cancels/refunds/grace update via store
  notifications + reconciliation (§6.2, §6.4).
- [ ] AC-BILL-03: Restore purchases recovers packs/subscription on a
  fresh install; prices displayed always match store-localized prices.
- [ ] AC-BILL-04: Trial (if offered) shows terms/conversion/cancel path
  before start; cancel deep-links to store management (§7).

**Ads behavior**
- [ ] AC-ADS-04: Placement/format tables (§5.1–§5.2) hold for every page;
  new pages default to no ads. Native ads are labeled and distinct.
- [ ] AC-ADS-05: Frequency caps/cooldowns (§5.3) hold under server config;
  no interstitial after a failed check or in first session.
- [ ] AC-ADS-06: Rewarded ads are explicit opt-in, never on HomeScreen,
  reward only on verified completion, daily-capped (§5.4).
- [ ] AC-ADS-07: Consent (UMP/GDPR), ATT, child-directed treatment (if in
  scope), `app-ads.txt`, and store privacy declarations are in place and
  declining consent/tracking never blocks learning (§5.5).

**Paywall and metrics**
- [ ] AC-PAY-01: Paywall meets §7 (clear pricing TBD amounts, easy close,
  no dark patterns, already-owned honesty, frequency cap).
- [ ] AC-MET-01: Metrics in §8 are reported with stated definitions;
  experiment guardrails enforced; no metric requires violating §1.

## 11. Assumptions and open questions

Assumptions:
- A1: AdMob is the ad network; mediation/secondary networks TBD.
- A2: Digital goods sold only via Play Billing / StoreKit (§6); no web
  checkout assumed.
- A3: Audience is adult/teen until owner decides otherwise (§5.5 age gate).
- A4: Companion docs ([SRS.md](SRS.md), [product_vision.md](product_vision.md),
  [feature_list.md](feature_list.md), [application_pages.md](application_pages.md),
  [technical_requirements.md](technical_requirements.md)) are in parallel
  drafting; page names here (HomeScreen, catalog, course detail) follow
  [application_pages.md](application_pages.md) conventions.
- A5: Caps/values marked proposed/TBD are starting assumptions, tuned by
  pilot data within §1 rules.

Open questions (owner decisions needed):
- Q1: Premium monthly/yearly prices, regional tiers, yearly discount?
- Q2: Free trial — offered? Length? Eligibility?
- Q3: Pack catalog — exam packs, category packs, level packs, bundles,
  and prices? Lifetime option — offered, scope, price?
- Q4: Free-tier caps — new lessons/day, category access, feedback
  submissions, offline scope (§3.1)?
- Q5: Owned-pack content ad-free confirmed? Progress/settings banners?
  App-open ads ever (§5.1–§5.2)?
- Q6: Teacher feedback and certificates — offered, tier, quota, wording?
- Q7: Minimum age / child-directed treatment and consent-flow timing?
- Q8: Rewarded-ad reward catalog and daily caps (§5.4)?
