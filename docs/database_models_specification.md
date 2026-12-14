# Database Models Specification — Learn English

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

## Conventions (apply to every model unless a deviation is stated)

- **Primary key:** `id UUIDField` (UUIDv4, generated server-side; client-created
  offline entities carry a separate client UUID idempotency field, never the PK).
- **Timestamps:** `created_at DateTimeField` (auto_now_add) and
  `updated_at DateTimeField` (auto_now), timezone-aware UTC. Append-only models
  (XPTransaction, ReviewAnswer, LearningEvent, AdvertisementEvent, AuditLog,
  SubscriptionTransaction) are never updated after insert; `updated_at` is
  omitted for them in implementation.
- **Soft deletion:** only where a `deleted_at` field is listed (User,
  CommunityPost, PostComment). Content uses status lifecycle
  (draft/in_review/published/archived), not soft delete. Financial/audit
  ledgers are never deleted by application code.
- **Money:** `DecimalField` + ISO 4217 `currency_code`. **Enums:** CharField
  choices listed in Notes. **JSONField:** only where the Notes justify flexible
  structure (config, criteria, payloads, derived summaries) with schema
  validation in the service layer.
- **Deletion behavior** is the FK `on_delete` in the Type column. PROTECT is
  used for content/history references so progress and audit survive archiving.
- Field tables list domain fields; `id`, `created_at`, `updated_at` are not
  repeated per model.

## Canonical model registry

| # | Model | Domain | Django app | Phase |
|---:|---|---|---|---|

| 1 | User | A. User and Authentication | `accounts` | MVP |
| 2 | UserProfile | A. User and Authentication | `accounts` | MVP |
| 3 | UserSettings | A. User and Authentication | `accounts` | MVP |
| 4 | UserRole | A. User and Authentication | `accounts` | MVP |
| 5 | UserSession | A. User and Authentication | `accounts` | MVP |
| 6 | UserDevice | A. User and Authentication | `accounts` | MVP |
| 7 | UserLanguagePreference | A. User and Authentication | `accounts` | MVP |
| 8 | UserPrivacySettings | A. User and Authentication | `accounts` | MVP |
| 9 | Course | B. Course Management | `courses` | MVP |
| 10 | CourseCategory | B. Course Management | `courses` | MVP |
| 11 | CourseLevel | B. Course Management | `courses` | MVP |
| 12 | CourseEnrollment | B. Course Management | `courses` | MVP |
| 13 | Unit | B. Course Management | `courses` | MVP |
| 14 | Lesson | B. Course Management | `lessons` | MVP |
| 15 | LessonSection | B. Course Management | `lessons` | MVP |
| 16 | LearningObjective | B. Course Management | `courses` | MVP |
| 17 | CoursePrerequisite | B. Course Management | `courses` | Phase 2 |
| 18 | CourseContentVersion | B. Course Management | `courses` | MVP |
| 19 | Exercise | C. Exercise and Assessment | `exercises` | MVP |
| 20 | ExerciseType | C. Exercise and Assessment | `exercises` | MVP |
| 21 | ExerciseInstruction | C. Exercise and Assessment | `exercises` | MVP |
| 22 | ExerciseQuestion | C. Exercise and Assessment | `exercises` | MVP |
| 23 | QuestionOption | C. Exercise and Assessment | `exercises` | MVP |
| 24 | QuestionAnswer | C. Exercise and Assessment | `exercises` | MVP |
| 25 | ExerciseAttempt | C. Exercise and Assessment | `exercises` | MVP |
| 26 | ExerciseAttemptAnswer | C. Exercise and Assessment | `exercises` | MVP |
| 27 | Assessment | C. Exercise and Assessment | `assessments` | MVP |
| 28 | AssessmentSection | C. Exercise and Assessment | `assessments` | MVP |
| 29 | AssessmentQuestion | C. Exercise and Assessment | `assessments` | MVP |
| 30 | AssessmentResult | C. Exercise and Assessment | `assessments` | MVP |
| 31 | PlacementTest | C. Exercise and Assessment | `assessments` | MVP |
| 32 | PlacementTestResult | C. Exercise and Assessment | `assessments` | MVP |
| 33 | Vocabulary | D. Vocabulary | `vocabulary` | MVP |
| 34 | VocabularyDefinition | D. Vocabulary | `vocabulary` | MVP |
| 35 | VocabularyTranslation | D. Vocabulary | `vocabulary` | MVP |
| 36 | VocabularyExample | D. Vocabulary | `vocabulary` | MVP |
| 37 | VocabularyAudio | D. Vocabulary | `vocabulary` | MVP |
| 38 | VocabularyImage | D. Vocabulary | `vocabulary` | Phase 2 |
| 39 | VocabularyTag | D. Vocabulary | `vocabulary` | MVP |
| 40 | LessonVocabulary | D. Vocabulary | `vocabulary` | MVP |
| 41 | UserVocabulary | D. Vocabulary | `vocabulary` | MVP |
| 42 | VocabularyReview | D. Vocabulary | `review_system` | MVP |
| 43 | ReviewSchedule | E. Spaced Repetition | `review_system` | MVP |
| 44 | ReviewSession | E. Spaced Repetition | `review_system` | MVP |
| 45 | ReviewAnswer | E. Spaced Repetition | `review_system` | MVP |
| 46 | ReviewStatistics | E. Spaced Repetition | `review_system` | Phase 2 |
| 47 | AudioAsset | F. Listening | `listening` | MVP |
| 48 | AudioTranscript | F. Listening | `listening` | MVP |
| 49 | AudioSpeaker | F. Listening | `listening` | MVP |
| 50 | AudioSegment | F. Listening | `listening` | MVP |
| 51 | ListeningExercise | F. Listening | `listening` | MVP |
| 52 | ListeningQuestion | F. Listening | `listening` | MVP |
| 53 | SpeakingExercise | G. Speaking and Pronunciation | `speaking` | MVP |
| 54 | PronunciationExercise | G. Speaking and Pronunciation | `speaking` | Phase 2 |
| 55 | SpeakingAttempt | G. Speaking and Pronunciation | `speaking` | MVP |
| 56 | SpeakingFeedback | G. Speaking and Pronunciation | `speaking` | Phase 2 |
| 57 | PronunciationResult | G. Speaking and Pronunciation | `speaking` | Future Expansion |
| 58 | ReadingPassage | H. Reading and Writing | `reading` | MVP |
| 59 | ReadingExercise | H. Reading and Writing | `reading` | MVP |
| 60 | ReadingQuestion | H. Reading and Writing | `reading` | MVP |
| 61 | WritingExercise | H. Reading and Writing | `writing` | MVP |
| 62 | WritingSubmission | H. Reading and Writing | `writing` | MVP |
| 63 | WritingFeedback | H. Reading and Writing | `writing` | Phase 2 |
| 64 | GrammarTopic | I. Grammar | `grammar` | MVP |
| 65 | GrammarRule | I. Grammar | `grammar` | MVP |
| 66 | GrammarExample | I. Grammar | `grammar` | MVP |
| 67 | GrammarExercise | I. Grammar | `grammar` | MVP |
| 68 | GrammarLesson | I. Grammar | `grammar` | MVP |
| 69 | Dialogue | J. Daily Conversations and Stories | `stories` | Phase 2 |
| 70 | DialogueLine | J. Daily Conversations and Stories | `stories` | Phase 2 |
| 71 | DialogueSpeaker | J. Daily Conversations and Stories | `stories` | Phase 2 |
| 72 | Story | J. Daily Conversations and Stories | `stories` | Phase 2 |
| 73 | StorySection | J. Daily Conversations and Stories | `stories` | Phase 2 |
| 74 | StoryVocabulary | J. Daily Conversations and Stories | `stories` | Phase 2 |
| 75 | StoryQuestion | J. Daily Conversations and Stories | `stories` | Phase 2 |
| 76 | UserCourseProgress | K. Learning Progress | `progress` | MVP |
| 77 | UserUnitProgress | K. Learning Progress | `progress` | MVP |
| 78 | UserLessonProgress | K. Learning Progress | `progress` | MVP |
| 79 | UserExerciseProgress | K. Learning Progress | `progress` | MVP |
| 80 | UserLearningActivity | K. Learning Progress | `progress` | MVP |
| 81 | UserLearningGoal | K. Learning Progress | `progress` | MVP |
| 82 | DailyLearningPlan | K. Learning Progress | `progress` | MVP |
| 83 | DailyLearningTask | K. Learning Progress | `progress` | MVP |
| 84 | LearningStatistics | K. Learning Progress | `progress` | MVP |
| 85 | XPTransaction | L. Gamification | `gamification` | MVP |
| 86 | Achievement | L. Gamification | `gamification` | MVP |
| 87 | UserAchievement | L. Gamification | `gamification` | MVP |
| 88 | Badge | L. Gamification | `gamification` | Phase 2 |
| 89 | UserBadge | L. Gamification | `gamification` | Phase 2 |
| 90 | Streak | L. Gamification | `gamification` | MVP |
| 91 | League | L. Gamification | `gamification` | Future Expansion |
| 92 | LeagueSeason | L. Gamification | `gamification` | Future Expansion |
| 93 | LeagueMembership | L. Gamification | `gamification` | Future Expansion |
| 94 | Challenge | L. Gamification | `gamification` | Phase 2 |
| 95 | ChallengeParticipation | L. Gamification | `gamification` | Phase 2 |
| 96 | LeaderboardSnapshot | L. Gamification | `gamification` | Future Expansion |
| 97 | SubscriptionPlan | M. Subscription and Monetization | `subscriptions` | MVP |
| 98 | Subscription | M. Subscription and Monetization | `subscriptions` | MVP |
| 99 | SubscriptionTransaction | M. Subscription and Monetization | `subscriptions` | MVP |
| 100 | PurchaseReceipt | M. Subscription and Monetization | `subscriptions` | MVP |
| 101 | Entitlement | M. Subscription and Monetization | `subscriptions` | MVP |
| 102 | PremiumFeature | M. Subscription and Monetization | `subscriptions` | MVP |
| 103 | UserEntitlement | M. Subscription and Monetization | `subscriptions` | MVP |
| 104 | AdvertisementPlacement | M. Subscription and Monetization | `advertisements` | MVP |
| 105 | AdvertisementEvent | M. Subscription and Monetization | `advertisements` | MVP |
| 106 | RewardedAdReward | M. Subscription and Monetization | `advertisements` | MVP |
| 107 | TeacherProfile | N. Teacher and Learning Resources | `teacher_resources` | Phase 2 |
| 108 | TeacherResource | N. Teacher and Learning Resources | `teacher_resources` | Phase 2 |
| 109 | LessonPlan | N. Teacher and Learning Resources | `teacher_resources` | Phase 2 |
| 110 | LessonPlanSection | N. Teacher and Learning Resources | `teacher_resources` | Phase 2 |
| 111 | AnswerKey | N. Teacher and Learning Resources | `teacher_resources` | Phase 2 |
| 112 | TeacherCourseAccess | N. Teacher and Learning Resources | `teacher_resources` | Phase 2 |
| 113 | CommunityPost | O. Community | `community` | Future Expansion |
| 114 | PostComment | O. Community | `community` | Future Expansion |
| 115 | PostReaction | O. Community | `community` | Future Expansion |
| 116 | PostBookmark | O. Community | `community` | Future Expansion |
| 117 | UserFollow | O. Community | `community` | Future Expansion |
| 118 | CommunityReport | O. Community | `community` | Future Expansion |
| 119 | ModerationAction | O. Community | `community` | Future Expansion |
| 120 | Notification | P. Notifications | `notifications` | MVP |
| 121 | NotificationPreference | P. Notifications | `notifications` | MVP |
| 122 | NotificationDelivery | P. Notifications | `notifications` | MVP |
| 123 | PushNotificationToken | P. Notifications | `notifications` | MVP |
| 124 | LearningEvent | Q. Analytics | `analytics` | MVP |
| 125 | UserActivitySummary | Q. Analytics | `analytics` | Phase 2 |
| 126 | CourseAnalytics | Q. Analytics | `analytics` | Phase 2 |
| 127 | ContentAnalytics | Q. Analytics | `analytics` | Phase 2 |
| 128 | SyncOperation | R. Offline Synchronization | `progress` | MVP |
| 129 | SyncCheckpoint | R. Offline Synchronization | `progress` | MVP |
| 130 | ContentDownload | R. Offline Synchronization | `lessons` | MVP |
| 131 | UserSyncState | R. Offline Synchronization | `progress` | MVP |
| 132 | Language | S. Supporting | `core` | MVP |
| 133 | CourseSeries | S. Supporting | `courses` | MVP |
| 134 | MediaAsset | S. Supporting | `core` | MVP |
| 135 | ContentTranslation | S. Supporting | `core` | MVP |
| 136 | AuditLog | S. Supporting | `core` | MVP |
| 137 | MistakeEntry | S. Supporting | `progress` | MVP |

**Total: 137 models** — MVP Required: 99, Phase 2: 26, Future Expansion: 12. Classification detail: [database_mvp_scope.md](database_mvp_scope.md).


## Domain A. User and Authentication

### User

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** Custom authentication identity (AbstractBaseUser + PermissionsMixin); email is the login identifier.
- **Notes:** Do not duplicate profile/settings fields here. Groups/permissions come from PermissionsMixin; product roles are in UserRole.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `email` | EmailField | No | — | — | unique, index | — | Unique, case-insensitive via CITEXT/lower() unique index; USERNAME_FIELD |
| `password` | CharField(max_length=128) | No | — | — | — | — | Django password hash only, never plaintext; managed by Django hashers |
| `is_active` | BooleanField | No | True | — | — | — | Default True; False blocks login without deleting data |
| `is_staff` | BooleanField | No | False | — | — | — | Default False; Django Admin access gate, not a product role by itself |
| `is_superuser` | BooleanField | No | False | — | — | — | Default False; break-glass only, audited |
| `email_verified_at` | DateTimeField | Yes | — | — | — | — | Null until verification completes |
| `last_login_at` | DateTimeField | Yes | — | — | — | — | Updated on successful login (Django last_login semantics) |
| `date_joined` | DateTimeField | No | now | — | index | — | Default now; account creation time |
| `deleted_at` | DateTimeField | Yes | — | — | index | — | Soft-delete/anonymization marker; see deletion policy |
| `anonymized_at` | DateTimeField | Yes | — | — | — | — | Set when PII scrubbing completes |

### UserProfile

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** Learner-facing profile and learning identity, 1:1 with User.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name profile |
| `display_name` | CharField(max_length=80) | No | — | — | — | — | Not unique; moderation applies if shown publicly |
| `avatar_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Object-storage reference only |
| `date_of_birth` | DateField | Yes | — | — | — | — | Only if age-gate decision requires it; minimized, never public |
| `country_code` | CharField(max_length=2) | Yes | — | — | — | — | ISO 3166-1 alpha-2; optional |
| `native_language` | ForeignKey(Language, SET_NULL) | Yes | — | ForeignKey → Language | — | on_delete=SET_NULL | First language for explanations |
| `current_cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0,A1,A2,B1,B2,C1,C2; A0=Pre-A1 foundation |
| `target_cefr_level` | CharField(max_length=8) | Yes | — | — | — | — | Choices as above; check target >= current is service-level (level order map) |
| `placement_completed_at` | DateTimeField | Yes | — | — | — | — | Null until placement or skip recorded |
| `timezone` | CharField(max_length=64) | No | UTC | — | — | — | IANA name, default UTC; drives streak/daily-plan day boundaries |

### UserSettings

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** App preferences that are not privacy or language choices, 1:1 with User.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name settings |
| `theme_mode` | CharField(max_length=16) | No | system | — | — | — | Choices system/light/dark, default system |
| `audio_speed` | DecimalField(3,2) | No | 1 | — | — | — | Default 1.00; check 0.50–2.00 |
| `auto_play_audio` | BooleanField | No | True | — | — | — | Default True |
| `haptics_enabled` | BooleanField | No | True | — | — | — | Default True |
| `daily_goal_minutes` | PositiveIntegerField | No | 10 | — | — | — | Default 10; check 1–240 |
| `gamification_opt_in` | BooleanField | No | True | — | — | — | Default True; False hides leagues/leaderboards |
| `reduced_motion` | BooleanField | No | False | — | — | — | Default False; accessibility preference |

