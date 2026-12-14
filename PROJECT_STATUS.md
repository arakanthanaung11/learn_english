# Project Status — learn_english

Last updated: 2026-12-14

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
