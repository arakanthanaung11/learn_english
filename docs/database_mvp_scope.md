# Database MVP Scope — Learn English

> Day 3 — Complete Database ERD & Data Modeling. Design/documentation only:
> no Django models, migrations, or databases were created by this task.
> Companion Day 3 documents: [database_erd.md](database_erd.md) ·
> [database_models_specification.md](database_models_specification.md) ·
> [database_normalization.md](database_normalization.md) ·
> [database_indexing_strategy.md](database_indexing_strategy.md) ·
> [database_business_rules.md](database_business_rules.md) ·
> [content_versioning_strategy.md](content_versioning_strategy.md) ·
> [database_i18n_strategy.md](database_i18n_strategy.md) ·
> [database_security_strategy.md](database_security_strategy.md) ·
> [database_mvp_scope.md](database_mvp_scope.md) ·
> [django_model_guidelines.md](django_model_guidelines.md).
> Day 1/Day 2 basis: [PRD.md](PRD.md) · [SRS.md](SRS.md) ·
> [architecture.md](architecture.md) ·
> [architecture_decisions.md](architecture_decisions.md).
>
> **Canonical registry:** 137 models (131 named in the Day 3 task +
> 6 justified supporting models: Language, CourseSeries, MediaAsset,
> ContentTranslation, AuditLog, MistakeEntry). Model names, counts, and
> MVP/Phase 2/Future classifications are identical in every Day 3 file.
> **BR-ADS-01:** HomeScreen must NEVER display advertisements — enforced
> at schema level in `AdvertisementPlacement` (see
> [database_business_rules.md](database_business_rules.md)).
> **Licensing:** Interchange 5th Edition (Intro, Level 1, 2, 3) and
> IELTS/TOEFL are modeled as catalog/course structure only. Storing or
> reproducing copyrighted textbook/exam text, audio, images, or exercises
> without a proven license is prohibited; `license_status=pending`
> blocks publication. Licensing is unresolved and launch-blocking for
> any branded content.

## Classification summary

| Phase | Count | Meaning |
|---|---:|---|
| MVP Required | 99 | Essential to launch the first functional application (Day 1 Phase 1: accounts, placement, A0–A2 core loop, vocabulary/SRS, core gamification, monetization plumbing, basic notifications/analytics, offline sync) |
| Phase 2 | 26 | Expanded learning depth (Day 1 Phase 2: B1–B2 breadth, stories/dialogues, speaking/writing feedback, teacher basics, challenges/badges) |
| Future Expansion | 12 | Advanced functionality (Day 1 Phase 3+: leagues/leaderboards, community with moderation, AI pronunciation scoring) |
| **Total** | **137** | 131 named models + 6 supporting models |

Future models stay in the architecture and ERD; they are simply not migrated
or built in MVP. Implementing all modules in MVP is explicitly out of scope.


## MVP Required (99 models)