### UserRole

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** Product role assignment (student/teacher/admin/editor/reviewer/support/future roles), many per user.
- **Notes:** Unique constraint (user, role) WHERE revoked_at IS NULL. Product roles complement, not replace, Django permissions.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name role_assignments |
| `role` | CharField(max_length=32) | No | — | — | index | — | Choices student,teacher,admin,content_editor,content_reviewer,support; extensible by migration |
| `granted_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Admin who granted; null for self-registration student role |
| `granted_at` | DateTimeField | No | now | — | — | — | Default now |
| `revoked_at` | DateTimeField | Yes | — | — | index | — | Null while active; revocation is not deletion (audit) |

### UserSession

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** Refresh-token session tracking for JWT rotation/revocation (stores token hash/jti only).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name sessions |
| `device` | ForeignKey(UserDevice, SET_NULL) | Yes | — | ForeignKey → UserDevice | index | on_delete=SET_NULL | Device that created the session |
| `refresh_token_jti` | UUIDField | No | — | — | unique, index | — | Unique token id claim; raw refresh token never stored |
| `token_family_id` | UUIDField | No | — | — | index | — | Rotation family; reuse of a rotated token revokes the family |
| `issued_at` | DateTimeField | No | now | — | — | — | Default now |
| `expires_at` | DateTimeField | No | — | — | index | — | ~30 days per ADR-007 |
| `rotated_at` | DateTimeField | Yes | — | — | — | — | Set when replaced by a new refresh token |
| `revoked_at` | DateTimeField | Yes | — | — | index | — | Logout, password change, reuse detection, admin action |
| `revoke_reason` | CharField(max_length=32) | Yes | — | — | — | — | Choices logout,password_change,reuse_detected,admin,expired |
| `ip_address` | GenericIPAddressField | Yes | — | — | — | — | Minimized/retention-limited security metadata |
| `user_agent` | CharField(max_length=255) | Yes | — | — | — | — | Truncated; retention-limited |

### UserDevice

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** Known client device for sessions, push tokens, and sync identity.
- **Notes:** Unique constraint (user, device_uuid).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name devices |
| `device_uuid` | UUIDField | No | — | — | index | — | Client-generated stable install id; unique with user |
| `platform` | CharField(max_length=16) | No | — | — | index | — | Choices android,ios,web,desktop |
| `device_name` | CharField(max_length=120) | Yes | — | — | — | — | User-visible label |
| `app_version` | CharField(max_length=32) | Yes | — | — | — | — | Last seen app version |
| `os_version` | CharField(max_length=32) | Yes | — | — | — | — | Last seen OS version |
| `last_seen_at` | DateTimeField | No | — | — | index | — | Updated on authenticated activity (throttled writes) |
| `trusted_at` | DateTimeField | Yes | — | — | — | — | Reserved for future device-trust features |

### UserLanguagePreference

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** UI language and learning-content explanation language preferences.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name language_preference |
| `ui_language` | ForeignKey(Language, PROTECT) | No | — | ForeignKey → Language | — | on_delete=PROTECT | Interface locale; fallback chain in i18n strategy |
| `explanation_language` | ForeignKey(Language, PROTECT) | No | — | ForeignKey → Language | — | on_delete=PROTECT | Language for explanations/translations (e.g. Myanmar) |
| `target_language` | ForeignKey(Language, PROTECT) | No | — | ForeignKey → Language | — | on_delete=PROTECT | English for this platform; kept explicit for future targets |
| `show_translations` | BooleanField | No | True | — | — | — | Default True |
| `show_ipa` | BooleanField | No | True | — | — | — | Default True |

### UserPrivacySettings

- **Domain:** A. User and Authentication · **Django app:** `accounts` · **Phase:** MVP
- **Purpose:** Consent and privacy choices, 1:1 with User; defaults are privacy-preserving.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name privacy_settings |
| `analytics_consent` | BooleanField | No | False until consent captured | — | — | — | Default False until consent captured |
| `personalized_ads_consent` | BooleanField | No | False | — | — | — | Default False; AdMob consent state mirror, server authoritative |
| `profile_visibility` | CharField(max_length=16) | No | private | — | — | — | Choices private,friends,public; default private |
| `leaderboard_visibility` | CharField(max_length=16) | No | anonymous | — | — | — | Choices hidden,anonymous,public; default anonymous |
| `community_opt_in` | BooleanField | No | False | — | — | — | Default False; required before community participation |
| `consent_updated_at` | DateTimeField | Yes | — | — | — | — | Last consent change, for audit/re-prompting |
| `consent_version` | CharField(max_length=32) | Yes | — | — | — | — | Policy version consented to |


## Domain B. Course Management

### Course

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** A sellable/assignable course (data-driven catalog entry; no hardcoded course names in logic).
- **Notes:** Interchange Intro/Level 1/2/3 may exist only as catalog/series structure until a license is proven; see licensing constraint in database_business_rules.md.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `category` | ForeignKey(CourseCategory, PROTECT) | No | — | ForeignKey → CourseCategory | index | on_delete=PROTECT | 15-category taxonomy from Day 1 |
| `series` | ForeignKey(CourseSeries, SET_NULL) | Yes | — | ForeignKey → CourseSeries | index | on_delete=SET_NULL | Optional series (e.g. a licensed course series); null for standalone courses |
| `slug` | SlugField(max_length=120) | No | — | — | unique, index | — | Stable public identifier, unique |
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language (English) title; translations via ContentTranslation |
| `subtitle` | CharField(max_length=255) | Yes | — | — | — | — | Optional catalog subtitle |
| `description` | TextField | Yes | — | — | — | — | Catalog description |
| `cefr_from` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `cefr_to` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2; check level order in service layer |
| `cover_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Cover image reference |
| `access_tier` | CharField(max_length=16) | No | — | — | index | — | Choices free,premium,one_time; entitlement detail in monetization domain |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived; only published is learner-visible |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Catalog ordering within category/series |
| `estimated_hours` | PositiveIntegerField | Yes | — | — | — | — | Planning metadata, not a promise |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Content provenance (original/licensed partner) |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable; pending blocks publication of branded content |
| `published_at` | DateTimeField | Yes | — | — | index | — | First publication time |

### CourseCategory

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** One of the 15 Day 1 content categories (seeded data, editable in Admin).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `slug` | SlugField(max_length=80) | No | — | — | unique, index | — | Unique stable key |
| `name` | CharField(max_length=120) | No | — | — | — | — | Base-language name; translations via ContentTranslation |
| `description` | TextField | Yes | — | — | — | — | Category purpose |
| `icon_name` | CharField(max_length=64) | Yes | — | — | — | — | Client icon key, not an image blob |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |
| `is_active` | BooleanField | No | True | — | index | — | Default True |

### CourseLevel

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** Level band inside a course/series (e.g. Intro, Level 1) mapped to CEFR.
- **Notes:** Unique constraint (course, code).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Related name levels |
| `code` | CharField(max_length=32) | No | — | — | index | — | Data-driven code (intro, level_1, a1...); never branched on in code |
| `title` | CharField(max_length=160) | No | — | — | — | — | Display title |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 mapping |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within course |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |

### CourseEnrollment

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** A user's enrollment/access record for a course.
- **Notes:** Unique constraint (user, course) WHERE status != 'dropped'; re-enrollment reactivates.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name enrollments |
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Related name enrollments |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices active,paused,completed,dropped |
| `enrolled_at` | DateTimeField | No | now | — | — | — | Default now |
| `completed_at` | DateTimeField | Yes | — | — | — | — | Set when course completion rule met |
| `last_accessed_at` | DateTimeField | Yes | — | — | index | — | Resume-learning ordering |
| `source` | CharField(max_length=24) | No | — | — | — | — | Choices self,placement,teacher,admin,purchase |

### Unit

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** Ordered unit/module within a course level or course.
- **Notes:** Unique constraint (course, slug, content_version).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Related name units |
| `course_level` | ForeignKey(CourseLevel, SET_NULL) | Yes | — | ForeignKey → CourseLevel | index | on_delete=SET_NULL | Optional level band |
| `slug` | SlugField(max_length=120) | No | — | — | index | — | Unique within course |
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `description` | TextField | Yes | — | — | — | — | Unit overview |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within course/level |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `content_version` | ForeignKey(CourseContentVersion, PROTECT) | No | — | ForeignKey → CourseContentVersion | index | on_delete=PROTECT | Version this unit belongs to |

### Lesson

- **Domain:** B. Course Management · **Django app:** `lessons` · **Phase:** MVP
- **Purpose:** A single teachable lesson inside a unit; the core learning atom.
- **Notes:** Unique constraint (unit, slug, content_version).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `unit` | ForeignKey(Unit, CASCADE) | No | — | ForeignKey → Unit | index | on_delete=CASCADE | Related name lessons |
| `slug` | SlugField(max_length=120) | No | — | — | index | — | Unique within unit+version |
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `summary` | TextField | Yes | — | — | — | — | Lesson goal summary |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `skill_focus` | CharField(max_length=24) | No | — | — | index | — | Choices listening,speaking,reading,writing,grammar,vocabulary,mixed |
| `estimated_minutes` | PositiveIntegerField | No | 10 | — | — | — | Default 10; check 1–120 |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within unit |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `access_tier` | CharField(max_length=16) | No | — | — | index | — | Choices free,premium,one_time; lesson-level gating override |
| `is_downloadable` | BooleanField | No | True | — | — | — | Default True; offline pack eligibility |
| `content_version` | ForeignKey(CourseContentVersion, PROTECT) | No | — | ForeignKey → CourseContentVersion | index | on_delete=PROTECT | Immutable once published (see versioning strategy) |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |

### LessonSection

- **Domain:** B. Course Management · **Django app:** `lessons` · **Phase:** MVP
- **Purpose:** Ordered section inside a lesson (warm-up, presentation, practice, production, review).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lesson` | ForeignKey(Lesson, CASCADE) | No | — | ForeignKey → Lesson | index | on_delete=CASCADE | Related name sections |
| `section_type` | CharField(max_length=32) | No | — | — | index | — | Choices warm_up,presentation,guided_practice,free_practice,assessment,review,media |
| `title` | CharField(max_length=200) | Yes | — | — | — | — | Optional section heading |
| `body` | TextField | Yes | — | — | — | — | Base-language instructional text (original content only) |
| `media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Section media reference |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within lesson |
| `estimated_minutes` | PositiveIntegerField | Yes | — | — | — | — | Optional pacing metadata |

### LearningObjective

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** Measurable objective attached to a course/unit/lesson for mastery tracking.
- **Notes:** Check constraint: exactly one of course/unit/lesson is non-null.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `course` | ForeignKey(Course, CASCADE) | Yes | — | ForeignKey → Course | index | on_delete=CASCADE | Set when objective is course-scoped |
| `unit` | ForeignKey(Unit, CASCADE) | Yes | — | ForeignKey → Unit | index | on_delete=CASCADE | Set when unit-scoped |
| `lesson` | ForeignKey(Lesson, CASCADE) | Yes | — | ForeignKey → Lesson | index | on_delete=CASCADE | Set when lesson-scoped |
| `code` | CharField(max_length=64) | No | — | — | index | — | Stable objective code, unique per scope |
| `statement` | TextField | No | — | — | — | — | Can-do statement (original wording) |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `skill` | CharField(max_length=24) | No | — | — | index | — | Choices listening,speaking,reading,writing,grammar,vocabulary,interaction |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |

### CoursePrerequisite

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** Phase 2
- **Purpose:** Prerequisite edge between courses (or course and CEFR level).
- **Notes:** Unique (course, prerequisite_course); check course != prerequisite_course; cycle detection in service layer.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Course that has the prerequisite |
| `prerequisite_course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Required prior course; related name required_by |
| `minimum_cefr_level` | CharField(max_length=8) | Yes | — | — | — | — | Alternative level-based prerequisite |
| `is_required` | BooleanField | No | True | — | — | — | Default True; False = recommended only |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |

### CourseContentVersion

- **Domain:** B. Course Management · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** Immutable published snapshot/version of course content for safe updates and rollback.
- **Notes:** Unique (course, version_number); partial unique: one published version per course.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Related name content_versions |
| `version_number` | PositiveIntegerField | No | — | — | index | — | Monotonic per course |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,superseded,archived |
| `change_summary` | TextField | Yes | — | — | — | — | What changed vs previous version |
| `published_at` | DateTimeField | Yes | — | — | index | — | Null until published |
| `published_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Editor/reviewer who published |
| `supersedes` | ForeignKey(CourseContentVersion, SET_NULL) | Yes | — | ForeignKey → CourseContentVersion | — | on_delete=SET_NULL | Previous version, for rollback lineage |


## Domain C. Exercise and Assessment

### Exercise

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** A practice activity attached to a lesson/section/skill module; container for questions.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lesson` | ForeignKey(Lesson, CASCADE) | Yes | — | ForeignKey → Lesson | index | on_delete=CASCADE | Null for standalone/assessment-only exercises |
| `lesson_section` | ForeignKey(LessonSection, SET_NULL) | Yes | — | ForeignKey → LessonSection | index | on_delete=SET_NULL | Optional section placement |
| `exercise_type` | ForeignKey(ExerciseType, PROTECT) | No | — | ForeignKey → ExerciseType | index | on_delete=PROTECT | Type drives client renderer + grader |
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `skill` | CharField(max_length=24) | No | — | — | index | — | Choices listening,speaking,reading,writing,grammar,vocabulary,mixed |
| `difficulty` | PositiveIntegerField | No | — | — | — | — | Check 1–5 |
| `xp_value` | PositiveIntegerField | No | 10 | — | — | — | Default 10; award rules in gamification domain |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within lesson |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `access_tier` | CharField(max_length=16) | No | — | — | index | — | Choices free,premium,one_time |
| `config` | JSONField | No | — | — | — | — | Type-specific rendering config only (validated by schema per type); never answer keys |

### ExerciseType

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** Registry of exercise types (seeded, extensible without schema change).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=48) | No | — | — | unique, index | — | Choices seeded: multiple_choice,multiple_select,fill_blank,matching,word_ordering,sentence_construction,listening_comprehension,reading_comprehension,speaking_practice,writing_practice,true_false,drag_drop,flashcard,dialogue_completion |
| `name` | CharField(max_length=120) | No | — | — | — | — | Display name |
| `grading_mode` | CharField(max_length=24) | No | — | — | — | — | Choices auto,manual,ai_assisted,self_check |
| `config_schema` | JSONField | No | — | — | — | — | JSON Schema for Exercise.config validation |
| `is_active` | BooleanField | No | True | — | index | — | Default True; deactivation hides type from authoring |

### ExerciseInstruction

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** Instruction text for an exercise, localizable via ContentTranslation.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | ForeignKey(Exercise, CASCADE) | No | — | ForeignKey → Exercise | index | on_delete=CASCADE | Related name instructions |
| `instruction_text` | TextField | No | — | — | — | — | Base-language instruction (original wording) |
| `example_text` | TextField | Yes | — | — | — | — | Worked example, never a scored answer |
| `audio_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Spoken instruction reference |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order if multiple instruction blocks |

### ExerciseQuestion

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** One scored prompt inside an exercise.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | ForeignKey(Exercise, CASCADE) | No | — | ForeignKey → Exercise | index | on_delete=CASCADE | Related name questions |
| `prompt_text` | TextField | No | — | — | — | — | Base-language prompt (original content) |
| `prompt_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Image/audio prompt reference |
| `question_type` | CharField(max_length=48) | No | — | — | index | — | Mirrors ExerciseType.code for mixed exercises; validated against registry |
| `points` | PositiveIntegerField | No | 1 | — | — | — | Default 1 |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within exercise |
| `explanation` | TextField | Yes | — | — | — | — | Post-answer explanation; withheld from client before attempt |
| `config` | JSONField | No | — | — | — | — | Type-specific prompt data (e.g. blanks positions); no correct answers |

### QuestionOption

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** A selectable option for choice/matching/drag-drop questions.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `question` | ForeignKey(ExerciseQuestion, CASCADE) | No | — | ForeignKey → ExerciseQuestion | index | on_delete=CASCADE | Related name options |
| `option_text` | CharField(max_length=500) | No | — | — | — | — | Base-language option text |
| `media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Option image/audio reference |
| `pair_key` | CharField(max_length=64) | Yes | — | — | — | — | Matching/drag-drop pairing key (not correctness) |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Authored order; client may shuffle per config |

