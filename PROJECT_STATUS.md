# Project Status — learn_english

Last updated: 2026-12-14

## Latest task: CEFR curriculum map Pre-A1–C2 and level outcomes

Inspected first: branch `main` @ `3159e68`, working tree clean, `docs/`
contained only `PRD.md`. Implemented **only** the curriculum-map
documentation; no app code, lesson content, dependencies, or config changed.

### Files changed

| File | Change |
|---|---|
| `docs/CEFR_CURRICULUM_MAP.md` | **Added.** Draft v0.1: map-at-a-glance table (vocabulary/hour estimates, app priority), per-level outcomes for Pre-A1, A1, A2, B1, B2, C1, C2 by skill (listening/speaking/reading/writing/vocabulary/grammar/pronunciation) with outcome IDs, suggested units, exit criteria per level, placement/progression rules, mapping to the PRD MVP, content-authoring template, limitations/open questions. |
| `PROJECT_STATUS.md` | **Updated** (this section). |

Committed and pushed to `main` on 2026-12-14 at the owner's request.

### Checks executed

```text
$ python3 level/outcome check on docs/CEFR_CURRICULUM_MAP.md
Pre-A1..C2 headings: all 7 present
Exit criteria sections: 7 (one per level)
outcome IDs: 60 mentions, 58 unique
bytes: 17139, lines: 352
acceptance checked: 5

$ grep trailing whitespace  -> none
$ git status --short        -> ?? docs/CEFR_CURRICULUM_MAP.md
                               (plus this PROJECT_STATUS.md edit)
```

No Flutter analyze/test: documentation-only change, no Dart touched.

### Offline task: manual Android test

**Not executed on a physical Android device** — this environment has no
Android device/emulator and no Flutter toolchain, and the app itself is
still the counter demo, so there is no curriculum flow in the app to test.
Document rendering was verified structurally (headings, tables, outcome IDs)
as above. Manual steps for the owner on Android:

1. Open `docs/CEFR_CURRICULUM_MAP.md` in the GitHub Android app or a mobile
   browser (after push), or transfer the file to the phone and open it in a
   Markdown viewer.
2. Scroll the "Map at a glance" table horizontally; check all 7 level rows
   are readable.
3. Jump to each level section (Pre-A1…C2); check outcome bullets and
   **Exit criteria** render without overlapping text.
4. Tap the `PRD.md` link in the header table; check it opens the PRD.

Expected: all sections readable, tables scroll, link works.
Actual (this environment): not run on Android — **unverified on device**;
structural checks passed locally.

### Known limitations (this task)

- CEFR outcomes are paraphrases for curriculum planning, not an official
  certification or exam-alignment claim.
- Vocabulary-size and guided-hour figures are planning estimates.
- Speaking outcomes above A1 cannot be assessed by multiple-choice quizzes;
  assessment method is undecided (post-MVP).
- Whether Burmese explanations continue beyond A2 is undecided.
- C1–C2 are mapped for completeness; no content is planned for them yet.

### Blockers / next-day task

- Blockers: owner decisions from the PRD (Q1 personas, Q2 content
  source/rights, Q4 state management) still gate content/feature work.
  Android on-device verification needs the owner's phone (steps above).
- Next-day task: owner reviews the PRD + this curriculum map and answers
  Q1/Q2/Q4; then author the first Pre-A1 lesson content file using the
  §6 template, or scaffold the app shell — owner picks the order.

---

## Previous task: PRD, MVP scope, personas, assumptions, risks

## Current state (inspected before this change)

- Branch: `main`, HEAD `21b2fe5` ("hh"), working tree clean before this task.
- `lib/` contains only `lib/main.dart` — the default Flutter counter demo
  (app title "Flutter Demo"). No English-learning feature exists yet.