| Model | Domain | App | Why this phase |
|---|---|---|---|
| User | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| UserProfile | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| UserSettings | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| UserRole | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| UserSession | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| UserDevice | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| UserLanguagePreference | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| UserPrivacySettings | A. User and Authentication | `accounts` | Core loop / launch requirement per Day 1 Phase 1 |
| Course | B. Course Management | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| CourseCategory | B. Course Management | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| CourseLevel | B. Course Management | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| CourseEnrollment | B. Course Management | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| Unit | B. Course Management | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| Lesson | B. Course Management | `lessons` | Core loop / launch requirement per Day 1 Phase 1 |
| LessonSection | B. Course Management | `lessons` | Core loop / launch requirement per Day 1 Phase 1 |
| LearningObjective | B. Course Management | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| CourseContentVersion | B. Course Management | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| Exercise | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| ExerciseType | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| ExerciseInstruction | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| ExerciseQuestion | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| QuestionOption | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| QuestionAnswer | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| ExerciseAttempt | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| ExerciseAttemptAnswer | C. Exercise and Assessment | `exercises` | Core loop / launch requirement per Day 1 Phase 1 |
| Assessment | C. Exercise and Assessment | `assessments` | Core loop / launch requirement per Day 1 Phase 1 |
| AssessmentSection | C. Exercise and Assessment | `assessments` | Core loop / launch requirement per Day 1 Phase 1 |
| AssessmentQuestion | C. Exercise and Assessment | `assessments` | Core loop / launch requirement per Day 1 Phase 1 |
| AssessmentResult | C. Exercise and Assessment | `assessments` | Core loop / launch requirement per Day 1 Phase 1 |
| PlacementTest | C. Exercise and Assessment | `assessments` | Core loop / launch requirement per Day 1 Phase 1 |
| PlacementTestResult | C. Exercise and Assessment | `assessments` | Core loop / launch requirement per Day 1 Phase 1 |
| Vocabulary | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| VocabularyDefinition | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| VocabularyTranslation | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| VocabularyExample | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| VocabularyAudio | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| VocabularyTag | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| LessonVocabulary | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| UserVocabulary | D. Vocabulary | `vocabulary` | Core loop / launch requirement per Day 1 Phase 1 |
| VocabularyReview | D. Vocabulary | `review_system` | Core loop / launch requirement per Day 1 Phase 1 |
| ReviewSchedule | E. Spaced Repetition | `review_system` | Core loop / launch requirement per Day 1 Phase 1 |
| ReviewSession | E. Spaced Repetition | `review_system` | Core loop / launch requirement per Day 1 Phase 1 |
| ReviewAnswer | E. Spaced Repetition | `review_system` | Core loop / launch requirement per Day 1 Phase 1 |
| AudioAsset | F. Listening | `listening` | Core loop / launch requirement per Day 1 Phase 1 |
| AudioTranscript | F. Listening | `listening` | Core loop / launch requirement per Day 1 Phase 1 |
| AudioSpeaker | F. Listening | `listening` | Core loop / launch requirement per Day 1 Phase 1 |
| AudioSegment | F. Listening | `listening` | Core loop / launch requirement per Day 1 Phase 1 |
| ListeningExercise | F. Listening | `listening` | Core loop / launch requirement per Day 1 Phase 1 |
| ListeningQuestion | F. Listening | `listening` | Core loop / launch requirement per Day 1 Phase 1 |
| SpeakingExercise | G. Speaking and Pronunciation | `speaking` | Core loop / launch requirement per Day 1 Phase 1 |
| SpeakingAttempt | G. Speaking and Pronunciation | `speaking` | Core loop / launch requirement per Day 1 Phase 1 |
| ReadingPassage | H. Reading and Writing | `reading` | Core loop / launch requirement per Day 1 Phase 1 |
| ReadingExercise | H. Reading and Writing | `reading` | Core loop / launch requirement per Day 1 Phase 1 |
| ReadingQuestion | H. Reading and Writing | `reading` | Core loop / launch requirement per Day 1 Phase 1 |
| WritingExercise | H. Reading and Writing | `writing` | Core loop / launch requirement per Day 1 Phase 1 |
| WritingSubmission | H. Reading and Writing | `writing` | Core loop / launch requirement per Day 1 Phase 1 |
| GrammarTopic | I. Grammar | `grammar` | Core loop / launch requirement per Day 1 Phase 1 |
| GrammarRule | I. Grammar | `grammar` | Core loop / launch requirement per Day 1 Phase 1 |
| GrammarExample | I. Grammar | `grammar` | Core loop / launch requirement per Day 1 Phase 1 |
| GrammarExercise | I. Grammar | `grammar` | Core loop / launch requirement per Day 1 Phase 1 |
| GrammarLesson | I. Grammar | `grammar` | Core loop / launch requirement per Day 1 Phase 1 |
| UserCourseProgress | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| UserUnitProgress | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| UserLessonProgress | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| UserExerciseProgress | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| UserLearningActivity | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| UserLearningGoal | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| DailyLearningPlan | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| DailyLearningTask | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| LearningStatistics | K. Learning Progress | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| XPTransaction | L. Gamification | `gamification` | Core loop / launch requirement per Day 1 Phase 1 |
| Achievement | L. Gamification | `gamification` | Core loop / launch requirement per Day 1 Phase 1 |
| UserAchievement | L. Gamification | `gamification` | Core loop / launch requirement per Day 1 Phase 1 |
| Streak | L. Gamification | `gamification` | Core loop / launch requirement per Day 1 Phase 1 |
| SubscriptionPlan | M. Subscription and Monetization | `subscriptions` | Core loop / launch requirement per Day 1 Phase 1 |
| Subscription | M. Subscription and Monetization | `subscriptions` | Core loop / launch requirement per Day 1 Phase 1 |
| SubscriptionTransaction | M. Subscription and Monetization | `subscriptions` | Core loop / launch requirement per Day 1 Phase 1 |
| PurchaseReceipt | M. Subscription and Monetization | `subscriptions` | Core loop / launch requirement per Day 1 Phase 1 |
| Entitlement | M. Subscription and Monetization | `subscriptions` | Core loop / launch requirement per Day 1 Phase 1 |
| PremiumFeature | M. Subscription and Monetization | `subscriptions` | Core loop / launch requirement per Day 1 Phase 1 |
| UserEntitlement | M. Subscription and Monetization | `subscriptions` | Core loop / launch requirement per Day 1 Phase 1 |
| AdvertisementPlacement | M. Subscription and Monetization | `advertisements` | Core loop / launch requirement per Day 1 Phase 1 |
| AdvertisementEvent | M. Subscription and Monetization | `advertisements` | Core loop / launch requirement per Day 1 Phase 1 |
| RewardedAdReward | M. Subscription and Monetization | `advertisements` | Core loop / launch requirement per Day 1 Phase 1 |
| Notification | P. Notifications | `notifications` | Core loop / launch requirement per Day 1 Phase 1 |
| NotificationPreference | P. Notifications | `notifications` | Core loop / launch requirement per Day 1 Phase 1 |
| NotificationDelivery | P. Notifications | `notifications` | Core loop / launch requirement per Day 1 Phase 1 |
| PushNotificationToken | P. Notifications | `notifications` | Core loop / launch requirement per Day 1 Phase 1 |
| LearningEvent | Q. Analytics | `analytics` | Core loop / launch requirement per Day 1 Phase 1 |
| SyncOperation | R. Offline Synchronization | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| SyncCheckpoint | R. Offline Synchronization | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| ContentDownload | R. Offline Synchronization | `lessons` | Core loop / launch requirement per Day 1 Phase 1 |
| UserSyncState | R. Offline Synchronization | `progress` | Core loop / launch requirement per Day 1 Phase 1 |
| Language | S. Supporting | `core` | Core loop / launch requirement per Day 1 Phase 1 |
| CourseSeries | S. Supporting | `courses` | Core loop / launch requirement per Day 1 Phase 1 |
| MediaAsset | S. Supporting | `core` | Core loop / launch requirement per Day 1 Phase 1 |
| ContentTranslation | S. Supporting | `core` | Core loop / launch requirement per Day 1 Phase 1 |
| AuditLog | S. Supporting | `core` | Core loop / launch requirement per Day 1 Phase 1 |
| MistakeEntry | S. Supporting | `progress` | Core loop / launch requirement per Day 1 Phase 1 |