### QuestionAnswer

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** Server-only correct answer definition; never serialized to clients before attempt submission.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `question` | OneToOneField(ExerciseQuestion, CASCADE) | No | — | OneToOneField → ExerciseQuestion | unique | on_delete=CASCADE | Related name answer_key |
| `correct_option_ids` | JSONField | No | — | — | — | — | List of QuestionOption UUIDs for choice types; empty for free-text |
| `accepted_answers` | JSONField | No | — | — | — | — | Normalized accepted strings/variants for fill-blank/sentence types |
| `answer_config` | JSONField | No | — | — | — | — | Type-specific grading data (tolerance, ordering, rubric ref) |
| `grading_notes` | TextField | Yes | — | — | — | — | Author notes for manual/AI grading |

### ExerciseAttempt

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** One user's attempt at an exercise (online or synced from offline).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name exercise_attempts |
| `exercise` | ForeignKey(Exercise, PROTECT) | No | — | ForeignKey → Exercise | index | on_delete=PROTECT | Content preserved for history even if archived |
| `client_attempt_uuid` | UUIDField | No | — | — | unique, index | — | Client-generated idempotency key; unique |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices in_progress,submitted,graded,abandoned |
| `score_percent` | DecimalField(5,2) | Yes | — | — | — | — | Null until graded; check 0–100 |
| `correct_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `total_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `started_at` | DateTimeField | No | — | — | — | — | Client start time (validated, not trusted for rewards) |
| `submitted_at` | DateTimeField | Yes | — | — | index | — | Server receipt/submission time |
| `duration_seconds` | PositiveIntegerField | Yes | — | — | — | — | Check <= 86400 |
| `is_offline` | BooleanField | No | False | — | — | — | Default False; True when synced from Drift outbox |
| `content_version` | ForeignKey(CourseContentVersion, SET_NULL) | Yes | — | ForeignKey → CourseContentVersion | — | on_delete=SET_NULL | Version attempted, for progress preservation |

### ExerciseAttemptAnswer

- **Domain:** C. Exercise and Assessment · **Django app:** `exercises` · **Phase:** MVP
- **Purpose:** Per-question answer inside an attempt, with grading outcome.
- **Notes:** Unique constraint (attempt, question).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `attempt` | ForeignKey(ExerciseAttempt, CASCADE) | No | — | ForeignKey → ExerciseAttempt | index | on_delete=CASCADE | Related name answers |
| `question` | ForeignKey(ExerciseQuestion, PROTECT) | No | — | ForeignKey → ExerciseQuestion | index | on_delete=PROTECT | Question answered |
| `selected_option_ids` | JSONField | No | — | — | — | — | Chosen QuestionOption UUIDs (choice types) |
| `answer_text` | TextField | Yes | — | — | — | — | Free-text answer (writing/sentence types) |
| `answer_payload` | JSONField | No | — | — | — | — | Type-specific structured answer (ordering, matching pairs) |
| `is_correct` | BooleanField | Yes | — | — | index | — | Null until graded / manual review |
| `points_awarded` | DecimalField(6,2) | No | 0 | — | — | — | Default 0 |
| `feedback` | TextField | Yes | — | — | — | — | Grader/AI/teacher feedback shown to learner |
| `answered_at` | DateTimeField | No | — | — | — | — | Client answer time |

### Assessment

- **Domain:** C. Exercise and Assessment · **Django app:** `assessments` · **Phase:** MVP
- **Purpose:** A test instrument: placement, level test, unit test, or exam-style practice (original material only).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `course` | ForeignKey(Course, SET_NULL) | Yes | — | ForeignKey → Course | index | on_delete=SET_NULL | Null for platform-wide placement |
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `assessment_type` | CharField(max_length=24) | No | — | — | index | — | Choices placement,level_test,unit_test,exam_practice,diagnostic |
| `cefr_from` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `cefr_to` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `time_limit_minutes` | PositiveIntegerField | Yes | — | — | — | — | Null = untimed |
| `pass_score_percent` | DecimalField(5,2) | Yes | — | — | — | — | Null for placement/diagnostic |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `access_tier` | CharField(max_length=16) | No | — | — | index | — | Choices free,premium,one_time |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance; IELTS/TOEFL-style = original practice, no affiliation claim |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |

### AssessmentSection

- **Domain:** C. Exercise and Assessment · **Django app:** `assessments` · **Phase:** MVP
- **Purpose:** Skill section inside an assessment (e.g. listening part).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `assessment` | ForeignKey(Assessment, CASCADE) | No | — | ForeignKey → Assessment | index | on_delete=CASCADE | Related name sections |
| `skill` | CharField(max_length=24) | No | — | — | index | — | Choices listening,speaking,reading,writing,grammar,vocabulary |
| `title` | CharField(max_length=200) | No | — | — | — | — | Section title |
| `instructions` | TextField | Yes | — | — | — | — | Base-language instructions |
| `time_limit_minutes` | PositiveIntegerField | Yes | — | — | — | — | Section timer override |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within assessment |

### AssessmentQuestion

- **Domain:** C. Exercise and Assessment · **Django app:** `assessments` · **Phase:** MVP
- **Purpose:** Link from assessment section to a reusable exercise question with weight.
- **Notes:** Unique constraint (section, question).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `section` | ForeignKey(AssessmentSection, CASCADE) | No | — | ForeignKey → AssessmentSection | index | on_delete=CASCADE | Related name assessment_questions |
| `question` | ForeignKey(ExerciseQuestion, PROTECT) | No | — | ForeignKey → ExerciseQuestion | index | on_delete=PROTECT | Reused question; answer key stays server-only |
| `points` | PositiveIntegerField | No | 1 | — | — | — | Default 1; section weighting |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within section |

### AssessmentResult

- **Domain:** C. Exercise and Assessment · **Django app:** `assessments` · **Phase:** MVP
- **Purpose:** A user's scored result for an assessment sitting.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name assessment_results |
| `assessment` | ForeignKey(Assessment, PROTECT) | No | — | ForeignKey → Assessment | index | on_delete=PROTECT | Instrument taken |
| `client_attempt_uuid` | UUIDField | No | — | — | unique, index | — | Idempotency key for offline submission |
| `score_percent` | DecimalField(5,2) | Yes | — | — | — | — | Null until graded; check 0–100 |
| `cefr_estimate` | CharField(max_length=8) | Yes | — | — | — | — | Estimated level where applicable |
| `passed` | BooleanField | Yes | — | — | index | — | Null for placement/diagnostic |
| `section_scores` | JSONField | No | — | — | — | — | Per-skill score summary (derived, rebuildable) |
| `started_at` | DateTimeField | No | — | — | — | — | Sitting start |
| `submitted_at` | DateTimeField | Yes | — | — | index | — | Server submission time |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices in_progress,submitted,graded,expired |

### PlacementTest

- **Domain:** C. Exercise and Assessment · **Django app:** `assessments` · **Phase:** MVP
- **Purpose:** Placement configuration wrapping an Assessment with adaptive/branching rules.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `assessment` | OneToOneField(Assessment, CASCADE) | No | — | OneToOneField → Assessment | unique | on_delete=CASCADE | Underlying instrument |
| `is_active` | BooleanField | No | True | — | index | — | Default True; one active placement test per target language (partial unique) |
| `min_questions` | PositiveIntegerField | No | 10 | — | — | — | Default 10 |
| `max_questions` | PositiveIntegerField | No | 40 | — | — | — | Default 40; check max >= min |
| `stopping_rule` | JSONField | No | — | — | — | — | Confidence/level-band stopping configuration |
| `level_bands` | JSONField | No | — | — | — | — | Score-band to CEFR mapping (validated schema) |

### PlacementTestResult

- **Domain:** C. Exercise and Assessment · **Django app:** `assessments` · **Phase:** MVP
- **Purpose:** Placement outcome and recommended starting point for a user.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name placement_results |
| `placement_test` | ForeignKey(PlacementTest, PROTECT) | No | — | ForeignKey → PlacementTest | index | on_delete=PROTECT | Test taken |
| `assessment_result` | OneToOneField(AssessmentResult, CASCADE) | No | — | OneToOneField → AssessmentResult | unique | on_delete=CASCADE | Scored sitting |
| `recommended_cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `recommended_course` | ForeignKey(Course, SET_NULL) | Yes | — | ForeignKey → Course | — | on_delete=SET_NULL | Suggested starting course |
| `skill_levels` | JSONField | No | — | — | — | — | Per-skill CEFR estimates |
| `completed_at` | DateTimeField | No | — | — | index | — | Placement completion time |
| `skipped` | BooleanField | No | False | — | — | — | Default False; True if user skipped placement |


## Domain D. Vocabulary

### Vocabulary

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** A lexical item (word/phrase) as a dictionary entry, independent of any lesson.
- **Notes:** Unique constraint (normalized_lemma, part_of_speech, entry_type) for published entries (partial).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lemma` | CharField(max_length=120) | No | — | — | index | — | Dictionary headword/phrase |
| `normalized_lemma` | CharField(max_length=120) | No | — | — | index | — | Lowercased/trimmed form for search/dedup |
| `entry_type` | CharField(max_length=24) | No | — | — | index | — | Choices word,phrasal_verb,idiom,collocation,phrase |
| `part_of_speech` | CharField(max_length=24) | No | — | — | index | — | Choices noun,verb,adjective,adverb,pronoun,preposition,conjunction,determiner,interjection,other |
| `ipa` | CharField(max_length=120) | Yes | — | — | — | — | IPA transcription |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `frequency_rank` | PositiveIntegerField | Yes | — | — | index | — | Corpus rank metadata if licensed/derived |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance; definitions must be original/licensed |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |

### VocabularyDefinition

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** One sense/definition of a vocabulary entry in the base language.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `vocabulary` | ForeignKey(Vocabulary, CASCADE) | No | — | ForeignKey → Vocabulary | index | on_delete=CASCADE | Related name definitions |
| `definition_text` | TextField | No | — | — | — | — | Original definition wording |
| `register` | CharField(max_length=24) | Yes | — | — | — | — | Choices formal,informal,neutral,slang,technical |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Sense order |
| `is_primary` | BooleanField | No | False | — | — | — | Default False; one primary per entry enforced in service layer |

### VocabularyTranslation

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** Translation of a vocabulary entry/definition into a learner language (e.g. Myanmar).
- **Notes:** Unique constraint (vocabulary, definition, language) with nulls handled by partial uniques.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `vocabulary` | ForeignKey(Vocabulary, CASCADE) | No | — | ForeignKey → Vocabulary | index | on_delete=CASCADE | Related name translations |
| `definition` | ForeignKey(VocabularyDefinition, CASCADE) | Yes | — | ForeignKey → VocabularyDefinition | index | on_delete=CASCADE | Null = entry-level translation |
| `language` | ForeignKey(Language, PROTECT) | No | — | ForeignKey → Language | index | on_delete=PROTECT | Target language |
| `translated_text` | CharField(max_length=500) | No | — | — | — | — | Translated meaning |
| `transliteration` | CharField(max_length=255) | Yes | — | — | — | — | Optional pronunciation aid |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |

### VocabularyExample

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** Original example sentence for a vocabulary entry/sense.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `vocabulary` | ForeignKey(Vocabulary, CASCADE) | No | — | ForeignKey → Vocabulary | index | on_delete=CASCADE | Related name examples |
| `definition` | ForeignKey(VocabularyDefinition, CASCADE) | Yes | — | ForeignKey → VocabularyDefinition | index | on_delete=CASCADE | Sense illustrated |
| `example_text` | TextField | No | — | — | — | — | Original example sentence |
| `audio_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Spoken example reference |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |

### VocabularyAudio

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** Pronunciation audio reference for a vocabulary entry (object storage).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `vocabulary` | ForeignKey(Vocabulary, CASCADE) | No | — | ForeignKey → Vocabulary | index | on_delete=CASCADE | Related name audio_files |
| `media` | ForeignKey(MediaAsset, PROTECT) | No | — | ForeignKey → MediaAsset | index | on_delete=PROTECT | Audio object reference |
| `accent` | CharField(max_length=24) | No | — | — | index | — | Choices us,uk,au,other |
| `speaker` | ForeignKey(AudioSpeaker, SET_NULL) | Yes | — | ForeignKey → AudioSpeaker | — | on_delete=SET_NULL | Voice/speaker metadata |
| `is_primary` | BooleanField | No | False | — | — | — | Default False |

### VocabularyImage

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** Phase 2
- **Purpose:** Illustrative image reference for a vocabulary entry.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `vocabulary` | ForeignKey(Vocabulary, CASCADE) | No | — | ForeignKey → Vocabulary | index | on_delete=CASCADE | Related name images |
| `media` | ForeignKey(MediaAsset, PROTECT) | No | — | ForeignKey → MediaAsset | index | on_delete=PROTECT | Image object reference |
| `alt_text` | CharField(max_length=255) | No | — | — | — | — | Accessibility text, required |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |

### VocabularyTag

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** Topic/theme tag for vocabulary (travel, business, health...), M2M via through fields on Vocabulary.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `slug` | SlugField(max_length=80) | No | — | — | unique, index | — | Unique tag key |
| `name` | CharField(max_length=120) | No | — | — | — | — | Display name |
| `description` | TextField | Yes | — | — | — | — | Tag scope |
| `vocabulary_items` | ManyToManyField(Vocabulary) | No | — | ManyToManyField → Vocabulary | — | — | Related name tags; join table auto-created |

### LessonVocabulary

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** Vocabulary introduced/practiced in a lesson, with lesson-specific ordering.
- **Notes:** Unique constraint (lesson, vocabulary).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lesson` | ForeignKey(Lesson, CASCADE) | No | — | ForeignKey → Lesson | index | on_delete=CASCADE | Related name lesson_vocabulary |
| `vocabulary` | ForeignKey(Vocabulary, PROTECT) | No | — | ForeignKey → Vocabulary | index | on_delete=PROTECT | Entry taught |
| `is_new` | BooleanField | No | True | — | — | — | Default True; False = recycling/review item |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Introduction order |
| `context_note` | TextField | Yes | — | — | — | — | Lesson-specific usage note (original) |

### UserVocabulary

- **Domain:** D. Vocabulary · **Django app:** `vocabulary` · **Phase:** MVP
- **Purpose:** A user's personal notebook entry/state for a vocabulary item.
- **Notes:** Unique constraint (user, vocabulary). Canonical per-user-item state; SRS scheduling lives in ReviewSchedule.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name user_vocabulary |
| `vocabulary` | ForeignKey(Vocabulary, PROTECT) | No | — | ForeignKey → Vocabulary | index | on_delete=PROTECT | Entry saved/learned |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices new,learning,reviewing,mastered,ignored |
| `is_bookmarked` | BooleanField | No | False | — | — | — | Default False |
| `personal_note` | TextField | Yes | — | — | — | — | Private user note |
| `source` | CharField(max_length=24) | No | — | — | — | — | Choices lesson,search,story,manual,placement |
| `first_seen_at` | DateTimeField | No | now | — | — | — | Default now |
| `mastered_at` | DateTimeField | Yes | — | — | index | — | Set when mastery rule met |

### VocabularyReview

