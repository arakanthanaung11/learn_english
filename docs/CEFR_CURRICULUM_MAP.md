# CEFR Curriculum Map — Pre-A1 to C2

| Field | Value |
|---|---|
| Status | Draft v0.1 — for owner review |
| Date | 2026-12-14 |
| Repository | `arakanthanaung11/learn_english` |
| Baseline inspected | `main` @ `3159e68`, clean working tree before this change |
| Related doc | [PRD.md](PRD.md) — personas, MVP scope, assumptions, risks |
| Scope of this document | Curriculum map and level outcomes only. No app code or lesson content is changed by this task. |

> **Alignment note:** Levels and "can-do" outcomes below are paraphrased from
> the Common European Framework of Reference for Languages (CEFR), including
> the Pre-A1 level from the CEFR Companion Volume. This is a curriculum
> planning aid, not an official CEFR certification scheme. Vocabulary sizes
> and study-hour figures are widely used planning estimates, not guarantees
> for any individual learner.

---

## 1. How to use this map

- Each level has: a learner profile, outcomes by skill (listening, speaking,
  reading, writing), vocabulary and grammar spine, suggested units, and
  **exit criteria** — observable checks that a learner is ready for the next
  level.
- Lesson authors tag every lesson and quiz item with an outcome ID
  (e.g. `A1-LIS-02`) so coverage can be audited against this map.
- The app must not claim a learner "is B1" from quiz scores alone; levels in
  the app are course stages aligned to CEFR descriptors.

### Outcome ID scheme

`<LEVEL>-<SKILL>-<NN>` where SKILL is one of `LIS` (listening), `SPK`
(speaking), `REA` (reading), `WRI` (writing), `VOC` (vocabulary), `GRA`
(grammar), `PRO` (pronunciation). Example: `A2-SPK-03`.

## 2. Map at a glance

| Level | CEFR band | Learner in one line | Productive vocabulary (approx.) | Cumulative guided hours (approx.) | App priority |
|---|---|---|---|---|---|
| Pre-A1 | Beginner | First words and survival phrases | 300–500 | 30–60 | **MVP** |
| A1 | Beginner | Simple everyday communication | 800–1,000 | 90–100 | **MVP** (first half) |
| A2 | Elementary | Routine tasks and familiar topics | 1,500–2,000 | 180–200 | Next after MVP |
| B1 | Intermediate | Independent user: travel, work, opinions | 2,500–3,500 | 350–400 | Later |
| B2 | Upper-intermediate | Fluent interaction, abstract topics | 4,000–5,000 | 500–600 | Later |
| C1 | Advanced | Flexible academic/professional use | 8,000+ | 700–800 | Future |
| C2 | Mastery | Near-native precision and nuance | 16,000+ | 1,000–1,200 | Future |

Priority follows the PRD personas (Burmese-speaking A1–A2 Android learners):
the MVP's proposed 10 lessons cover **Pre-A1 and early A1**. C1–C2 are mapped
for completeness and long-term planning; no content is planned for them yet.

## 3. Level outcomes

### 3.1 Pre-A1 — First steps

**Profile:** Little or no English. May know isolated words. Needs Burmese
support for instructions and meanings.

**Outcomes — the learner can:**

- `PRE-LIS-01` Recognise greetings, numbers 0–100, days, and common classroom
  instructions when spoken slowly and clearly.
- `PRE-SPK-01` Greet people, say their name, age, and where they are from,
  using memorised phrases.
- `PRE-SPK-02` Ask and answer very simple questions ("How are you?",
  "What's this?") with single words or short phrases.
- `PRE-REA-01` Read and understand single words, signs, labels, and very
  short simple sentences with picture support.
- `PRE-WRI-01` Write their name, copy words, and fill in simple forms
  (name, age, country).
- `PRE-VOC-01` Use ~300–500 words: numbers, colours, family, body, food,
  school objects, common verbs (be, have, go, like).
- `PRE-GRA-01` Use `be` (am/is/are), personal pronouns, `this/that`,
  singular/plural `-s`, and simple `Wh-` questions in memorised patterns.
- `PRE-PRO-01` Pronounce the alphabet and high-frequency words intelligibly;
  hear the difference between common sounds (e.g. /p/ vs /b/).