## Phase 2 (26 models)

| Model | Domain | App | Why this phase |
|---|---|---|---|
| CoursePrerequisite | B. Course Management | `courses` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| VocabularyImage | D. Vocabulary | `vocabulary` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| ReviewStatistics | E. Spaced Repetition | `review_system` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| PronunciationExercise | G. Speaking and Pronunciation | `speaking` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| SpeakingFeedback | G. Speaking and Pronunciation | `speaking` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| WritingFeedback | H. Reading and Writing | `writing` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| Dialogue | J. Daily Conversations and Stories | `stories` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| DialogueLine | J. Daily Conversations and Stories | `stories` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| DialogueSpeaker | J. Daily Conversations and Stories | `stories` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| Story | J. Daily Conversations and Stories | `stories` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| StorySection | J. Daily Conversations and Stories | `stories` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| StoryVocabulary | J. Daily Conversations and Stories | `stories` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| StoryQuestion | J. Daily Conversations and Stories | `stories` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| Badge | L. Gamification | `gamification` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| UserBadge | L. Gamification | `gamification` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| Challenge | L. Gamification | `gamification` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| ChallengeParticipation | L. Gamification | `gamification` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| TeacherProfile | N. Teacher and Learning Resources | `teacher_resources` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| TeacherResource | N. Teacher and Learning Resources | `teacher_resources` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| LessonPlan | N. Teacher and Learning Resources | `teacher_resources` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| LessonPlanSection | N. Teacher and Learning Resources | `teacher_resources` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| AnswerKey | N. Teacher and Learning Resources | `teacher_resources` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| TeacherCourseAccess | N. Teacher and Learning Resources | `teacher_resources` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| UserActivitySummary | Q. Analytics | `analytics` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| CourseAnalytics | Q. Analytics | `analytics` | Depth feature per Day 1 Phase 2; schema designed now, built later |
| ContentAnalytics | Q. Analytics | `analytics` | Depth feature per Day 1 Phase 2; schema designed now, built later |