- **Domain:** D. Vocabulary · **Django app:** `review_system` · **Phase:** MVP
- **Purpose:** Current SRS state snapshot for one user+vocabulary pair (canonical state, not history).
- **Notes:** VocabularyReview is the state snapshot; ReviewAnswer is the immutable event history. No duplicate history is stored here.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user_vocabulary` | OneToOneField(UserVocabulary, CASCADE) | No | — | OneToOneField → UserVocabulary | unique | on_delete=CASCADE | Related name review_state |
| `schedule` | OneToOneField(ReviewSchedule, CASCADE) | No | — | OneToOneField → ReviewSchedule | unique | on_delete=CASCADE | Scheduling record (interval/due date) |
| `last_grade` | CharField(max_length=16) | Yes | — | — | — | — | Choices again,hard,good,easy (algorithm-mapped) |
| `last_reviewed_at` | DateTimeField | Yes | — | — | index | — | Most recent review time |
| `next_review_at` | DateTimeField | No | — | — | index | — | Denormalized due time, mirrored from ReviewSchedule for queue queries |
| `repetitions` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `lapses` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `ease_or_stability` | DecimalField(8,4) | Yes | — | — | — | — | Algorithm parameter snapshot (SM-2 ease / FSRS stability), interpretation by algorithm_version |
| `algorithm_version` | CharField(max_length=32) | No | — | — | — | — | e.g. sm2_v1, fsrs_v1; enables migration |


## Domain E. Spaced Repetition

### ReviewSchedule

- **Domain:** E. Spaced Repetition · **Django app:** `review_system` · **Phase:** MVP
- **Purpose:** Algorithm-agnostic scheduling state for a reviewable item (vocabulary first, extensible).
- **Notes:** Check: vocabulary set iff item_type=vocabulary. Unique (user, vocabulary) where vocabulary not null.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `item_type` | CharField(max_length=32) | No | — | — | index | — | Choices vocabulary,grammar,exercise,mistake; extensible |
| `vocabulary` | ForeignKey(Vocabulary, CASCADE) | Yes | — | ForeignKey → Vocabulary | index | on_delete=CASCADE | Set when item_type=vocabulary |
| `due_at` | DateTimeField | No | — | — | index | — | Next review due time; core queue index with user |
| `interval_days` | DecimalField(10,4) | No | 0 | — | — | — | Default 0; fractional for learning steps |
| `state` | CharField(max_length=16) | No | — | — | index | — | Choices new,learning,review,relearning,suspended |
| `algorithm` | CharField(max_length=32) | No | — | — | — | — | Choices sm2,fsrs,custom; algorithm is a service, not schema |
| `algorithm_state` | JSONField | No | — | — | — | — | Algorithm-specific parameters (validated schema per algorithm) |
| `suspended_at` | DateTimeField | Yes | — | — | — | — | User/admin suspension |

### ReviewSession

- **Domain:** E. Spaced Repetition · **Django app:** `review_system` · **Phase:** MVP
- **Purpose:** One sitting of due-item reviews by a user.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name review_sessions |
| `client_session_uuid` | UUIDField | No | — | — | unique, index | — | Offline idempotency key |
| `started_at` | DateTimeField | No | — | — | — | — | Session start |
| `completed_at` | DateTimeField | Yes | — | — | index | — | Null while in progress |
| `planned_count` | PositiveIntegerField | No | — | — | — | — | Items presented |
| `completed_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `correct_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `is_offline` | BooleanField | No | False | — | — | — | Default False |

### ReviewAnswer

- **Domain:** E. Spaced Repetition · **Django app:** `review_system` · **Phase:** MVP
- **Purpose:** Immutable review event history; the audit trail behind every schedule change.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `session` | ForeignKey(ReviewSession, CASCADE) | Yes | — | ForeignKey → ReviewSession | index | on_delete=CASCADE | Null for ad-hoc single reviews |
| `schedule` | ForeignKey(ReviewSchedule, CASCADE) | No | — | ForeignKey → ReviewSchedule | index | on_delete=CASCADE | Item reviewed |
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Denormalized owner for analytics/partitioning |
| `client_answer_uuid` | UUIDField | No | — | — | unique, index | — | Offline idempotency key; prevents double-applying a review |
| `grade` | CharField(max_length=16) | No | — | — | index | — | Choices again,hard,good,easy |
| `response_ms` | PositiveIntegerField | Yes | — | — | — | — | Recall latency metadata |
| `previous_interval_days` | DecimalField(10,4) | No | — | — | — | — | Interval before this review |
| `new_interval_days` | DecimalField(10,4) | No | — | — | — | — | Interval after this review |
| `previous_due_at` | DateTimeField | Yes | — | — | — | — | Due time before |
| `new_due_at` | DateTimeField | No | — | — | index | — | Due time after |
| `algorithm_version` | CharField(max_length=32) | No | — | — | — | — | Algorithm that computed the transition |
| `reviewed_at` | DateTimeField | No | — | — | index | — | Event time (client time validated against server receipt) |

### ReviewStatistics

- **Domain:** E. Spaced Repetition · **Django app:** `review_system` · **Phase:** Phase 2
- **Purpose:** Aggregated review performance per user per day (rebuildable from ReviewAnswer).
- **Notes:** Unique constraint (user, stat_date). Aggregate cache, reconciled nightly from ReviewAnswer.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `stat_date` | DateField | No | — | — | index | — | User-local calendar date |
| `reviews_done` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `correct_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `lapses` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `new_items` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `retention_percent` | DecimalField(5,2) | Yes | — | — | — | — | Derived; null when no mature reviews |


## Domain F. Listening

### AudioAsset

- **Domain:** F. Listening · **Django app:** `listening` · **Phase:** MVP
- **Purpose:** Audio file metadata + object-storage reference (never a blob in PostgreSQL).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `media` | OneToOneField(MediaAsset, PROTECT) | No | — | OneToOneField → MediaAsset | unique | on_delete=PROTECT | Underlying stored object |
| `duration_seconds` | PositiveIntegerField | No | — | — | — | — | Check > 0 |
| `accent` | CharField(max_length=24) | No | — | — | index | — | Choices us,uk,au,mixed,other |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `speech_rate_wpm` | PositiveIntegerField | Yes | — | — | — | — | Approximate words per minute |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Recording provenance |

### AudioTranscript

- **Domain:** F. Listening · **Django app:** `listening` · **Phase:** MVP
- **Purpose:** Transcript for an audio asset in a language.
- **Notes:** Unique constraint (audio, language).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `audio` | ForeignKey(AudioAsset, CASCADE) | No | — | ForeignKey → AudioAsset | index | on_delete=CASCADE | Related name transcripts |
| `language` | ForeignKey(Language, PROTECT) | No | — | ForeignKey → Language | index | on_delete=PROTECT | Transcript language |
| `full_text` | TextField | No | — | — | — | — | Complete transcript (original/licensed only) |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |

### AudioSpeaker

- **Domain:** F. Listening · **Django app:** `listening` · **Phase:** MVP
- **Purpose:** Speaker/voice identity reused across audio, dialogue, and vocabulary audio.
- **Notes:** Shared speaker registry: DialogueSpeaker references this instead of duplicating identity.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `name` | CharField(max_length=120) | No | — | — | — | — | Display name (fictional or consented voice talent) |
| `accent` | CharField(max_length=24) | No | — | — | index | — | Choices us,uk,au,other |
| `voice_type` | CharField(max_length=24) | No | — | — | — | — | Choices human,tts; TTS provider recorded in notes/metadata |
| `gender_presentation` | CharField(max_length=24) | Yes | — | — | — | — | Optional casting metadata |
| `is_active` | BooleanField | No | True | — | — | — | Default True |

### AudioSegment

- **Domain:** F. Listening · **Django app:** `listening` · **Phase:** MVP
- **Purpose:** Timed segment of audio/transcript for shadowing, dictation, and segment replay.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `audio` | ForeignKey(AudioAsset, CASCADE) | No | — | ForeignKey → AudioAsset | index | on_delete=CASCADE | Related name segments |
| `speaker` | ForeignKey(AudioSpeaker, SET_NULL) | Yes | — | ForeignKey → AudioSpeaker | index | on_delete=SET_NULL | Speaker for this segment |
| `start_ms` | PositiveIntegerField | No | — | — | — | — | Segment start; check start < end |
| `end_ms` | PositiveIntegerField | No | — | — | — | — | Segment end |
| `transcript_text` | TextField | No | — | — | — | — | Segment text (original/licensed) |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Playback order |

### ListeningExercise

- **Domain:** F. Listening · **Django app:** `listening` · **Phase:** MVP
- **Purpose:** Listening activity binding audio to the generic exercise engine.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | OneToOneField(Exercise, CASCADE) | No | — | OneToOneField → Exercise | unique | on_delete=CASCADE | Generic exercise container |
| `audio` | ForeignKey(AudioAsset, PROTECT) | No | — | ForeignKey → AudioAsset | index | on_delete=PROTECT | Audio played |
| `transcript` | ForeignKey(AudioTranscript, SET_NULL) | Yes | — | ForeignKey → AudioTranscript | — | on_delete=SET_NULL | Transcript revealed per pedagogy rules |
| `max_plays` | PositiveIntegerField | Yes | — | — | — | — | Null = unlimited; exam mode may cap |
| `allow_speed_control` | BooleanField | No | True | — | — | — | Default True |
| `show_transcript_after_attempt` | BooleanField | No | True | — | — | — | Default True |

### ListeningQuestion

- **Domain:** F. Listening · **Django app:** `listening` · **Phase:** MVP
- **Purpose:** Comprehension question tied to an audio segment.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `listening_exercise` | ForeignKey(ListeningExercise, CASCADE) | No | — | ForeignKey → ListeningExercise | index | on_delete=CASCADE | Related name listening_questions |
| `question` | OneToOneField(ExerciseQuestion, CASCADE) | No | — | OneToOneField → ExerciseQuestion | unique | on_delete=CASCADE | Generic scored question |
| `segment` | ForeignKey(AudioSegment, SET_NULL) | Yes | — | ForeignKey → AudioSegment | index | on_delete=SET_NULL | Evidence segment for feedback |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within exercise |


## Domain G. Speaking and Pronunciation

### SpeakingExercise

- **Domain:** G. Speaking and Pronunciation · **Django app:** `speaking` · **Phase:** MVP
- **Purpose:** Speaking prompt activity (record/playback/self-compare in MVP).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | OneToOneField(Exercise, CASCADE) | No | — | OneToOneField → Exercise | unique | on_delete=CASCADE | Generic exercise container |
| `prompt_text` | TextField | No | — | — | — | — | What the learner should say/discuss (original) |
| `model_audio` | ForeignKey(AudioAsset, SET_NULL) | Yes | — | ForeignKey → AudioAsset | — | on_delete=SET_NULL | Model pronunciation/dialogue audio |
| `preparation_seconds` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `max_recording_seconds` | PositiveIntegerField | No | 60 | — | — | — | Default 60; check 5–600 |
| `feedback_mode` | CharField(max_length=24) | No | self_check | — | — | — | Choices self_check,teacher,ai_assisted; MVP default self_check |

### PronunciationExercise

- **Domain:** G. Speaking and Pronunciation · **Django app:** `speaking` · **Phase:** Phase 2
- **Purpose:** Focused pronunciation drill (sounds, stress, intonation).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | OneToOneField(Exercise, CASCADE) | No | — | OneToOneField → Exercise | unique | on_delete=CASCADE | Generic exercise container |
| `target_text` | TextField | No | — | — | — | — | Word/phrase/sentence to pronounce |
| `target_ipa` | CharField(max_length=255) | Yes | — | — | — | — | Target transcription |
| `focus` | CharField(max_length=32) | No | — | — | index | — | Choices phoneme,word_stress,sentence_stress,intonation,linking,minimal_pair |
| `model_audio` | ForeignKey(AudioAsset, SET_NULL) | Yes | — | ForeignKey → AudioAsset | — | on_delete=SET_NULL | Model recording |
| `vocabulary` | ForeignKey(Vocabulary, SET_NULL) | Yes | — | ForeignKey → Vocabulary | index | on_delete=SET_NULL | Linked lexical item if any |

### SpeakingAttempt

- **Domain:** G. Speaking and Pronunciation · **Django app:** `speaking` · **Phase:** MVP
- **Purpose:** A learner's recorded speaking attempt; audio in object storage.
- **Notes:** Check: exactly one of speaking_exercise/pronunciation_exercise is set.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name speaking_attempts |
| `speaking_exercise` | ForeignKey(SpeakingExercise, PROTECT) | Yes | — | ForeignKey → SpeakingExercise | index | on_delete=PROTECT | Set for speaking exercises |
| `pronunciation_exercise` | ForeignKey(PronunciationExercise, PROTECT) | Yes | — | ForeignKey → PronunciationExercise | index | on_delete=PROTECT | Set for pronunciation drills |
| `recording_media` | ForeignKey(MediaAsset, PROTECT) | No | — | ForeignKey → MediaAsset | index | on_delete=PROTECT | Recording object reference; private bucket |
| `client_attempt_uuid` | UUIDField | No | — | — | unique, index | — | Offline idempotency key |
| `duration_seconds` | PositiveIntegerField | No | — | — | — | — | Check > 0 |
| `transcript_text` | TextField | Yes | — | — | — | — | ASR transcript if/when available; null in MVP |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices uploaded,pending_feedback,feedback_ready,failed |
| `submitted_at` | DateTimeField | No | — | — | index | — | Server receipt time |

### SpeakingFeedback

- **Domain:** G. Speaking and Pronunciation · **Django app:** `speaking` · **Phase:** Phase 2
- **Purpose:** Feedback on a speaking attempt from teacher, AI provider, or rubric self-review.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `attempt` | ForeignKey(SpeakingAttempt, CASCADE) | No | — | ForeignKey → SpeakingAttempt | index | on_delete=CASCADE | Related name feedback_items |
| `source` | CharField(max_length=24) | No | — | — | index | — | Choices teacher,ai,self,rubric |
| `provider` | CharField(max_length=64) | Yes | — | — | — | — | AI/vendor identifier when source=ai; provider-agnostic |
| `feedback_text` | TextField | No | — | — | — | — | Human-readable feedback |
| `rubric_scores` | JSONField | No | — | — | — | — | Criterion scores (fluency, accuracy...) validated schema; empty if none |
| `created_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Teacher author when source=teacher |

### PronunciationResult

- **Domain:** G. Speaking and Pronunciation · **Django app:** `speaking` · **Phase:** Future Expansion
- **Purpose:** Structured pronunciation scoring result (AI extensibility; not assumed in MVP).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `attempt` | OneToOneField(SpeakingAttempt, CASCADE) | No | — | OneToOneField → SpeakingAttempt | unique | on_delete=CASCADE | Scored attempt |
| `provider` | CharField(max_length=64) | No | — | — | — | — | Scoring provider/model identifier |
| `overall_score` | DecimalField(5,2) | Yes | — | — | — | — | Check 0–100 |
| `accuracy_score` | DecimalField(5,2) | Yes | — | — | — | — | Check 0–100 |
| `fluency_score` | DecimalField(5,2) | Yes | — | — | — | — | Check 0–100 |
| `phoneme_results` | JSONField | No | — | — | — | — | Per-phoneme detail; provider payload normalized |
| `raw_result_reference` | CharField(max_length=255) | Yes | — | — | — | — | Object key for raw provider payload, if retained |
| `scored_at` | DateTimeField | No | — | — | index | — | Scoring completion time |


## Domain H. Reading and Writing

### ReadingPassage

- **Domain:** H. Reading and Writing · **Django app:** `reading` · **Phase:** MVP
- **Purpose:** A reading text (article/story excerpt) with metadata; original/licensed only.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `body` | TextField | No | — | — | — | — | Passage text (original/licensed) |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `word_count` | PositiveIntegerField | No | — | — | — | — | Derived on save, stored for filtering |
| `genre` | CharField(max_length=32) | No | — | — | index | — | Choices article,story,email,notice,essay,report,other |
| `audio` | ForeignKey(AudioAsset, SET_NULL) | Yes | — | ForeignKey → AudioAsset | — | on_delete=SET_NULL | Optional read-aloud audio |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |

### ReadingExercise

- **Domain:** H. Reading and Writing · **Django app:** `reading` · **Phase:** MVP
- **Purpose:** Reading comprehension activity binding a passage to the exercise engine.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | OneToOneField(Exercise, CASCADE) | No | — | OneToOneField → Exercise | unique | on_delete=CASCADE | Generic exercise container |
| `passage` | ForeignKey(ReadingPassage, PROTECT) | No | — | ForeignKey → ReadingPassage | index | on_delete=PROTECT | Text read |
| `reading_mode` | CharField(max_length=24) | No | — | — | — | — | Choices timed,untimed,skimming,scanning,close_reading |

### ReadingQuestion

- **Domain:** H. Reading and Writing · **Django app:** `reading` · **Phase:** MVP
- **Purpose:** Comprehension question with evidence span in the passage.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `reading_exercise` | ForeignKey(ReadingExercise, CASCADE) | No | — | ForeignKey → ReadingExercise | index | on_delete=CASCADE | Related name reading_questions |
| `question` | OneToOneField(ExerciseQuestion, CASCADE) | No | — | OneToOneField → ExerciseQuestion | unique | on_delete=CASCADE | Generic scored question |
| `evidence_start` | PositiveIntegerField | Yes | — | — | — | — | Character offset of evidence span |
| `evidence_end` | PositiveIntegerField | Yes | — | — | — | — | Check evidence_end > evidence_start when both set |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within exercise |

### WritingExercise

- **Domain:** H. Reading and Writing · **Django app:** `writing` · **Phase:** MVP
- **Purpose:** Writing prompt activity (sentence, paragraph, essay, email).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | OneToOneField(Exercise, CASCADE) | No | — | OneToOneField → Exercise | unique | on_delete=CASCADE | Generic exercise container |
| `prompt_text` | TextField | No | — | — | — | — | Writing task (original) |
| `writing_type` | CharField(max_length=24) | No | — | — | index | — | Choices sentence,paragraph,essay,email,letter,report,story |
| `min_words` | PositiveIntegerField | Yes | — | — | — | — | Guidance, enforced softly |
| `max_words` | PositiveIntegerField | Yes | — | — | — | — | Check max >= min when both set |
| `rubric` | JSONField | No | — | — | — | — | Scoring criteria definition (validated schema) |
| `model_answer` | TextField | Yes | — | — | — | — | Server-only until submission; original text |
| `feedback_mode` | CharField(max_length=24) | No | — | — | — | — | Choices self_check,teacher,ai_assisted |

### WritingSubmission

- **Domain:** H. Reading and Writing · **Django app:** `writing` · **Phase:** MVP
- **Purpose:** A learner's writing submission; private by default.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Related name writing_submissions |
| `writing_exercise` | ForeignKey(WritingExercise, PROTECT) | No | — | ForeignKey → WritingExercise | index | on_delete=PROTECT | Prompt answered |
| `client_submission_uuid` | UUIDField | No | — | — | unique, index | — | Offline idempotency key |
| `submission_text` | TextField | No | — | — | — | — | Learner text; personal data, retention rules apply |
| `word_count` | PositiveIntegerField | No | — | — | — | — | Derived on save |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,submitted,pending_feedback,feedback_ready |
| `submitted_at` | DateTimeField | Yes | — | — | index | — | Null while draft |
| `score_percent` | DecimalField(5,2) | Yes | — | — | — | — | Null until scored; check 0–100 |

### WritingFeedback

- **Domain:** H. Reading and Writing · **Django app:** `writing` · **Phase:** Phase 2
- **Purpose:** Corrections/feedback on a writing submission (teacher/AI/rubric).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `submission` | ForeignKey(WritingSubmission, CASCADE) | No | — | ForeignKey → WritingSubmission | index | on_delete=CASCADE | Related name feedback_items |
| `source` | CharField(max_length=24) | No | — | — | index | — | Choices teacher,ai,self,rubric |
| `provider` | CharField(max_length=64) | Yes | — | — | — | — | AI provider when source=ai |
| `feedback_text` | TextField | No | — | — | — | — | Overall feedback |
| `corrections` | JSONField | No | — | — | — | — | Span-level corrections (offset, original, suggestion, explanation) |
| `rubric_scores` | JSONField | No | — | — | — | — | Criterion scores, validated schema |
| `created_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Teacher author when applicable |