**Suggested units (MVP):** Greetings · Introductions · Numbers & time ·
Family · Daily routine

**Exit criteria:** Scores ≥80% on Pre-A1 lesson quizzes; can introduce
themselves and answer 5 basic questions without reading; recognises 80% of
the Pre-A1 word list in listening checks.

### 3.2 A1 — Beginner

**Profile:** Can handle simple, routine exchanges if the other person speaks
slowly and helps.

**Outcomes — the learner can:**

- `A1-LIS-01` Understand familiar words and phrases about themselves, family,
  shopping, and local area when spoken slowly and clearly.
- `A1-LIS-02` Catch key information (times, prices, places) in short,
  simple announcements and dialogues.
- `A1-SPK-01` Introduce themselves and others; ask/answer questions about
  personal details, home, work/school, and possessions.
- `A1-SPK-02` Handle simple transactions: buying things, ordering food,
  asking directions, telling the time.
- `A1-SPK-03` Talk simply about daily routines, likes/dislikes, and plans
  using `going to`.
- `A1-REA-01` Understand short simple texts: messages, notices, menus,
  timetables, and simple personal emails.
- `A1-WRI-01` Write short simple sentences and a brief personal message
  (e.g. a postcard or chat message) with basic linking (`and`, `but`,
  `because`).
- `A1-VOC-01` Use ~800–1,000 words across everyday topics (home, food,
  travel, weather, health basics, jobs).
- `A1-GRA-01` Use present simple, present continuous, past simple of common
  verbs, `can/can't`, `there is/are`, comparatives, and basic prepositions
  of time/place.
- `A1-PRO-01` Use intelligible word stress in common words and basic
  sentence intonation for questions vs. statements.

**Suggested units:** Shopping · Food & restaurants · Directions & transport ·
Weather & seasons · Health · Jobs · Free time · Holidays

**Exit criteria:** ≥80% on A1 quizzes; completes a 2-minute guided role-play
(shop/restaurant) using target phrases; writes 5–8 connected sentences about
their day; understands the main points of a slow, clear 1-minute dialogue.

### 3.3 A2 — Elementary

**Profile:** Can manage routine tasks and short social exchanges on familiar
topics; still needs support with anything unfamiliar.

**Outcomes — the learner can:**

- `A2-LIS-01` Understand phrases and high-frequency vocabulary about family,
  work, shopping, and local geography; catch the main point in short clear
  messages and announcements.
- `A2-SPK-01` Communicate in simple routine tasks: travel, accommodation,
  appointments, simple complaints and requests.
- `A2-SPK-02` Describe in simple terms their background, environment,
  education, job, and past experiences/holidays.
- `A2-SPK-03` Make and respond to invitations, suggestions, offers, and
  apologies; give simple reasons for plans and opinions.
- `A2-REA-01` Read short simple texts (ads, brochures, menus, schedules) and
  find specific predictable information; understand short personal letters.
- `A2-WRI-01` Write short notes, messages, and simple connected paragraphs
  about familiar topics and past events.
- `A2-VOC-01` Use ~1,500–2,000 words, including common phrasal verbs and
  collocations for everyday topics.
- `A2-GRA-01` Use past continuous, present perfect (basic `ever/never/just`),
  `will` vs `going to`, first conditional, modals (`should`, `must`,
  `have to`), quantifiers, and relative clauses with `who/which/that`.
- `A2-PRO-01` Use connected speech basics (linking, weak forms in common
  phrases) well enough to be understood without strain.

**Suggested units:** Travel & hotels · Work & office · Education · Technology
basics · Town & services · Experiences · Future plans · Rules & advice

**Exit criteria:** ≥80% on A2 quizzes; narrates a past trip/event in 8–10
sentences; handles a simulated travel problem (wrong ticket, lost item);
writes a 60–80 word message/paragraph with past and future forms.

### 3.4 B1 — Intermediate (independent user)

**Profile:** Can deal with most travel/work situations and produce connected
text on familiar topics.

**Outcomes — the learner can:**

- `B1-LIS-01` Understand main points of clear standard speech on work,
  school, leisure, and current events; follow TV/radio news basics.
- `B1-SPK-01` Handle most situations while travelling; enter unprepared
  conversation on familiar topics (family, hobbies, work, travel).