## Future Expansion (12 models)

| Model | Domain | App | Why this phase |
|---|---|---|---|
| PronunciationResult | G. Speaking and Pronunciation | `speaking` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| League | L. Gamification | `gamification` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| LeagueSeason | L. Gamification | `gamification` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| LeagueMembership | L. Gamification | `gamification` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| LeaderboardSnapshot | L. Gamification | `gamification` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| CommunityPost | O. Community | `community` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| PostComment | O. Community | `community` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| PostReaction | O. Community | `community` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| PostBookmark | O. Community | `community` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| UserFollow | O. Community | `community` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| CommunityReport | O. Community | `community` | Scale/social/AI feature per Day 1 Phase 3+; design only |
| ModerationAction | O. Community | `community` | Scale/social/AI feature per Day 1 Phase 3+; design only |

## MVP implementation order

1. `core`: Language, MediaAsset, ContentTranslation, AuditLog (foundations
   every app depends on). Sync models live in `progress` (step 7) so `core`
   never depends on domain apps.
2. `accounts`: User, UserProfile, UserSettings, UserRole, UserSession,
   UserDevice, UserLanguagePreference, UserPrivacySettings.
3. `courses` + `lessons`: CourseCategory, CourseSeries, Course, CourseLevel,
   CourseContentVersion, Unit, Lesson, LessonSection, LearningObjective,
   CourseEnrollment, ContentDownload.
4. `exercises` + `assessments`: ExerciseType, Exercise, ExerciseInstruction,
   ExerciseQuestion, QuestionOption, QuestionAnswer, ExerciseAttempt,
   ExerciseAttemptAnswer, Assessment, AssessmentSection, AssessmentQuestion,
   AssessmentResult, PlacementTest, PlacementTestResult.
5. `vocabulary` + `review_system`: Vocabulary and satellites, UserVocabulary,
   VocabularyReview, ReviewSchedule, ReviewSession, ReviewAnswer.
6. Skill content (basic): listening, speaking record/playback, reading,
   writing submission, grammar models.
7. `progress`: UserLessonProgress first (source of truth), then aggregates,
   goals, daily plan, activity, MistakeEntry, LearningStatistics.
8. `gamification` core: XPTransaction, Streak, Achievement, UserAchievement.
9. `subscriptions` + `advertisements`: plans, receipts, subscriptions,
   entitlements, placements (BR-ADS-01 constraint from the first migration),
   ad events, rewarded rewards.
10. `notifications` + `analytics` basics: preferences, tokens, notifications,
    deliveries, LearningEvent.

## Explicitly not in MVP

Leagues/leaderboards, community feed and moderation operations, teacher
classroom tooling, AI pronunciation/writing scoring, B1–C2 catalogue depth,
full IELTS/TOEFL programmes, and any Interchange-branded content without a
proven license. Their models above are design-complete so later phases do not
require schema redesign.