## Domain I. Grammar

### GrammarTopic

- **Domain:** I. Grammar · **Django app:** `grammar` · **Phase:** MVP
- **Purpose:** A grammar topic in the CEFR-mapped grammar syllabus.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `slug` | SlugField(max_length=100) | No | — | — | unique, index | — | Unique stable key |
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `category` | CharField(max_length=48) | No | — | — | index | — | e.g. tenses,articles,prepositions,conditionals (data-driven) |
| `description` | TextField | Yes | — | — | — | — | Topic scope |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Syllabus order |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |

### GrammarRule

- **Domain:** I. Grammar · **Django app:** `grammar` · **Phase:** MVP
- **Purpose:** One rule/explanation within a grammar topic, localizable.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `topic` | ForeignKey(GrammarTopic, CASCADE) | No | — | ForeignKey → GrammarTopic | index | on_delete=CASCADE | Related name rules |
| `title` | CharField(max_length=200) | No | — | — | — | — | Rule heading |
| `explanation` | TextField | No | — | — | — | — | Original explanation; translations via ContentTranslation |
| `formula` | CharField(max_length=255) | Yes | — | — | — | — | Structure pattern, e.g. subject + have/has + past participle |
| `common_mistakes` | TextField | Yes | — | — | — | — | Typical learner errors and corrections |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within topic |

### GrammarExample

- **Domain:** I. Grammar · **Django app:** `grammar` · **Phase:** MVP
- **Purpose:** Original example sentence illustrating a grammar rule.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `rule` | ForeignKey(GrammarRule, CASCADE) | No | — | ForeignKey → GrammarRule | index | on_delete=CASCADE | Related name examples |
| `example_text` | TextField | No | — | — | — | — | Example sentence |
| `is_correct_example` | BooleanField | No | True | — | — | — | Default True; False shows a corrected mistake |
| `audio_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Spoken example |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |

### GrammarExercise

- **Domain:** I. Grammar · **Django app:** `grammar` · **Phase:** MVP
- **Purpose:** Targeted grammar practice binding topic/rule to the exercise engine.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `exercise` | OneToOneField(Exercise, CASCADE) | No | — | OneToOneField → Exercise | unique | on_delete=CASCADE | Generic exercise container |
| `topic` | ForeignKey(GrammarTopic, PROTECT) | No | — | ForeignKey → GrammarTopic | index | on_delete=PROTECT | Topic practiced |
| `rule` | ForeignKey(GrammarRule, SET_NULL) | Yes | — | ForeignKey → GrammarRule | index | on_delete=SET_NULL | Specific rule, if targeted |

### GrammarLesson

- **Domain:** I. Grammar · **Django app:** `grammar` · **Phase:** MVP
- **Purpose:** Link teaching a grammar topic inside a lesson.
- **Notes:** Unique constraint (lesson, topic).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lesson` | ForeignKey(Lesson, CASCADE) | No | — | ForeignKey → Lesson | index | on_delete=CASCADE | Related name grammar_lessons |
| `topic` | ForeignKey(GrammarTopic, PROTECT) | No | — | ForeignKey → GrammarTopic | index | on_delete=PROTECT | Topic taught |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within lesson |
| `is_primary` | BooleanField | No | False | — | — | — | Default False |


## Domain J. Daily Conversations and Stories

### Dialogue

- **Domain:** J. Daily Conversations and Stories · **Django app:** `stories` · **Phase:** Phase 2
- **Purpose:** A daily-conversation dialogue for a real-life situation (original scripts only).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `situation` | CharField(max_length=120) | No | — | — | index | — | e.g. at a hotel, job interview (data-driven) |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `audio` | ForeignKey(AudioAsset, SET_NULL) | Yes | — | ForeignKey → AudioAsset | — | on_delete=SET_NULL | Full-dialogue audio |
| `lesson` | ForeignKey(Lesson, SET_NULL) | Yes | — | ForeignKey → Lesson | index | on_delete=SET_NULL | Optional lesson embedding |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |

### DialogueLine

- **Domain:** J. Daily Conversations and Stories · **Django app:** `stories` · **Phase:** Phase 2
- **Purpose:** One spoken line in a dialogue with optional timing.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `dialogue` | ForeignKey(Dialogue, CASCADE) | No | — | ForeignKey → Dialogue | index | on_delete=CASCADE | Related name lines |
| `speaker` | ForeignKey(DialogueSpeaker, PROTECT) | No | — | ForeignKey → DialogueSpeaker | index | on_delete=PROTECT | Character speaking |
| `line_text` | TextField | No | — | — | — | — | Original line text |
| `start_ms` | PositiveIntegerField | Yes | — | — | — | — | Audio timing start |
| `end_ms` | PositiveIntegerField | Yes | — | — | — | — | Check end > start when both set |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Line order |

### DialogueSpeaker

- **Domain:** J. Daily Conversations and Stories · **Django app:** `stories` · **Phase:** Phase 2
- **Purpose:** Character in a dialogue, optionally voiced by a shared AudioSpeaker.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `dialogue` | ForeignKey(Dialogue, CASCADE) | No | — | ForeignKey → Dialogue | index | on_delete=CASCADE | Related name speakers |
| `character_name` | CharField(max_length=80) | No | — | — | — | — | Character label in this dialogue |
| `audio_speaker` | ForeignKey(AudioSpeaker, SET_NULL) | Yes | — | ForeignKey → AudioSpeaker | index | on_delete=SET_NULL | Shared voice identity; no duplicated speaker registry |
| `role_description` | CharField(max_length=160) | Yes | — | — | — | — | e.g. receptionist, customer |

### Story

- **Domain:** J. Daily Conversations and Stories · **Django app:** `stories` · **Phase:** Phase 2
- **Purpose:** A graded story with sections, vocabulary, and comprehension questions.
- **Notes:** Story is the serialized/sectioned form; ReadingPassage is a single self-contained text. A story section may reference a passage instead of duplicating text.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `title` | CharField(max_length=200) | No | — | — | — | — | Base-language title |
| `summary` | TextField | Yes | — | — | — | — | Catalog summary |
| `cefr_level` | CharField(max_length=8) | No | — | — | index | — | Choices A0–C2 |
| `cover_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Cover image |
| `audio` | ForeignKey(AudioAsset, SET_NULL) | Yes | — | ForeignKey → AudioAsset | — | on_delete=SET_NULL | Narration audio |
| `estimated_minutes` | PositiveIntegerField | Yes | — | — | — | — | Reading time estimate |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `access_tier` | CharField(max_length=16) | No | — | — | index | — | Choices free,premium,one_time |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance; no reproduced copyrighted stories |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |

### StorySection

- **Domain:** J. Daily Conversations and Stories · **Django app:** `stories` · **Phase:** Phase 2
- **Purpose:** Chapter/section of a story.
- **Notes:** Check: at least one of body/passage is present.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `story` | ForeignKey(Story, CASCADE) | No | — | ForeignKey → Story | index | on_delete=CASCADE | Related name sections |
| `title` | CharField(max_length=200) | Yes | — | — | — | — | Section heading |
| `body` | TextField | Yes | — | — | — | — | Section text; null when passage is referenced |
| `passage` | ForeignKey(ReadingPassage, SET_NULL) | Yes | — | ForeignKey → ReadingPassage | index | on_delete=SET_NULL | Shared text source, avoids duplication |
| `audio_segment` | ForeignKey(AudioSegment, SET_NULL) | Yes | — | ForeignKey → AudioSegment | — | on_delete=SET_NULL | Narration segment |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Reading order |

### StoryVocabulary

- **Domain:** J. Daily Conversations and Stories · **Django app:** `stories` · **Phase:** Phase 2
- **Purpose:** Vocabulary highlighted in a story for pre-teaching/review.
- **Notes:** Unique constraint (story, vocabulary).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `story` | ForeignKey(Story, CASCADE) | No | — | ForeignKey → Story | index | on_delete=CASCADE | Related name story_vocabulary |
| `vocabulary` | ForeignKey(Vocabulary, PROTECT) | No | — | ForeignKey → Vocabulary | index | on_delete=PROTECT | Entry highlighted |
| `section` | ForeignKey(StorySection, CASCADE) | Yes | — | ForeignKey → StorySection | index | on_delete=CASCADE | First-appearance section |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |

### StoryQuestion

- **Domain:** J. Daily Conversations and Stories · **Django app:** `stories` · **Phase:** Phase 2
- **Purpose:** Comprehension question for a story/section.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `story` | ForeignKey(Story, CASCADE) | No | — | ForeignKey → Story | index | on_delete=CASCADE | Related name story_questions |
| `section` | ForeignKey(StorySection, CASCADE) | Yes | — | ForeignKey → StorySection | index | on_delete=CASCADE | Section questioned |
| `question` | OneToOneField(ExerciseQuestion, CASCADE) | No | — | OneToOneField → ExerciseQuestion | unique | on_delete=CASCADE | Generic scored question |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Order within story |


## Domain K. Learning Progress

### UserCourseProgress

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Cached aggregate of a user's progress in a course (rebuildable from lesson progress).
- **Notes:** Unique (user, course). Aggregate cache only; UserLessonProgress is source of truth.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Course tracked |
| `enrollment` | ForeignKey(CourseEnrollment, SET_NULL) | Yes | — | ForeignKey → CourseEnrollment | index | on_delete=SET_NULL | Enrollment this progress belongs to |
| `lessons_completed` | PositiveIntegerField | No | — | — | — | — | Cached counter, reconciled from UserLessonProgress |
| `lessons_total` | PositiveIntegerField | No | — | — | — | — | Published lessons in current content version |
| `percent_complete` | DecimalField(5,2) | No | — | — | — | — | Derived cache; check 0–100 |
| `last_lesson` | ForeignKey(Lesson, SET_NULL) | Yes | — | ForeignKey → Lesson | — | on_delete=SET_NULL | Resume point |
| `last_studied_at` | DateTimeField | Yes | — | — | index | — | Most recent activity in course |
| `completed_at` | DateTimeField | Yes | — | — | index | — | Course completion time |

### UserUnitProgress

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Cached aggregate of unit completion for a user.
- **Notes:** Unique (user, unit).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `unit` | ForeignKey(Unit, CASCADE) | No | — | ForeignKey → Unit | index | on_delete=CASCADE | Unit tracked |
| `lessons_completed` | PositiveIntegerField | No | — | — | — | — | Cached counter |
| `lessons_total` | PositiveIntegerField | No | — | — | — | — | Published lessons in unit |
| `percent_complete` | DecimalField(5,2) | No | — | — | — | — | Check 0–100 |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices not_started,in_progress,completed,locked |
| `completed_at` | DateTimeField | Yes | — | — | index | — | Unit completion time |

### UserLessonProgress

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Source-of-truth lesson completion/mastery state for a user.
- **Notes:** Unique (user, lesson). Mastery rule (>=80% per Day 1) enforced in service layer.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `lesson` | ForeignKey(Lesson, PROTECT) | No | — | ForeignKey → Lesson | index | on_delete=PROTECT | Lesson tracked; preserved across content versions |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices not_started,in_progress,completed,mastered |
| `best_score_percent` | DecimalField(5,2) | Yes | — | — | — | — | Best exercise score; check 0–100 |
| `attempts_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `first_completed_at` | DateTimeField | Yes | — | — | index | — | First completion (XP idempotency anchor) |
| `last_studied_at` | DateTimeField | Yes | — | — | index | — | Most recent study |
| `content_version` | ForeignKey(CourseContentVersion, SET_NULL) | Yes | — | ForeignKey → CourseContentVersion | — | on_delete=SET_NULL | Version last studied |
| `client_progress_uuid` | UUIDField | Yes | — | — | index | — | Offline-created progress idempotency key |