- `B1-SPK-02` Narrate experiences, describe dreams/hopes/plans, and give
  reasons and explanations for opinions.
- `B1-REA-01` Understand texts of mainly everyday/job-related language,
  personal letters describing events and feelings, and simple articles.
- `B1-WRI-01` Write simple connected text on familiar topics and personal
  letters describing experiences and impressions.
- `B1-VOC-01` Use ~2,500–3,500 words, including topic vocabulary for media,
  environment, and work, plus common idioms.
- `B1-GRA-01` Use present perfect continuous, past perfect (basic), second
  conditional, passive (present/past), reported speech (basic), and
  `used to` / `be used to`.
- `B1-PRO-01` Use stress and intonation to highlight meaning and show
  attitude in extended turns.

**Suggested units:** Media & news · Environment · Career skills ·
Relationships · Money · Culture · Problem-solving · Storytelling

**Exit criteria:** Sustains a 4–5 minute conversation on a familiar topic;
summarises a short article orally and in ~120 written words; ≥75% on B1
mixed-skills checks.

### 3.5 B2 — Upper-intermediate

**Profile:** Interacts fluently with native speakers without strain; handles
abstract and technical topics in their field.

**Outcomes — the learner can:**

- `B2-LIS-01` Understand extended speech and lectures, follow complex lines
  of argument, and most TV news/current-affairs programmes.
- `B2-SPK-01` Interact with fluency and spontaneity; take an active part in
  discussion, defending viewpoints with relevant explanations.
- `B2-SPK-02` Present clear, detailed descriptions and arguments on a wide
  range of subjects, including advantages/disadvantages of options.
- `B2-REA-01` Read articles and reports on contemporary problems, understand
  the writer's stance, and follow contemporary prose.
- `B2-WRI-01` Write clear detailed text, essays/reports arguing a viewpoint,
  and formal correspondence.
- `B2-VOC-01` Use ~4,000–5,000 words with good collocation control and
  register awareness (formal vs. informal).
- `B2-GRA-01` Use third/mixed conditionals, full passive range, reported
  speech, relative and participle clauses, and modal perfects
  (`should have`, `might have`).
- `B2-PRO-01` Vary intonation and sentence stress naturally to convey
  emphasis and attitude.

**Suggested units:** Business communication · Science & technology · Law &
society basics · Academic skills · Debate · Media literacy

**Exit criteria:** Gives a 5-minute presentation and handles questions;
writes a 200–250 word argumentative essay with clear structure; follows a
10-minute lecture and summarises main argument and evidence.

### 3.6 C1 — Advanced

**Profile:** Uses English flexibly and effectively for social, academic, and
professional purposes.

**Outcomes — the learner can:**

- `C1-LIS-01` Understand extended speech even when not clearly structured,
  including implicit meaning; follow films/TV without much effort.
- `C1-SPK-01` Express ideas fluently and spontaneously without obvious
  searching for expressions; use language flexibly for social and
  professional purposes.
- `C1-SPK-02` Produce clear, well-structured, detailed speech on complex
  subjects with controlled organisational patterns.
- `C1-REA-01` Understand long, complex factual and literary texts and
  appreciate distinctions of style; understand specialised articles.
- `C1-WRI-01` Write clear, well-structured text on complex subjects,
  emphasising salient issues, in an appropriate style for the reader.
- `C1-VOC-01` Use 8,000+ words including idiomatic expressions, with
  precision about connotation.
- `C1-GRA-01` Use inversion, cleft sentences, advanced conditionals,
  nominalisation, and hedging language accurately for effect.
- `C1-PRO-01` Use prosody (rhythm, stress, intonation) to convey subtle
  meaning and stance.

**Suggested units:** Academic writing · Professional negotiation · Research
communication · Literature & film · Leadership communication

**Exit criteria:** Writes a 300+ word structured report/essay with
appropriate register; leads a discussion, summarising and synthesising
others' views; understands implicit meaning in authentic audio/video.

### 3.7 C2 — Mastery

**Profile:** Understands virtually everything heard or read; expresses
themselves spontaneously, very fluently, and precisely.

**Outcomes — the learner can:**

- `C2-LIS-01` Understand any spoken language, live or broadcast, at fast
  native speed, including accents and nuance.