- `test/` contains only the default counter widget test.
- `pubspec.yaml` (package name `learn_english1`, version `1.0.0+1`,
  Dart SDK `^3.10.8`) declares 13 third-party packages — including
  `audioplayers`, `get`, `provider`, `dio`, `cached_network_image`,
  `workmanager`, `permission_handler`, `flutter_secure_storage` — none of
  which are imported by the current code. Two (`cached_network_image`,
  `permission_handler`) have no version constraint and
  `flutter_secure_storage` is `any`.
- README is the default Flutter template. No `docs/` folder or status file
  existed before this task.
- A manual GitHub Actions workflow (`.github/workflows/krinry-build.yml`)
  exists for debug/profile/release builds.

## This task: PRD, MVP scope, personas, assumptions, risks

Implemented **only** the documentation deliverable. No app code, dependencies,
or configuration were changed.

### Files changed

| File | Change |
|---|---|
| `docs/PRD.md` | **Added.** Draft PRD v0.1: problem statement, vision, goals/non-goals, 3 personas, MVP scope (in/out + content target), functional requirements FR-01…FR-09, non-functional requirements, assumptions A1…A6 with validation methods, risks R1…R9 with mitigations, open questions Q1…Q6, success metrics, acceptance criteria. |
| `PROJECT_STATUS.md` | **Added** (this file). Current state, files changed, checks run, offline review notes, known limitations, blockers, next-day task. |

Committed and pushed to `main` on 2026-12-14 at the owner's request
(commit `384600d`); this status note was corrected in a follow-up commit.

### Checks executed

Documentation-only change, so checks are document/repo checks (no Flutter
analyze/test run — no Dart code changed, and Flutter is not installed in this
environment):

```text
$ python3 section/acceptance check on docs/PRD.md
PRD bytes: 13721
PRD lines: 212
required sections present: 13 / 13
missing: none
checkbox acceptance items: 4

$ git diff --check
git diff --check exit: 0

$ git status --short
?? PROJECT_STATUS.md
?? docs/
```

Required-section check covered: problem statement, personas (all 3), MVP
scope, assumptions, risks, FR-01, FR-09, A1, R1, Q1.

### Offline review (changed docs vs. acceptance criteria)

- ✅ Deliverable exists and is usable: `docs/PRD.md` is self-contained and
  every requirement (FR-01…FR-09) has an acceptance check.
- ✅ Scope respected: only PRD/MVP/personas/assumptions/risks were written;
  no code or config touched (`git status` shows only the two new docs).
- ✅ Changed files and known limitations documented here.
- Bugs found: none in code (no code changed). Documentation issues to watch:
  - Persona details (age ranges, device class, session length) are
    **invented placeholders** consistent with assumptions A1/A2 — they must
    be corrected after user contact, or the PRD will look more certain than
    it is.
  - The 10-lesson content target is a proposal, not an owner commitment.
  - Success metrics (§11) assume measurement that MVP privacy stance
    (no analytics) currently forbids — Q5 must be resolved before launch.

### Known limitations

- Personas and assumptions are **unvalidated** — no user interviews or usage
  data exist yet.
- Content source and usage rights are undecided (PRD Q2 / risk R1); the PRD
  deliberately does not assume any published course material can be reused.
- State-management choice (`get` vs `provider` vs neither) is left open
  (PRD Q4); the PRD only records that both are currently unused.
- App identity debt (package `learn_english1`, `com.example.*` application
  ID, debug signing for release) is recorded as risk R7, not fixed here —
  out of scope for this task.
- Deliverable is on GitHub (`main`), but the PRD itself is still a draft
  pending owner review.

### Blockers

- **Owner decisions Q1, Q2, Q4** (audience, content source/rights,
  state management) block content writing and first feature code.
- No technical blocker for the documentation deliverable itself.

### Next-day task

1. Owner reviews `docs/PRD.md` and answers Q1 (personas), Q2 (content
   source/rights + lesson count), Q4 (state management).
2. Then: scaffold the app shell only — replace the counter demo with
   level-pick → lesson list navigation using placeholder content data,
   with a widget test. (Dependency cleanup per risk R2 rides along with
   that change, not before.)