### UserExerciseProgress

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Per-exercise best/latest state for a user (attempts remain the history).
- **Notes:** Unique (user, exercise). Derived from ExerciseAttempt; rebuildable.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `exercise` | ForeignKey(Exercise, PROTECT) | No | — | ForeignKey → Exercise | index | on_delete=PROTECT | Exercise tracked |
| `best_score_percent` | DecimalField(5,2) | Yes | — | — | — | — | Check 0–100 |
| `attempts_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `is_completed` | BooleanField | No | False | — | index | — | Default False |
| `last_attempt_at` | DateTimeField | Yes | — | — | index | — | Most recent attempt |

### UserLearningActivity

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Append-only learning activity record (study time, XP context, resume).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `activity_type` | CharField(max_length=32) | No | — | — | index | — | Choices lesson,exercise,review,listening,speaking,reading,writing,story,dialogue,assessment |
| `lesson` | ForeignKey(Lesson, SET_NULL) | Yes | — | ForeignKey → Lesson | index | on_delete=SET_NULL | Context lesson if any |
| `exercise` | ForeignKey(Exercise, SET_NULL) | Yes | — | ForeignKey → Exercise | index | on_delete=SET_NULL | Context exercise if any |
| `client_activity_uuid` | UUIDField | No | — | — | unique, index | — | Offline idempotency key |
| `started_at` | DateTimeField | No | — | — | index | — | Activity start |
| `ended_at` | DateTimeField | Yes | — | — | — | — | Activity end; check ended >= started |
| `duration_seconds` | PositiveIntegerField | No | — | — | — | — | Active study seconds (capped in service layer) |
| `xp_earned` | PositiveIntegerField | No | — | — | — | — | Mirror of XPTransaction total for this activity |
| `accuracy_percent` | DecimalField(5,2) | Yes | — | — | — | — | Check 0–100 |

### UserLearningGoal

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** User's daily/weekly learning goal configuration.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `goal_type` | CharField(max_length=24) | No | — | — | index | — | Choices daily_minutes,daily_lessons,daily_reviews,weekly_minutes |
| `target_value` | PositiveIntegerField | No | — | — | — | — | Check > 0 |
| `is_active` | BooleanField | No | True | — | index | — | Default True; one active goal per type (partial unique) |
| `starts_on` | DateField | No | — | — | — | — | Goal effective date |
| `ends_on` | DateField | Yes | — | — | — | — | Null = open-ended |

### DailyLearningPlan

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Generated personalized plan for one user on one local date.
- **Notes:** Unique (user, plan_date) WHERE status='active'.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `plan_date` | DateField | No | — | — | index | — | User-local date |
| `generated_at` | DateTimeField | No | — | — | — | — | Generation time |
| `generator_version` | CharField(max_length=32) | No | — | — | — | — | Plan algorithm version for reproducibility |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices active,completed,expired,superseded |
| `target_minutes` | PositiveIntegerField | No | — | — | — | — | Planned study minutes |

### DailyLearningTask

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** One task inside a daily plan (lesson, review set, skill practice).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `plan` | ForeignKey(DailyLearningPlan, CASCADE) | No | — | ForeignKey → DailyLearningPlan | index | on_delete=CASCADE | Related name tasks |
| `task_type` | CharField(max_length=24) | No | — | — | index | — | Choices lesson,review,vocabulary,listening,speaking,reading,writing,grammar,story,assessment |
| `lesson` | ForeignKey(Lesson, SET_NULL) | Yes | — | ForeignKey → Lesson | index | on_delete=SET_NULL | Target lesson if any |
| `exercise` | ForeignKey(Exercise, SET_NULL) | Yes | — | ForeignKey → Exercise | index | on_delete=SET_NULL | Target exercise if any |
| `target_count` | PositiveIntegerField | Yes | — | — | — | — | e.g. reviews due count |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Plan order |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices pending,completed,skipped,expired |
| `completed_at` | DateTimeField | Yes | — | — | index | — | Completion time |
| `xp_value` | PositiveIntegerField | No | — | — | — | — | Planned XP (actual award via XPTransaction) |

### LearningStatistics

- **Domain:** K. Learning Progress · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Daily learning aggregate per user (rebuildable from activity/attempts).
- **Notes:** Unique (user, stat_date). Aggregate cache with nightly reconciliation.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `stat_date` | DateField | No | — | — | index | — | User-local date |
| `study_seconds` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `lessons_completed` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `exercises_completed` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `reviews_done` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `xp_earned` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `accuracy_percent` | DecimalField(5,2) | Yes | — | — | — | — | Derived daily accuracy |


## Domain L. Gamification

### XPTransaction

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** MVP
- **Purpose:** Auditable XP ledger entry; balance is the sum of entries, never edited in place.
- **Notes:** Unique idempotency_key; append-only (no update/delete in application code).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `amount` | IntegerField | No | — | — | index | — | Signed; positive award, negative adjustment/reversal |
| `reason` | CharField(max_length=32) | No | — | — | index | — | Choices lesson_complete,exercise_complete,review_session,daily_goal,streak,achievement,challenge,rewarded_ad,admin_adjustment,reversal |
| `source_type` | CharField(max_length=32) | No | — | — | index | — | Originating entity type (lesson, exercise_attempt...) |
| `source_id` | UUIDField | No | — | — | index | — | Originating entity id |
| `idempotency_key` | CharField(max_length=128) | No | — | — | unique, index | — | Unique; prevents duplicate XP for same completed activity |
| `balance_after` | IntegerField | No | — | — | — | — | Running balance snapshot after entry (check >= 0 in service layer) |
| `metadata` | JSONField | No | — | — | — | — | Award context (multiplier, cap applied); no PII |
| `reverses` | ForeignKey(XPTransaction, SET_NULL) | Yes | — | ForeignKey → XPTransaction | index | on_delete=SET_NULL | Original entry when reason=reversal |

### Achievement

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** MVP
- **Purpose:** Achievement definition with unlock criteria.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=64) | No | — | — | unique, index | — | Stable unique code |
| `title` | CharField(max_length=160) | No | — | — | — | — | Display title |
| `description` | TextField | No | — | — | — | — | How to earn it |
| `criteria` | JSONField | No | — | — | — | — | Machine-readable criteria (validated schema) |
| `xp_reward` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `icon_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Badge artwork |
| `is_active` | BooleanField | No | True | — | index | — | Default True |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Display order |

### UserAchievement

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** MVP
- **Purpose:** Achievement unlocked by a user (once).
- **Notes:** Unique (user, achievement).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `achievement` | ForeignKey(Achievement, PROTECT) | No | — | ForeignKey → Achievement | index | on_delete=PROTECT | Unlocked achievement |
| `unlocked_at` | DateTimeField | No | — | — | index | — | Unlock time |
| `progress_snapshot` | JSONField | No | — | — | — | — | Criteria values at unlock, for audit/display |

### Badge

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Phase 2
- **Purpose:** Collectible badge definition (may tier by level).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=64) | No | — | — | unique, index | — | Stable unique code |
| `title` | CharField(max_length=160) | No | — | — | — | — | Display title |
| `description` | TextField | Yes | — | — | — | — | How to earn it |
| `tier` | CharField(max_length=16) | No | — | — | index | — | Choices bronze,silver,gold,platinum,none |
| `icon_media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Artwork |
| `is_active` | BooleanField | No | True | — | index | — | Default True |

### UserBadge

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Phase 2
- **Purpose:** Badge earned by a user.
- **Notes:** Unique (user, badge) unless repeatable badges are introduced by ADR.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `badge` | ForeignKey(Badge, PROTECT) | No | — | ForeignKey → Badge | index | on_delete=PROTECT | Earned badge |
| `earned_at` | DateTimeField | No | — | — | index | — | Earn time |
| `source_type` | CharField(max_length=32) | Yes | — | — | — | — | Originating activity type |
| `source_id` | UUIDField | Yes | — | — | — | — | Originating activity id |

### Streak

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** MVP
- **Purpose:** User learning streak state with freeze support.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name streak |
| `current_length` | PositiveIntegerField | No | 0 (days) | — | — | — | Default 0 (days) |
| `longest_length` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `last_active_date` | DateField | Yes | — | — | index | — | Last qualifying user-local date |
| `freeze_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0; available freezes |
| `freeze_used_dates` | JSONField | No | — | — | — | — | Dates freezes were consumed (audit/display) |
| `timezone` | CharField(max_length=64) | No | — | — | — | — | Streak day-boundary timezone snapshot |

### League

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Future Expansion
- **Purpose:** League tier definition (Bronze...Diamond).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=32) | No | — | — | unique, index | — | Stable unique code |
| `name` | CharField(max_length=80) | No | — | — | — | — | Display name |
| `tier_order` | PositiveIntegerField | No | — | — | unique, index | — | Promotion ordering |
| `promotion_count` | PositiveIntegerField | No | — | — | — | — | Members promoted per season |
| `demotion_count` | PositiveIntegerField | No | — | — | — | — | Members demoted per season |

### LeagueSeason

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Future Expansion
- **Purpose:** Time-boxed league competition period.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `name` | CharField(max_length=120) | No | — | — | — | — | Season label |
| `starts_at` | DateTimeField | No | — | — | index | — | Season start (UTC) |
| `ends_at` | DateTimeField | No | — | — | index | — | Check ends > starts |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices scheduled,active,finalizing,completed |

### LeagueMembership

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Future Expansion
- **Purpose:** User's league group membership and season XP.
- **Notes:** Unique (user, season).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Member (opt-in only) |
| `league` | ForeignKey(League, PROTECT) | No | — | ForeignKey → League | index | on_delete=PROTECT | Tier |
| `season` | ForeignKey(LeagueSeason, CASCADE) | No | — | ForeignKey → LeagueSeason | index | on_delete=CASCADE | Season |
| `group_key` | CharField(max_length=64) | No | — | — | index | — | Cohort/group within tier+season |
| `season_xp` | PositiveIntegerField | No | 0 | — | — | — | Default 0; derived from XPTransaction in window |
| `final_rank` | PositiveIntegerField | Yes | — | — | index | — | Set at finalization |
| `joined_at` | DateTimeField | No | now | — | — | — | Default now |

### Challenge

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Phase 2
- **Purpose:** Daily/weekly challenge definition.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=64) | No | — | — | unique, index | — | Stable unique code |
| `title` | CharField(max_length=160) | No | — | — | — | — | Display title |
| `description` | TextField | Yes | — | — | — | — | Challenge instructions |
| `challenge_type` | CharField(max_length=24) | No | — | — | index | — | Choices daily,weekly,event |
| `criteria` | JSONField | No | — | — | — | — | Machine-readable goal (validated schema) |
| `xp_reward` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `starts_at` | DateTimeField | No | — | — | index | — | Window start |
| `ends_at` | DateTimeField | No | — | — | index | — | Check ends > starts |
| `is_active` | BooleanField | No | True | — | index | — | Default True |

### ChallengeParticipation

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Phase 2
- **Purpose:** User progress in a challenge.
- **Notes:** Unique (user, challenge).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Participant |
| `challenge` | ForeignKey(Challenge, CASCADE) | No | — | ForeignKey → Challenge | index | on_delete=CASCADE | Challenge joined |
| `progress_value` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `target_value` | PositiveIntegerField | No | — | — | — | — | Snapshot of criteria target |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices active,completed,expired |
| `completed_at` | DateTimeField | Yes | — | — | index | — | Completion time |
| `reward_transaction` | ForeignKey(XPTransaction, SET_NULL) | Yes | — | ForeignKey → XPTransaction | index | on_delete=SET_NULL | XP award entry, prevents double reward |

### LeaderboardSnapshot

- **Domain:** L. Gamification · **Django app:** `gamification` · **Phase:** Future Expansion
- **Purpose:** Periodic leaderboard materialization for fast reads (derived, disposable).
- **Notes:** Unique (scope, scope_key, period, snapshot_at, user). Rebuilt by Celery; never source of truth.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `scope` | CharField(max_length=32) | No | — | — | index | — | Choices global,country,league_group,friends |
| `scope_key` | CharField(max_length=128) | No | — | — | index | — | Group identifier within scope |
| `period` | CharField(max_length=24) | No | — | — | index | — | Choices daily,weekly,monthly,season,all_time |
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Ranked user (visibility rules applied at read) |
| `rank` | PositiveIntegerField | No | — | — | index | — | Position in snapshot |
| `xp_value` | PositiveIntegerField | No | — | — | — | — | XP in period |
| `snapshot_at` | DateTimeField | No | — | — | index | — | Materialization time |


## Domain M. Subscription and Monetization

### SubscriptionPlan

- **Domain:** M. Subscription and Monetization · **Django app:** `subscriptions` · **Phase:** MVP
- **Purpose:** Purchasable plan/product catalog (free/premium monthly/yearly/one-time packs).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=64) | No | — | — | unique, index | — | Internal stable code |
| `name` | CharField(max_length=120) | No | — | — | — | — | Display name |
| `plan_type` | CharField(max_length=24) | No | — | — | index | — | Choices free,premium_subscription,one_time_pack |
| `billing_period` | CharField(max_length=16) | No | — | — | index | — | Choices none,monthly,yearly,lifetime |
| `price_amount` | DecimalField(12,2) | Yes | — | — | — | — | Display/reference price; store price is authoritative |
| `currency_code` | CharField(max_length=3) | Yes | — | — | — | — | ISO 4217; required when price_amount set |
| `google_product_id` | CharField(max_length=128) | Yes | — | — | index | — | Play product id; unique when set |
| `apple_product_id` | CharField(max_length=128) | Yes | — | — | index | — | App Store product id; unique when set |
| `trial_days` | PositiveIntegerField | No | 0 | — | — | — | Default 0; trial policy TBD |
| `is_active` | BooleanField | No | True | — | index | — | Default True |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Paywall order |

### Subscription

- **Domain:** M. Subscription and Monetization · **Django app:** `subscriptions` · **Phase:** MVP
- **Purpose:** A user's subscription state as validated by the backend from store data.
- **Notes:** Unique (store, store_subscription_id). Client-reported status is never trusted.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Subscriber |
| `plan` | ForeignKey(SubscriptionPlan, PROTECT) | No | — | ForeignKey → SubscriptionPlan | index | on_delete=PROTECT | Plan subscribed |
| `store` | CharField(max_length=16) | No | — | — | index | — | Choices google_play,app_store,manual |
| `store_subscription_id` | CharField(max_length=255) | No | — | — | index | — | Store subscription/purchase token reference (hashed where required) |
| `status` | CharField(max_length=24) | No | — | — | index | — | Choices trialing,active,grace_period,on_hold,paused,cancelled,expired,revoked |
| `started_at` | DateTimeField | No | — | — | — | — | Subscription start |
| `current_period_start` | DateTimeField | Yes | — | — | — | — | Current billing period start |
| `current_period_end` | DateTimeField | Yes | — | — | index | — | Expiry/renewal boundary; entitlement checks use this |
| `cancelled_at` | DateTimeField | Yes | — | — | — | — | Cancellation request time (access may continue to period end) |
| `auto_renew` | BooleanField | No | — | — | — | — | Store-reported renewal state |
| `last_verified_at` | DateTimeField | Yes | — | — | index | — | Last server-side store verification |

### SubscriptionTransaction

- **Domain:** M. Subscription and Monetization · **Django app:** `subscriptions` · **Phase:** MVP
- **Purpose:** Store transaction/notification ledger for subscriptions and purchases.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `subscription` | ForeignKey(Subscription, SET_NULL) | Yes | — | ForeignKey → Subscription | index | on_delete=SET_NULL | Related subscription if any |
| `user` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | index | on_delete=SET_NULL | Buyer; retained for finance/audit after deletion per retention policy |
| `store` | CharField(max_length=16) | No | — | — | index | — | Choices google_play,app_store,manual |
| `store_transaction_id` | CharField(max_length=255) | No | — | — | unique, index | — | Unique store transaction id; idempotency anchor |
| `transaction_type` | CharField(max_length=32) | No | — | — | index | — | Choices purchase,renewal,refund,revocation,chargeback,expiry,restore |
| `amount` | DecimalField(12,2) | Yes | — | — | — | — | Store-reported amount; no card details ever |
| `currency_code` | CharField(max_length=3) | Yes | — | — | — | — | ISO 4217 |
| `occurred_at` | DateTimeField | No | — | — | index | — | Store event time |
| `raw_payload_reference` | CharField(max_length=255) | Yes | — | — | — | — | Object key for raw store payload if retained |
| `processed_at` | DateTimeField | Yes | — | — | index | — | Webhook/verification processing time |

### PurchaseReceipt

- **Domain:** M. Subscription and Monetization · **Django app:** `subscriptions` · **Phase:** MVP
- **Purpose:** Client-submitted purchase proof pending/after server verification.
- **Notes:** Unique (store, receipt_reference) prevents receipt replay across accounts.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Submitting user |
| `store` | CharField(max_length=16) | No | — | — | index | — | Choices google_play,app_store |
| `product_id` | CharField(max_length=128) | No | — | — | index | — | Store product id claimed |
| `receipt_reference` | CharField(max_length=512) | No | — | — | index | — | Hashed token/receipt reference; raw receipt in restricted storage if needed |
| `verification_status` | CharField(max_length=24) | No | — | — | index | — | Choices pending,verified,rejected,duplicate |
| `verified_at` | DateTimeField | Yes | — | — | index | — | Verification completion |
| `rejection_reason` | CharField(max_length=255) | Yes | — | — | — | — | Safe internal reason code/text |
| `transaction` | ForeignKey(SubscriptionTransaction, SET_NULL) | Yes | — | ForeignKey → SubscriptionTransaction | index | on_delete=SET_NULL | Resulting ledger entry |

### Entitlement

- **Domain:** M. Subscription and Monetization · **Django app:** `subscriptions` · **Phase:** MVP
- **Purpose:** Named access right granted by plans/packs (e.g. premium_all, course_pack_x).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=64) | No | — | — | unique, index | — | Stable unique code |
| `name` | CharField(max_length=120) | No | — | — | — | — | Display name |
| `description` | TextField | Yes | — | — | — | — | Scope of access |
| `plans` | ManyToManyField(SubscriptionPlan) | No | — | ManyToManyField → SubscriptionPlan | — | — | Plans granting this entitlement |
| `is_active` | BooleanField | No | True | — | index | — | Default True |

### PremiumFeature

- **Domain:** M. Subscription and Monetization · **Django app:** `subscriptions` · **Phase:** MVP
- **Purpose:** Feature gate definition mapped to the entitlement that unlocks it.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=64) | No | — | — | unique, index | — | Stable feature key used by API/client |
| `name` | CharField(max_length=120) | No | — | — | — | — | Display name |
| `required_entitlement` | ForeignKey(Entitlement, PROTECT) | No | — | ForeignKey → Entitlement | index | on_delete=PROTECT | Entitlement needed; free features have no row or free entitlement |
| `gate_type` | CharField(max_length=24) | No | — | — | index | — | Choices hard,soft_limit,quota |
| `free_limit` | PositiveIntegerField | Yes | — | — | — | — | Quota for soft_limit/quota gates |
| `is_active` | BooleanField | No | True | — | index | — | Default True |

### UserEntitlement