- `C2-SPK-01` Take part effortlessly in any conversation, using idiomatic
  and colloquial expressions; convey finer shades of meaning precisely.
- `C2-REA-01` Read with ease virtually all forms of written language,
  including abstract, structurally complex, or highly colloquial texts.
- `C2-WRI-01` Write clear, smoothly flowing text in an appropriate style;
  write complex letters, reports, and articles with logical structure.
- `C2-VOC-01` Command 16,000+ words with full control of idiom, collocation,
  and register shifts.
- `C2-GRA-01` Use the full grammatical range accurately and for stylistic
  effect, including rare and marked structures.
- `C2-PRO-01` Sound natural in rhythm and intonation; use prosody for humour,
  irony, and emphasis.

**Suggested units:** Specialist domains (law, medicine, academia) · Advanced
stylistics · Public speaking · Translation awareness

**Exit criteria:** Performs at near-native level across skills in authentic
tasks; can reformulate complex ideas for different audiences without loss of
meaning. *(Formal C2 claims require external assessment, not app quizzes.)*

## 4. Progression and placement rules (proposed)

1. **Placement:** New learners pick a starting stage (PRD F1) or take a short
   diagnostic (10 items spanning Pre-A1–A2 for MVP) that recommends a stage.
   The diagnostic is a course-placement aid, not a CEFR exam.
2. **Unlocking:** The next unit unlocks when the previous unit's lessons are
   complete; learners may revisit any completed lesson freely.
3. **Mastery bar:** A lesson counts as mastered at quiz score ≥80%
   (≥4/5 on the MVP 5-question quiz). Below that, the app suggests review
   before moving on but does not hard-block.
4. **Level completion:** A level is complete when all its units are mastered
   and the learner passes a mixed review check sampling that level's
   outcome IDs.
5. **Review:** Vocabulary/phrases from completed lessons feed the review
   list (PRD F7); spaced repetition is post-MVP.

## 5. Mapping to the PRD MVP

| PRD item | Curriculum coverage |
|---|---|
| Level pick: "Beginner" | Starts at Pre-A1 unit 1 |
| Level pick: "Elementary" | Starts at A1 (assumes Pre-A1 outcomes) |
| 10 MVP lessons (2 units × 5) | Pre-A1 units + first A1 units in §3.1–3.2 |
| 5-question lesson quiz | Samples that lesson's outcome IDs; ≥80% = mastered |
| Review list | `VOC` outcomes from completed lessons |
| Audio per phrase/word | Supports `LIS` and `PRO` outcomes |

## 6. Content authoring template (per lesson)

Every lesson content file should declare:

```text
level:        A1
unit:         Shopping
lesson:       At the market
outcomes:     [A1-SPK-02, A1-VOC-01, A1-LIS-02]
phrases:      English + Burmese meaning + audio file per item
vocabulary:   word + Burmese meaning + example + audio
grammar_note: one pattern, Burmese explanation, 2 examples
quiz:         5 items, each tagged with one outcome ID
```

## 7. Known limitations and open questions

- Outcomes are paraphrases for planning; exact CEFR descriptor wording and
  any external exam alignment (e.g. Cambridge, IELTS band mapping) are out
  of scope until the owner chooses a target exam, if any.
- Vocabulary/hour figures are estimates; real pacing depends on learners'
  first language, study time, and content quality (PRD assumptions A1–A3).
- Whether Burmese explanations continue beyond A2, or fade to English-only
  from B1, is undecided — it affects content production cost at higher
  levels.
- Speaking outcomes above A1 cannot be assessed by multiple-choice quizzes;
  they need recording, peer/teacher review, or speech technology (all
  post-MVP per PRD non-goals).
- Content rights (PRD risk R1) apply to any course material mapped onto
  these levels; this map does not grant rights to reuse published content.

## 8. Acceptance criteria for this deliverable

- [x] Repo/status inspected before writing (baseline recorded above).
- [x] Curriculum map covers Pre-A1, A1, A2, B1, B2, C1, C2 with outcomes
      per skill and exit criteria per level.
- [x] Map is usable by content authors (outcome IDs, authoring template,
      MVP mapping).
- [x] Only documentation added/updated; no app code or content changed.
- [x] Changed files, checks, and known limitations documented in
      `PROJECT_STATUS.md` (repo root).