- **Domain:** M. Subscription and Monetization · **Django app:** `subscriptions` · **Phase:** MVP
- **Purpose:** Effective entitlement grant for a user with validity window (server-authoritative).
- **Notes:** Index (user, entitlement, expires_at) for entitlement checks.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Grantee |
| `entitlement` | ForeignKey(Entitlement, PROTECT) | No | — | ForeignKey → Entitlement | index | on_delete=PROTECT | Right granted |
| `source` | CharField(max_length=24) | No | — | — | index | — | Choices subscription,one_time_purchase,manual,promotion,rewarded_ad |
| `source_reference` | CharField(max_length=255) | Yes | — | — | — | — | Subscription/transaction id reference |
| `starts_at` | DateTimeField | No | — | — | index | — | Validity start |
| `expires_at` | DateTimeField | Yes | — | — | index | — | Null = lifetime; checked on every gated request (cached in Redis) |
| `revoked_at` | DateTimeField | Yes | — | — | index | — | Refund/revocation/admin removal |
| `granted_at` | DateTimeField | No | now | — | — | — | Default now |

### AdvertisementPlacement

- **Domain:** M. Subscription and Monetization · **Django app:** `advertisements` · **Phase:** MVP
- **Purpose:** Allow-listed AdMob placement policy. HomeScreen placement is impossible by constraint (BR-ADS-01).
- **Notes:** DB check constraint: screen <> 'home_screen' AND placement_key NOT LIKE 'home%'. No runtime mechanism can create a HomeScreen placement.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `placement_key` | CharField(max_length=64) | No | — | — | unique, index | — | Allow-listed key, e.g. lesson_complete_interstitial, review_rewarded |
| `screen` | CharField(max_length=64) | No | — | — | index | — | Screen key; CHECK screen != 'home_screen' (BR-ADS-01) |
| `ad_format` | CharField(max_length=24) | No | — | — | index | — | Choices banner,interstitial,rewarded,native,app_open |
| `ad_unit_id` | CharField(max_length=128) | Yes | — | — | — | — | AdMob unit id (config, not a secret) |
| `frequency_cap_per_day` | PositiveIntegerField | Yes | — | — | — | — | Per-user daily cap |
| `min_interval_seconds` | PositiveIntegerField | Yes | — | — | — | — | Minimum gap between impressions |
| `eligible_tiers` | JSONField | No | — | — | — | — | Tiers shown ads (free only by default; premium ad-free) |
| `is_active` | BooleanField | No | True | — | index | — | Default True; kill switch per placement |

### AdvertisementEvent

- **Domain:** M. Subscription and Monetization · **Django app:** `advertisements` · **Phase:** MVP
- **Purpose:** Ad lifecycle event for caps, analytics, and abuse detection (high volume).
- **Notes:** Partitioning candidate by month at scale; retention-limited.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | index | on_delete=SET_NULL | Viewer; null for guest/aggregated |
| `placement` | ForeignKey(AdvertisementPlacement, PROTECT) | No | — | ForeignKey → AdvertisementPlacement | index | on_delete=PROTECT | Placement served |
| `event_type` | CharField(max_length=24) | No | — | — | index | — | Choices requested,loaded,impression,click,reward_earned,failed,closed |
| `client_event_uuid` | UUIDField | No | — | — | unique, index | — | Idempotency key from client |
| `ad_network` | CharField(max_length=32) | No | admob | — | — | — | Default admob |
| `revenue_micros` | IntegerField | Yes | — | — | — | — | Estimated revenue in micros if reported; finance-grade data stays in AdMob |
| `occurred_at` | DateTimeField | No | — | — | index | — | Event time |

### RewardedAdReward

- **Domain:** M. Subscription and Monetization · **Django app:** `advertisements` · **Phase:** MVP
- **Purpose:** Reward granted for a completed rewarded ad, idempotent and capped.
- **Notes:** Daily caps enforced in service layer + counted via index (user, granted_at).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Reward recipient |
| `placement` | ForeignKey(AdvertisementPlacement, PROTECT) | No | — | ForeignKey → AdvertisementPlacement | index | on_delete=PROTECT | Rewarded placement |
| `ad_event` | OneToOneField(AdvertisementEvent, PROTECT) | No | — | OneToOneField → AdvertisementEvent | unique | on_delete=PROTECT | Reward-earned event; one reward per event |
| `reward_type` | CharField(max_length=32) | No | — | — | index | — | Choices xp,premium_time,extra_review,freeze |
| `reward_amount` | PositiveIntegerField | No | — | — | — | — | Amount granted |
| `idempotency_key` | CharField(max_length=128) | No | — | — | unique, index | — | Unique; prevents double-grant on retry |
| `granted_at` | DateTimeField | No | — | — | index | — | Grant time |
| `expires_at` | DateTimeField | Yes | — | — | index | — | For time-boxed rewards |


## Domain N. Teacher and Learning Resources

### TeacherProfile

- **Domain:** N. Teacher and Learning Resources · **Django app:** `teacher_resources` · **Phase:** Phase 2
- **Purpose:** Teacher identity/credentials extending a user with teacher role.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name teacher_profile |
| `bio` | TextField | Yes | — | — | — | — | Teacher biography |
| `qualifications` | TextField | Yes | — | — | — | — | Credentials summary |
| `specializations` | JSONField | No | — | — | — | — | Skill/level specializations list |
| `is_verified` | BooleanField | No | False | — | index | — | Default False; verification workflow in service layer |
| `verified_at` | DateTimeField | Yes | — | — | — | — | Verification time |

### TeacherResource

- **Domain:** N. Teacher and Learning Resources · **Django app:** `teacher_resources` · **Phase:** Phase 2
- **Purpose:** Teacher-only material (worksheet, guide, printable) with restricted access.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `title` | CharField(max_length=200) | No | — | — | — | — | Resource title |
| `resource_type` | CharField(max_length=32) | No | — | — | index | — | Choices worksheet,guide,slides,printable,audio,video,other |
| `course` | ForeignKey(Course, SET_NULL) | Yes | — | ForeignKey → Course | index | on_delete=SET_NULL | Related course |
| `lesson` | ForeignKey(Lesson, SET_NULL) | Yes | — | ForeignKey → Lesson | index | on_delete=SET_NULL | Related lesson |
| `media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | File reference in restricted bucket |
| `body` | TextField | Yes | — | — | — | — | Inline content if not a file |
| `visibility` | CharField(max_length=24) | No | — | — | index | — | Choices teacher_only,verified_teacher,admin_only; never student |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `created_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Author |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable |

### LessonPlan

- **Domain:** N. Teacher and Learning Resources · **Django app:** `teacher_resources` · **Phase:** Phase 2
- **Purpose:** Teacher lesson plan for a lesson/unit.
- **Notes:** Check: at least one of lesson/unit set.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lesson` | ForeignKey(Lesson, CASCADE) | Yes | — | ForeignKey → Lesson | index | on_delete=CASCADE | Planned lesson |
| `unit` | ForeignKey(Unit, CASCADE) | Yes | — | ForeignKey → Unit | index | on_delete=CASCADE | Planned unit if not lesson-specific |
| `title` | CharField(max_length=200) | No | — | — | — | — | Plan title |
| `objectives` | TextField | Yes | — | — | — | — | Teaching objectives |
| `duration_minutes` | PositiveIntegerField | Yes | — | — | — | — | Planned class duration |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `created_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Author |

### LessonPlanSection

- **Domain:** N. Teacher and Learning Resources · **Django app:** `teacher_resources` · **Phase:** Phase 2
- **Purpose:** Timed section/stage inside a lesson plan.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lesson_plan` | ForeignKey(LessonPlan, CASCADE) | No | — | ForeignKey → LessonPlan | index | on_delete=CASCADE | Related name sections |
| `stage` | CharField(max_length=32) | No | — | — | index | — | Choices warm_up,presentation,practice,production,assessment,homework |
| `title` | CharField(max_length=200) | Yes | — | — | — | — | Section heading |
| `instructions` | TextField | Yes | — | — | — | — | Teacher instructions (teacher-only) |
| `duration_minutes` | PositiveIntegerField | Yes | — | — | — | — | Stage duration |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Teaching order |

### AnswerKey

- **Domain:** N. Teacher and Learning Resources · **Django app:** `teacher_resources` · **Phase:** Phase 2
- **Purpose:** Teacher-facing answer key document for a lesson/assessment (distinct from server grading keys).
- **Notes:** Check: at least one of lesson/assessment set. Never serialized to student roles.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `lesson` | ForeignKey(Lesson, CASCADE) | Yes | — | ForeignKey → Lesson | index | on_delete=CASCADE | Lesson covered |
| `assessment` | ForeignKey(Assessment, CASCADE) | Yes | — | ForeignKey → Assessment | index | on_delete=CASCADE | Assessment covered |
| `title` | CharField(max_length=200) | No | — | — | — | — | Document title |
| `body` | TextField | Yes | — | — | — | — | Answer key content; teacher-only visibility enforced |
| `media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | File reference in restricted bucket |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |

### TeacherCourseAccess

- **Domain:** N. Teacher and Learning Resources · **Django app:** `teacher_resources` · **Phase:** Phase 2
- **Purpose:** Grant of teacher access to a course's teacher materials.
- **Notes:** Unique (teacher, course) WHERE revoked_at IS NULL.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `teacher` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Teacher granted (must hold teacher role) |
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Course accessed |
| `access_level` | CharField(max_length=24) | No | — | — | index | — | Choices view,assign,manage |
| `granted_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Granting admin |
| `granted_at` | DateTimeField | No | now | — | — | — | Default now |
| `revoked_at` | DateTimeField | Yes | — | — | index | — | Null while active |


## Domain O. Community

### CommunityPost

- **Domain:** O. Community · **Django app:** `community` · **Phase:** Future Expansion
- **Purpose:** User post in moderated community feed (opt-in, Phase 3 per Day 1).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `author` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Post author |
| `body` | TextField | No | — | — | — | — | Post text; length-capped in validation |
| `media` | ForeignKey(MediaAsset, SET_NULL) | Yes | — | ForeignKey → MediaAsset | — | on_delete=SET_NULL | Optional attachment (moderated) |
| `category` | CharField(max_length=48) | No | — | — | index | — | Topic/community key |
| `cefr_level` | CharField(max_length=8) | Yes | — | — | index | — | Optional level tag A0–C2 |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices published,hidden,removed,pending_review |
| `like_count` | PositiveIntegerField | No | — | — | — | — | Cached counter, reconciled from PostReaction |
| `comment_count` | PositiveIntegerField | No | — | — | — | — | Cached counter |
| `edited_at` | DateTimeField | Yes | — | — | — | — | Last edit time |
| `deleted_at` | DateTimeField | Yes | — | — | index | — | Soft delete for moderation/audit |

### PostComment

- **Domain:** O. Community · **Django app:** `community` · **Phase:** Future Expansion
- **Purpose:** Comment on a community post (single-level threading in v1 design).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `post` | ForeignKey(CommunityPost, CASCADE) | No | — | ForeignKey → CommunityPost | index | on_delete=CASCADE | Related name comments |
| `author` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Comment author |
| `parent_comment` | ForeignKey(PostComment, CASCADE) | Yes | — | ForeignKey → PostComment | index | on_delete=CASCADE | Optional reply parent (depth capped in service layer) |
| `body` | TextField | No | — | — | — | — | Comment text |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices published,hidden,removed,pending_review |
| `like_count` | PositiveIntegerField | No | — | — | — | — | Cached counter |
| `deleted_at` | DateTimeField | Yes | — | — | index | — | Soft delete |

### PostReaction

- **Domain:** O. Community · **Django app:** `community` · **Phase:** Future Expansion
- **Purpose:** Reaction (like/helpful/celebrate) to a post or comment.
- **Notes:** Check exactly one target; unique (user, post, reaction_type) and (user, comment, reaction_type) partial uniques.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Reacting user |
| `post` | ForeignKey(CommunityPost, CASCADE) | Yes | — | ForeignKey → CommunityPost | index | on_delete=CASCADE | Target post |
| `comment` | ForeignKey(PostComment, CASCADE) | Yes | — | ForeignKey → PostComment | index | on_delete=CASCADE | Target comment |
| `reaction_type` | CharField(max_length=24) | No | — | — | index | — | Choices like,helpful,celebrate,insightful |

### PostBookmark

- **Domain:** O. Community · **Django app:** `community` · **Phase:** Future Expansion
- **Purpose:** User bookmark of a community post.
- **Notes:** Unique (user, post).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Bookmark owner (private) |
| `post` | ForeignKey(CommunityPost, CASCADE) | No | — | ForeignKey → CommunityPost | index | on_delete=CASCADE | Bookmarked post |

### UserFollow

- **Domain:** O. Community · **Django app:** `community` · **Phase:** Future Expansion
- **Purpose:** Follow relationship between users (opt-in, block-aware in service layer).
- **Notes:** Unique (follower, followed); check follower != followed.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `follower` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Following user |
| `followed` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Followed user |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices active,blocked,muted |

### CommunityReport

- **Domain:** O. Community · **Django app:** `community` · **Phase:** Future Expansion
- **Purpose:** User report of post/comment/user for moderation.
- **Notes:** Check: at least one target set. Child-safety reports prioritized in moderation queue.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `reporter` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | index | on_delete=SET_NULL | Reporter; retained anonymized if account deleted |
| `post` | ForeignKey(CommunityPost, CASCADE) | Yes | — | ForeignKey → CommunityPost | index | on_delete=CASCADE | Reported post |
| `comment` | ForeignKey(PostComment, CASCADE) | Yes | — | ForeignKey → PostComment | index | on_delete=CASCADE | Reported comment |
| `reported_user` | ForeignKey(User, CASCADE) | Yes | — | ForeignKey → User | index | on_delete=CASCADE | Reported account |
| `reason` | CharField(max_length=32) | No | — | — | index | — | Choices spam,harassment,inappropriate,misinformation,child_safety,other |
| `details` | TextField | Yes | — | — | — | — | Reporter details |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices open,reviewing,actioned,dismissed |
| `reviewed_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Moderator |
| `reviewed_at` | DateTimeField | Yes | — | — | index | — | Decision time |

### ModerationAction

- **Domain:** O. Community · **Django app:** `community` · **Phase:** Future Expansion
- **Purpose:** Auditable moderation decision/action.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `report` | ForeignKey(CommunityReport, SET_NULL) | Yes | — | ForeignKey → CommunityReport | index | on_delete=SET_NULL | Originating report if any |
| `moderator` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Acting moderator/admin |
| `action_type` | CharField(max_length=32) | No | — | — | index | — | Choices hide_content,remove_content,warn_user,suspend_user,ban_user,dismiss_report,restore_content |
| `target_type` | CharField(max_length=32) | No | — | — | index | — | Choices post,comment,user |
| `target_id` | UUIDField | No | — | — | index | — | Target entity id |
| `reason` | TextField | Yes | — | — | — | — | Internal rationale |
| `expires_at` | DateTimeField | Yes | — | — | index | — | For temporary suspensions |


## Domain P. Notifications

### Notification

- **Domain:** P. Notifications · **Django app:** `notifications` · **Phase:** MVP
- **Purpose:** In-app notification record for a user.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Recipient |
| `notification_type` | CharField(max_length=32) | No | — | — | index | — | Choices daily_reminder,streak_reminder,review_reminder,course_announcement,subscription,achievement,system |
| `title` | CharField(max_length=200) | No | — | — | — | — | Localized at send time or via template key |
| `body` | TextField | No | — | — | — | — | Notification body |
| `deep_link` | CharField(max_length=255) | Yes | — | — | — | — | GoRouter path, validated allow-list |
| `data` | JSONField | No | — | — | — | — | Routing/metadata payload; no sensitive data |
| `read_at` | DateTimeField | Yes | — | — | index | — | Null until read |
| `expires_at` | DateTimeField | Yes | — | — | index | — | Auto-cleanup boundary |

### NotificationPreference

- **Domain:** P. Notifications · **Django app:** `notifications` · **Phase:** MVP
- **Purpose:** Per-user notification opt-ins and quiet hours.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name notification_preference |
| `daily_reminder_enabled` | BooleanField | No | False (opt-in) | — | — | — | Default False (opt-in) |
| `streak_reminder_enabled` | BooleanField | No | False | — | — | — | Default False |
| `review_reminder_enabled` | BooleanField | No | False | — | — | — | Default False |
| `announcements_enabled` | BooleanField | No | False | — | — | — | Default False |
| `marketing_enabled` | BooleanField | No | False | — | — | — | Default False; separate consent |
| `quiet_hours_start` | TimeField | Yes | — | — | — | — | Local quiet-hours start |
| `quiet_hours_end` | TimeField | Yes | — | — | — | — | Local quiet-hours end |
| `reminder_time` | TimeField | Yes | — | — | — | — | Preferred daily reminder local time |

### NotificationDelivery

- **Domain:** P. Notifications · **Django app:** `notifications` · **Phase:** MVP
- **Purpose:** Delivery attempt/outcome per channel for a notification.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `notification` | ForeignKey(Notification, CASCADE) | No | — | ForeignKey → Notification | index | on_delete=CASCADE | Related name deliveries |
| `channel` | CharField(max_length=16) | No | — | — | index | — | Choices push,email,in_app |
| `device` | ForeignKey(UserDevice, SET_NULL) | Yes | — | ForeignKey → UserDevice | index | on_delete=SET_NULL | Target device for push |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices queued,sent,delivered,failed,bounced,suppressed |
| `provider_message_id` | CharField(max_length=255) | Yes | — | — | — | — | FCM/email provider id |
| `failure_reason` | CharField(max_length=255) | Yes | — | — | — | — | Safe failure code |
| `attempted_at` | DateTimeField | No | — | — | index | — | Attempt time |
| `delivered_at` | DateTimeField | Yes | — | — | index | — | Confirmed delivery if reported |

### PushNotificationToken

- **Domain:** P. Notifications · **Django app:** `notifications` · **Phase:** MVP
- **Purpose:** FCM/APNs device token lifecycle record.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Token owner |
| `device` | ForeignKey(UserDevice, CASCADE) | No | — | ForeignKey → UserDevice | index | on_delete=CASCADE | Device registered |
| `token` | CharField(max_length=512) | No | — | — | unique, index | — | Unique push token; treated as sensitive, never logged |
| `platform` | CharField(max_length=16) | No | — | — | index | — | Choices android,ios |
| `is_active` | BooleanField | No | True | — | index | — | Default True; deactivated on provider invalid-token feedback |
| `last_used_at` | DateTimeField | Yes | — | — | index | — | Last successful send |
| `revoked_at` | DateTimeField | Yes | — | — | index | — | Logout/uninstall/invalid revocation |


## Domain Q. Analytics

### LearningEvent

- **Domain:** Q. Analytics · **Django app:** `analytics` · **Phase:** MVP
- **Purpose:** Append-only product/learning event with minimized properties (high volume).
- **Notes:** Monthly partitioning candidate; raw retention limited, aggregates retained longer.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | index | on_delete=SET_NULL | Actor; null/anonymized after deletion per retention policy |
| `event_name` | CharField(max_length=64) | No | — | — | index | — | Versioned event taxonomy name |
| `event_version` | PositiveIntegerField | No | — | — | — | — | Schema version of properties |
| `session_id` | UUIDField | Yes | — | — | index | — | Client session correlation |
| `properties` | JSONField | No | — | — | — | — | Allow-listed properties only; no free-text PII, no answer content |
| `occurred_at` | DateTimeField | No | — | — | index | — | Client event time (validated) |
| `received_at` | DateTimeField | No | — | — | index | — | Server receipt time |
| `platform` | CharField(max_length=16) | Yes | — | — | — | — | Client platform |

### UserActivitySummary

- **Domain:** Q. Analytics · **Django app:** `analytics` · **Phase:** Phase 2
- **Purpose:** Daily per-user engagement aggregate (derived).
- **Notes:** Unique (user, stat_date). Rebuildable from LearningEvent/activity.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Subject user |
| `stat_date` | DateField | No | — | — | index | — | User-local date |
| `sessions_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `active_seconds` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `lessons_completed` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `exercises_attempted` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `reviews_done` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |
| `xp_earned` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |

### CourseAnalytics

- **Domain:** Q. Analytics · **Django app:** `analytics` · **Phase:** Phase 2
- **Purpose:** Daily course-level aggregate for staff reporting.
- **Notes:** Unique (course, stat_date).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `course` | ForeignKey(Course, CASCADE) | No | — | ForeignKey → Course | index | on_delete=CASCADE | Course measured |
| `stat_date` | DateField | No | — | — | index | — | UTC reporting date |
| `enrollments` | PositiveIntegerField | No | — | — | — | — | New enrollments |
| `active_learners` | PositiveIntegerField | No | — | — | — | — | Distinct active users |
| `lessons_completed` | PositiveIntegerField | No | — | — | — | — | Completions |
| `completion_rate_percent` | DecimalField(5,2) | Yes | — | — | — | — | Derived cohort metric |
| `average_score_percent` | DecimalField(5,2) | Yes | — | — | — | — | Derived accuracy |

### ContentAnalytics

- **Domain:** Q. Analytics · **Django app:** `analytics` · **Phase:** Phase 2
- **Purpose:** Daily content-item performance aggregate (difficulty/quality signals).
- **Notes:** Unique (content_type, content_id, stat_date).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `content_type` | CharField(max_length=32) | No | — | — | index | — | Choices lesson,exercise,question,vocabulary,story,dialogue |
| `content_id` | UUIDField | No | — | — | index | — | Item measured |
| `stat_date` | DateField | No | — | — | index | — | UTC reporting date |
| `attempts` | PositiveIntegerField | No | — | — | — | — | Attempts/views |
| `correct_percent` | DecimalField(5,2) | Yes | — | — | — | — | Accuracy where applicable |
| `average_duration_seconds` | PositiveIntegerField | Yes | — | — | — | — | Engagement signal |
| `drop_off_count` | PositiveIntegerField | No | — | — | — | — | Abandonments |


## Domain R. Offline Synchronization

### SyncOperation

- **Domain:** R. Offline Synchronization · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Server receipt of one client outbox operation; duplicate prevention and audit.
- **Notes:** Payload itself is applied to domain tables; only hash/metadata retained here (retention-limited).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Syncing user |
| `device` | ForeignKey(UserDevice, SET_NULL) | Yes | — | ForeignKey → UserDevice | index | on_delete=SET_NULL | Originating device |
| `client_operation_uuid` | UUIDField | No | — | — | unique, index | — | Client-generated idempotency key; unique |
| `operation_type` | CharField(max_length=48) | No | — | — | index | — | Choices lesson_progress,exercise_attempt,review_answer,activity,bookmark,settings_update |
| `entity_type` | CharField(max_length=48) | No | — | — | index | — | Target entity type |
| `entity_id` | UUIDField | Yes | — | — | index | — | Target entity id if known |
| `payload_hash` | CharField(max_length=64) | No | — | — | index | — | SHA-256 of payload for duplicate/conflict detection |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices received,applied,rejected,conflict,duplicate |
| `conflict_detail` | JSONField | No | — | — | — | — | Resolution detail when status=conflict |
| `client_created_at` | DateTimeField | No | — | — | — | — | Offline creation time |
| `applied_at` | DateTimeField | Yes | — | — | index | — | Server application time |
| `retry_count` | PositiveIntegerField | No | 0 | — | — | — | Default 0 |

### SyncCheckpoint

- **Domain:** R. Offline Synchronization · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Per-device sync cursor for incremental download of server changes.
- **Notes:** Unique (user, device, scope).

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `device` | ForeignKey(UserDevice, CASCADE) | No | — | ForeignKey → UserDevice | index | on_delete=CASCADE | Device cursor |
| `scope` | CharField(max_length=48) | No | — | — | index | — | Choices progress,entitlements,content_catalog,notifications,settings |
| `cursor` | CharField(max_length=255) | No | — | — | — | — | Opaque server cursor (timestamp+id encoded) |
| `last_synced_at` | DateTimeField | No | — | — | index | — | Last successful sync |

### ContentDownload

- **Domain:** R. Offline Synchronization · **Django app:** `lessons` · **Phase:** MVP
- **Purpose:** Record of an offline content pack downloaded to a device.
- **Notes:** Check: at least one of course/lesson set.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Downloader |
| `device` | ForeignKey(UserDevice, CASCADE) | No | — | ForeignKey → UserDevice | index | on_delete=CASCADE | Target device |
| `course` | ForeignKey(Course, CASCADE) | Yes | — | ForeignKey → Course | index | on_delete=CASCADE | Downloaded course pack |
| `lesson` | ForeignKey(Lesson, CASCADE) | Yes | — | ForeignKey → Lesson | index | on_delete=CASCADE | Downloaded single lesson |
| `content_version` | ForeignKey(CourseContentVersion, PROTECT) | No | — | ForeignKey → CourseContentVersion | index | on_delete=PROTECT | Version downloaded |
| `pack_size_bytes` | BigIntegerField | No | — | — | — | — | Download size metadata |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices downloading,ready,failed,expired,removed |
| `downloaded_at` | DateTimeField | Yes | — | — | index | — | Completion time |
| `expires_at` | DateTimeField | Yes | — | — | index | — | Entitlement/version expiry for offline access |

### UserSyncState

- **Domain:** R. Offline Synchronization · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Per-user sync health summary across devices.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | OneToOneField(User, CASCADE) | No | — | OneToOneField → User | unique | on_delete=CASCADE | Related name sync_state |
| `last_sync_at` | DateTimeField | Yes | — | — | index | — | Most recent successful sync any device |
| `pending_operations` | PositiveIntegerField | No | — | — | — | — | Server-known backlog estimate |
| `last_conflict_at` | DateTimeField | Yes | — | — | index | — | Most recent conflict needing resolution |
| `sync_version` | PositiveIntegerField | No | — | — | — | — | Protocol version negotiated |


## Domain S. Supporting

### Language

- **Domain:** S. Supporting · **Django app:** `core` · **Phase:** MVP
- **Purpose:** Language/locale registry for UI, explanation, and content languages.
- **Notes:** Supporting model: prevents free-text language codes across the schema.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `code` | CharField(max_length=16) | No | — | — | unique, index | — | BCP-47 code, e.g. en, my |
| `name` | CharField(max_length=80) | No | — | — | — | — | English name |
| `native_name` | CharField(max_length=80) | Yes | — | — | — | — | Endonym |
| `is_rtl` | BooleanField | No | False | — | — | — | Default False |
| `is_ui_supported` | BooleanField | No | False | — | index | — | Default False |
| `is_content_supported` | BooleanField | No | False | — | index | — | Default False |
| `fallback_language` | ForeignKey(Language, SET_NULL) | Yes | — | ForeignKey → Language | — | on_delete=SET_NULL | Fallback chain target |

### CourseSeries

- **Domain:** S. Supporting · **Django app:** `courses` · **Phase:** MVP
- **Purpose:** Course series grouping (e.g. a multi-level series) with licensing provenance.
- **Notes:** Supporting model: Interchange Intro/L1/L2/L3 structure lives here + Course/CourseLevel; content requires license.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `slug` | SlugField(max_length=100) | No | — | — | unique, index | — | Unique series key |
| `title` | CharField(max_length=200) | No | — | — | — | — | Series title (trademark use requires license) |
| `publisher` | CharField(max_length=160) | Yes | — | — | — | — | Series publisher/owner |
| `description` | TextField | Yes | — | — | — | — | Series overview |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable; pending = no branded publication |
| `license_reference` | CharField(max_length=255) | Yes | — | — | — | — | Internal license document reference |
| `sort_order` | PositiveIntegerField | No | — | — | — | — | Catalog order |

### MediaAsset

- **Domain:** S. Supporting · **Django app:** `core` · **Phase:** MVP
- **Purpose:** Single registry for every stored file: object key, metadata, license, moderation state.
- **Notes:** Supporting model: no domain table stores blobs or raw URLs; all media flows through here.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `object_key` | CharField(max_length=512) | No | — | — | unique, index | — | Unique object-storage key; signed URLs generated at read |
| `bucket` | CharField(max_length=64) | No | — | — | index | — | Logical bucket (public-media, private-media, teacher-media...) |
| `media_type` | CharField(max_length=16) | No | — | — | index | — | Choices audio,image,video,document |
| `mime_type` | CharField(max_length=100) | No | — | — | — | — | Validated content type |
| `size_bytes` | BigIntegerField | No | — | — | — | — | Check > 0 |
| `checksum_sha256` | CharField(max_length=64) | No | — | — | index | — | Integrity/dedup |
| `width_px` | PositiveIntegerField | Yes | — | — | — | — | Images/video |
| `height_px` | PositiveIntegerField | Yes | — | — | — | — | Images/video |
| `duration_seconds` | PositiveIntegerField | Yes | — | — | — | — | Audio/video |
| `alt_text` | CharField(max_length=255) | Yes | — | — | — | — | Accessibility text for images |
| `license_status` | CharField(max_length=24) | No | — | — | index | — | Choices original,licensed,pending,not_applicable,user_upload |
| `source` | CharField(max_length=120) | Yes | — | — | — | — | Provenance |
| `uploaded_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | index | on_delete=SET_NULL | Uploader for user content |
| `moderation_status` | CharField(max_length=16) | No | — | — | index | — | Choices approved,pending,rejected; user uploads start pending |

### ContentTranslation

- **Domain:** S. Supporting · **Django app:** `core` · **Phase:** MVP
- **Purpose:** Generic translation row for localizable content fields (course/lesson/exercise/grammar...).
- **Notes:** Supporting model: one translation pattern instead of per-table duplicates. Unique (content_type, content_id, field_name, language). Vocabulary keeps its dedicated VocabularyTranslation for sense-level structure.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `content_type` | CharField(max_length=48) | No | — | — | index | — | Target model name (allow-listed) |
| `content_id` | UUIDField | No | — | — | index | — | Target row id |
| `field_name` | CharField(max_length=64) | No | — | — | index | — | Translated field (title, description, instruction_text...) |
| `language` | ForeignKey(Language, PROTECT) | No | — | ForeignKey → Language | index | on_delete=PROTECT | Translation language |
| `translated_text` | TextField | No | — | — | — | — | Translated value |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices draft,in_review,published,archived |
| `translated_by` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | — | on_delete=SET_NULL | Translator/editor |
| `source_text_hash` | CharField(max_length=64) | No | — | — | index | — | Hash of base text; stale-translation detection |

### AuditLog

- **Domain:** S. Supporting · **Django app:** `core` · **Phase:** MVP
- **Purpose:** Append-only audit trail for admin, entitlement, moderation, and security-sensitive actions.
- **Notes:** Supporting model from Day 2 core app responsibilities.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `actor` | ForeignKey(User, SET_NULL) | Yes | — | ForeignKey → User | index | on_delete=SET_NULL | Acting user/admin; null for system |
| `action` | CharField(max_length=64) | No | — | — | index | — | Action code |
| `target_type` | CharField(max_length=48) | No | — | — | index | — | Target model name |
| `target_id` | UUIDField | Yes | — | — | index | — | Target row id |
| `changes` | JSONField | No | — | — | — | — | Before/after summary; secrets/PII redacted |
| `ip_address` | GenericIPAddressField | Yes | — | — | — | — | Retention-limited |
| `occurred_at` | DateTimeField | No | — | — | index | — | Event time |

### MistakeEntry

- **Domain:** S. Supporting · **Django app:** `progress` · **Phase:** MVP
- **Purpose:** Mistake notebook entry: a question/item the learner got wrong, queued for review.
- **Notes:** Supporting model for Day 1/Day 2 mistake notebook. Check: question or vocabulary set. Unique (user, question) / (user, vocabulary) partials.

| Field | Type | Nullable | Default | Key / Relationship | Unique / Index | Validation / Deletion | Notes |
|---|---|---|---|---|---|---|---|
| `user` | ForeignKey(User, CASCADE) | No | — | ForeignKey → User | index | on_delete=CASCADE | Owner |
| `question` | ForeignKey(ExerciseQuestion, PROTECT) | Yes | — | ForeignKey → ExerciseQuestion | index | on_delete=PROTECT | Missed question |
| `vocabulary` | ForeignKey(Vocabulary, PROTECT) | Yes | — | ForeignKey → Vocabulary | index | on_delete=PROTECT | Missed vocabulary |
| `exercise` | ForeignKey(Exercise, SET_NULL) | Yes | — | ForeignKey → Exercise | index | on_delete=SET_NULL | Context exercise |
| `mistake_count` | PositiveIntegerField | No | 1 | — | — | — | Default 1 |
| `last_mistake_at` | DateTimeField | No | — | — | index | — | Most recent miss |
| `status` | CharField(max_length=16) | No | — | — | index | — | Choices active,reviewing,resolved |
| `resolved_at` | DateTimeField | Yes | — | — | index | — | Resolution time |
