# Database ERD — Learn English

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

## How to read these diagrams

Cardinality: `||--o{` one-to-many, `||--||` / `||--o|` one-to-one, `}o--o{` many-to-many, `|o--o{` optional-parent many. Key attributes only are shown; the full field specification is in [database_models_specification.md](database_models_specification.md). Entities from other domains appear as stubs (PK only) so relationships stay readable. There are 12 diagrams: the 11 required groupings plus a Skills Content diagram, added so listening/speaking/reading/writing/grammar/dialogue/story entities are not omitted or forced into an unreadable course diagram. The Overall System ERD (diagram 12) shows major entities and relationships only.

## Storage allocation (summary)

| Store | Holds | Never holds |
|---|---|---|
| PostgreSQL | All registry models; system of record | Audio/image/video blobs; raw secrets; card details |
| Redis | Cache (entitlements, catalog, leaderboards), Celery broker/results, rate-limit counters, short-lived locks; TTLs minutes–hours | Source-of-truth progress, purchases, or content |
| Drift (Flutter local) | Downloaded published content, local progress, SRS queue cache, outbox of pending SyncOperations, settings cache | Answer keys, other users' data, payment data |
| Cloud object storage | Audio, images, video, documents, recordings, raw store payloads; DB stores MediaAsset object keys/metadata | Relational state; public URLs as identity (signed URLs at read) |

## 1. User and Authentication ERD

Models: User, UserProfile, UserSettings, UserRole, UserSession, UserDevice, UserLanguagePreference, UserPrivacySettings.

```mermaid
erDiagram
    User {
        uuid id PK
        emailfield email
        charfield password
        booleanfield is_active
        booleanfield is_staff
        booleanfield is_superuser
    }
    UserProfile {
        uuid id PK
        uuid user_id FK
        charfield display_name
        uuid avatar_media_id FK
        datefield date_of_birth
        charfield country_code
        uuid native_language_id FK
        charfield current_cefr_level
        charfield target_cefr_level
    }
    UserSettings {
        uuid id PK
        uuid user_id FK
        charfield theme_mode
        decimalfield audio_speed
        booleanfield auto_play_audio
        booleanfield haptics_enabled
        positiveintegerfield daily_goal_minutes
    }
    UserRole {
        uuid id PK
        uuid user_id FK
        charfield role
        uuid granted_by_id FK
        datetimefield granted_at
        datetimefield revoked_at
    }
    UserSession {
        uuid id PK
        uuid user_id FK
        uuid device_id FK
        uuidfield refresh_token_jti
        uuidfield token_family_id
        datetimefield issued_at
        datetimefield expires_at
        datetimefield rotated_at
    }
    UserDevice {
        uuid id PK
        uuid user_id FK
        uuidfield device_uuid
        charfield platform
        charfield device_name
        charfield app_version
        charfield os_version
    }
    UserLanguagePreference {
        uuid id PK
        uuid user_id FK
        uuid ui_language_id FK
        uuid explanation_language_id FK
        uuid target_language_id FK
        booleanfield show_translations
        booleanfield show_ipa
    }
    UserPrivacySettings {
        uuid id PK
        uuid user_id FK
        booleanfield analytics_consent
        booleanfield personalized_ads_consent
        charfield profile_visibility
        charfield leaderboard_visibility
        booleanfield community_opt_in
    }
    Language {
        uuid id PK
    }
    MediaAsset {
        uuid id PK
    }
    User ||--|| UserProfile : "user"
    MediaAsset |o--o{ UserProfile : "avatar_media"
    Language |o--o{ UserProfile : "native_language"
    User ||--|| UserSettings : "user"
    User ||--o{ UserRole : "user"
    User |o--o{ UserRole : "granted_by"
    User ||--o{ UserSession : "user"
    UserDevice |o--o{ UserSession : "device"
    User ||--o{ UserDevice : "user"
    User ||--|| UserLanguagePreference : "user"
    Language ||--o{ UserLanguagePreference : "ui_language"
    Language ||--o{ UserLanguagePreference : "explanation_language"
    Language ||--o{ UserLanguagePreference : "target_language"
    User ||--|| UserPrivacySettings : "user"
```

## 2. Course and Content ERD

Models: Course, CourseCategory, CourseLevel, CourseEnrollment, Unit, Lesson, LessonSection, LearningObjective, CoursePrerequisite, CourseContentVersion.

```mermaid
erDiagram
    Course {
        uuid id PK
        uuid category_id FK
        uuid series_id FK
        slugfield slug
        charfield title
        charfield subtitle
        textfield description
        charfield cefr_from
        uuid cover_media_id FK
    }
    CourseCategory {
        uuid id PK
        slugfield slug
        charfield name
        textfield description
        charfield icon_name
        positiveintegerfield sort_order
    }
    CourseLevel {
        uuid id PK
        uuid course_id FK
        charfield code
        charfield title
        charfield cefr_level
        positiveintegerfield sort_order
        charfield status
    }
    CourseEnrollment {
        uuid id PK
        uuid user_id FK
        uuid course_id FK
        charfield status
        datetimefield enrolled_at
        datetimefield completed_at
        datetimefield last_accessed_at
        charfield source
    }
    Unit {
        uuid id PK
        uuid course_id FK
        uuid course_level_id FK
        slugfield slug
        charfield title
        textfield description
        charfield cefr_level
        positiveintegerfield sort_order
        uuid content_version_id FK
    }
    Lesson {
        uuid id PK
        uuid unit_id FK
        slugfield slug
        charfield title
        textfield summary
        charfield cefr_level
        charfield skill_focus
        uuid content_version_id FK
    }
    LessonSection {
        uuid id PK
        uuid lesson_id FK
        charfield section_type
        charfield title
        textfield body
        uuid media_id FK
        positiveintegerfield sort_order
        positiveintegerfield estimated_minutes
    }
    LearningObjective {
        uuid id PK
        uuid course_id FK
        uuid unit_id FK
        uuid lesson_id FK
        charfield code
        textfield statement
        charfield cefr_level
        charfield skill
        positiveintegerfield sort_order
    }
    CoursePrerequisite {
        uuid id PK
        uuid course_id FK
        uuid prerequisite_course_id FK
        charfield minimum_cefr_level
        booleanfield is_required
        positiveintegerfield sort_order
    }
    CourseContentVersion {
        uuid id PK
        uuid course_id FK
        positiveintegerfield version_number
        charfield status
        textfield change_summary
        datetimefield published_at
        uuid published_by_id FK
        uuid supersedes_id FK
    }
    CourseSeries {
        uuid id PK
    }
    MediaAsset {
        uuid id PK
    }
    User {
        uuid id PK
    }
    CourseCategory ||--o{ Course : "category"
    CourseSeries |o--o{ Course : "series"
    MediaAsset |o--o{ Course : "cover_media"
    Course ||--o{ CourseLevel : "course"
    User ||--o{ CourseEnrollment : "user"
    Course ||--o{ CourseEnrollment : "course"
    Course ||--o{ Unit : "course"
    CourseLevel |o--o{ Unit : "course_level"
    CourseContentVersion ||--o{ Unit : "content_version"
    Unit ||--o{ Lesson : "unit"
    CourseContentVersion ||--o{ Lesson : "content_version"
    Lesson ||--o{ LessonSection : "lesson"
    MediaAsset |o--o{ LessonSection : "media"
    Course |o--o{ LearningObjective : "course"
    Unit |o--o{ LearningObjective : "unit"
    Lesson |o--o{ LearningObjective : "lesson"
    Course ||--o{ CoursePrerequisite : "course"
    Course ||--o{ CoursePrerequisite : "prerequisite_course"
    Course ||--o{ CourseContentVersion : "course"
    User |o--o{ CourseContentVersion : "published_by"
    CourseContentVersion |o--o{ CourseContentVersion : "supersedes"
```

## 3. Exercise and Assessment ERD

Models: Exercise, ExerciseType, ExerciseInstruction, ExerciseQuestion, QuestionOption, QuestionAnswer, ExerciseAttempt, ExerciseAttemptAnswer, Assessment, AssessmentSection, AssessmentQuestion, AssessmentResult, PlacementTest, PlacementTestResult.

```mermaid
erDiagram
    Exercise {
        uuid id PK
        uuid lesson_id FK
        uuid lesson_section_id FK
        uuid exercise_type_id FK
        charfield title
        charfield cefr_level
        charfield skill
        positiveintegerfield difficulty
        positiveintegerfield xp_value
    }
    ExerciseType {
        uuid id PK
        charfield code
        charfield name
        charfield grading_mode
        jsonfield config_schema
        booleanfield is_active
    }
    ExerciseInstruction {
        uuid id PK
        uuid exercise_id FK
        textfield instruction_text
        textfield example_text
        uuid audio_media_id FK
        positiveintegerfield sort_order
    }
    ExerciseQuestion {
        uuid id PK
        uuid exercise_id FK
        textfield prompt_text
        uuid prompt_media_id FK
        charfield question_type
        positiveintegerfield points
        positiveintegerfield sort_order
        textfield explanation
    }
    QuestionOption {
        uuid id PK
        uuid question_id FK
        charfield option_text
        uuid media_id FK
        charfield pair_key
        positiveintegerfield sort_order
    }
    QuestionAnswer {
        uuid id PK
        uuid question_id FK
        jsonfield correct_option_ids
        jsonfield accepted_answers
        jsonfield answer_config
        textfield grading_notes
    }
    ExerciseAttempt {
        uuid id PK
        uuid user_id FK
        uuid exercise_id FK
        uuidfield client_attempt_uuid
        charfield status
        decimalfield score_percent
        positiveintegerfield correct_count
        positiveintegerfield total_count
        uuid content_version_id FK
    }
    ExerciseAttemptAnswer {
        uuid id PK
        uuid attempt_id FK
        uuid question_id FK
        jsonfield selected_option_ids
        textfield answer_text
        jsonfield answer_payload
        booleanfield is_correct
        decimalfield points_awarded
    }
    Assessment {
        uuid id PK
        uuid course_id FK
        charfield title
        charfield assessment_type
        charfield cefr_from
        charfield cefr_to
        positiveintegerfield time_limit_minutes
    }
    AssessmentSection {
        uuid id PK
        uuid assessment_id FK
        charfield skill
        charfield title
        textfield instructions
        positiveintegerfield time_limit_minutes
        positiveintegerfield sort_order
    }
    AssessmentQuestion {
        uuid id PK
        uuid section_id FK
        uuid question_id FK
        positiveintegerfield points
        positiveintegerfield sort_order
    }
    AssessmentResult {
        uuid id PK
        uuid user_id FK
        uuid assessment_id FK
        uuidfield client_attempt_uuid
        decimalfield score_percent
        charfield cefr_estimate
        booleanfield passed
        jsonfield section_scores
    }
    PlacementTest {
        uuid id PK
        uuid assessment_id FK
        booleanfield is_active
        positiveintegerfield min_questions
        positiveintegerfield max_questions
        jsonfield stopping_rule
        jsonfield level_bands
    }
    PlacementTestResult {
        uuid id PK
        uuid user_id FK
        uuid placement_test_id FK
        uuid assessment_result_id FK
        charfield recommended_cefr_level
        uuid recommended_course_id FK
        jsonfield skill_levels
        datetimefield completed_at
        booleanfield skipped
    }
    Course {
        uuid id PK
    }
    CourseContentVersion {
        uuid id PK
    }
    Lesson {
        uuid id PK
    }
    LessonSection {
        uuid id PK
    }
    MediaAsset {
        uuid id PK
    }
    User {
        uuid id PK
    }
    Lesson |o--o{ Exercise : "lesson"
    LessonSection |o--o{ Exercise : "lesson_section"
    ExerciseType ||--o{ Exercise : "exercise_type"
    Exercise ||--o{ ExerciseInstruction : "exercise"
    MediaAsset |o--o{ ExerciseInstruction : "audio_media"
    Exercise ||--o{ ExerciseQuestion : "exercise"
    MediaAsset |o--o{ ExerciseQuestion : "prompt_media"
    ExerciseQuestion ||--o{ QuestionOption : "question"
    MediaAsset |o--o{ QuestionOption : "media"
    ExerciseQuestion ||--|| QuestionAnswer : "question"
    User ||--o{ ExerciseAttempt : "user"
    Exercise ||--o{ ExerciseAttempt : "exercise"
    CourseContentVersion |o--o{ ExerciseAttempt : "content_version"
    ExerciseAttempt ||--o{ ExerciseAttemptAnswer : "attempt"
    ExerciseQuestion ||--o{ ExerciseAttemptAnswer : "question"
    Course |o--o{ Assessment : "course"
    Assessment ||--o{ AssessmentSection : "assessment"
    AssessmentSection ||--o{ AssessmentQuestion : "section"
    ExerciseQuestion ||--o{ AssessmentQuestion : "question"
    User ||--o{ AssessmentResult : "user"
    Assessment ||--o{ AssessmentResult : "assessment"
    Assessment ||--|| PlacementTest : "assessment"
    User ||--o{ PlacementTestResult : "user"
    PlacementTest ||--o{ PlacementTestResult : "placement_test"
    AssessmentResult ||--|| PlacementTestResult : "assessment_result"
    Course |o--o{ PlacementTestResult : "recommended_course"
```

## 4. Vocabulary and SRS ERD

Models: Vocabulary, VocabularyDefinition, VocabularyTranslation, VocabularyExample, VocabularyAudio, VocabularyImage, VocabularyTag, LessonVocabulary, UserVocabulary, VocabularyReview, ReviewSchedule, ReviewSession, ReviewAnswer, ReviewStatistics.

```mermaid
erDiagram
    Vocabulary {
        uuid id PK
        charfield lemma
        charfield normalized_lemma
        charfield entry_type
        charfield part_of_speech
        charfield ipa
    }
    VocabularyDefinition {
        uuid id PK
        uuid vocabulary_id FK
        textfield definition_text
        charfield register
        positiveintegerfield sort_order
        booleanfield is_primary
    }
    VocabularyTranslation {
        uuid id PK
        uuid vocabulary_id FK
        uuid definition_id FK
        uuid language_id FK
        charfield translated_text
        charfield transliteration
        charfield status
    }
    VocabularyExample {
        uuid id PK
        uuid vocabulary_id FK
        uuid definition_id FK
        textfield example_text
        uuid audio_media_id FK
        positiveintegerfield sort_order
    }
    VocabularyAudio {
        uuid id PK
        uuid vocabulary_id FK
        uuid media_id FK
        charfield accent
        uuid speaker_id FK
        booleanfield is_primary
    }
    VocabularyImage {
        uuid id PK
        uuid vocabulary_id FK
        uuid media_id FK
        charfield alt_text
        positiveintegerfield sort_order
    }
    VocabularyTag {
        uuid id PK
        slugfield slug
        charfield name
        textfield description
        manytomanyfield vocabulary_items
    }
    LessonVocabulary {
        uuid id PK
        uuid lesson_id FK
        uuid vocabulary_id FK
        booleanfield is_new
        positiveintegerfield sort_order
        textfield context_note
    }
    UserVocabulary {
        uuid id PK
        uuid user_id FK
        uuid vocabulary_id FK
        charfield status
        booleanfield is_bookmarked
        textfield personal_note
        charfield source
        datetimefield first_seen_at
    }
    VocabularyReview {
        uuid id PK
        uuid user_vocabulary_id FK
        uuid schedule_id FK
        charfield last_grade
        datetimefield last_reviewed_at
        datetimefield next_review_at
        positiveintegerfield repetitions
        positiveintegerfield lapses
    }
    ReviewSchedule {
        uuid id PK
        uuid user_id FK
        charfield item_type
        uuid vocabulary_id FK
        datetimefield due_at
        decimalfield interval_days
        charfield state
        charfield algorithm
    }
    ReviewSession {
        uuid id PK
        uuid user_id FK
        uuidfield client_session_uuid
        datetimefield started_at
        datetimefield completed_at
        positiveintegerfield planned_count
        positiveintegerfield completed_count
    }
    ReviewAnswer {
        uuid id PK
        uuid session_id FK
        uuid schedule_id FK
        uuid user_id FK
        uuidfield client_answer_uuid
        charfield grade
        positiveintegerfield response_ms
        decimalfield previous_interval_days
        decimalfield new_interval_days
    }
    ReviewStatistics {
        uuid id PK
        uuid user_id FK
        datefield stat_date
        positiveintegerfield reviews_done
        positiveintegerfield correct_count
        positiveintegerfield lapses
        positiveintegerfield new_items
    }
    AudioSpeaker {
        uuid id PK
    }
    Language {
        uuid id PK
    }
    Lesson {
        uuid id PK
    }
    MediaAsset {
        uuid id PK
    }
    User {
        uuid id PK
    }
    Vocabulary ||--o{ VocabularyDefinition : "vocabulary"
    Vocabulary ||--o{ VocabularyTranslation : "vocabulary"
    VocabularyDefinition |o--o{ VocabularyTranslation : "definition"
    Language ||--o{ VocabularyTranslation : "language"
    Vocabulary ||--o{ VocabularyExample : "vocabulary"
    VocabularyDefinition |o--o{ VocabularyExample : "definition"
    MediaAsset |o--o{ VocabularyExample : "audio_media"
    Vocabulary ||--o{ VocabularyAudio : "vocabulary"
    MediaAsset ||--o{ VocabularyAudio : "media"
    AudioSpeaker |o--o{ VocabularyAudio : "speaker"
    Vocabulary ||--o{ VocabularyImage : "vocabulary"
    MediaAsset ||--o{ VocabularyImage : "media"
    Vocabulary }o--o{ VocabularyTag : "vocabulary_items"
    Lesson ||--o{ LessonVocabulary : "lesson"
    Vocabulary ||--o{ LessonVocabulary : "vocabulary"
    User ||--o{ UserVocabulary : "user"
    Vocabulary ||--o{ UserVocabulary : "vocabulary"
    UserVocabulary ||--|| VocabularyReview : "user_vocabulary"
    ReviewSchedule ||--|| VocabularyReview : "schedule"
    User ||--o{ ReviewSchedule : "user"
    Vocabulary |o--o{ ReviewSchedule : "vocabulary"
    User ||--o{ ReviewSession : "user"
    ReviewSession |o--o{ ReviewAnswer : "session"
    ReviewSchedule ||--o{ ReviewAnswer : "schedule"
    User ||--o{ ReviewAnswer : "user"
    User ||--o{ ReviewStatistics : "user"
```

## 5. Learning Progress ERD

Models: UserCourseProgress, UserUnitProgress, UserLessonProgress, UserExerciseProgress, UserLearningActivity, UserLearningGoal, DailyLearningPlan, DailyLearningTask, LearningStatistics.

```mermaid
erDiagram
    UserCourseProgress {
        uuid id PK
        uuid user_id FK
        uuid course_id FK
        uuid enrollment_id FK
        positiveintegerfield lessons_completed
        positiveintegerfield lessons_total
        decimalfield percent_complete
        uuid last_lesson_id FK
        datetimefield last_studied_at
        datetimefield completed_at
    }
    UserUnitProgress {
        uuid id PK
        uuid user_id FK
        uuid unit_id FK
        positiveintegerfield lessons_completed
        positiveintegerfield lessons_total
        decimalfield percent_complete
        charfield status
        datetimefield completed_at
    }
    UserLessonProgress {
        uuid id PK
        uuid user_id FK
        uuid lesson_id FK
        charfield status
        decimalfield best_score_percent
        positiveintegerfield attempts_count
        datetimefield first_completed_at
        datetimefield last_studied_at
        uuid content_version_id FK
    }
    UserExerciseProgress {
        uuid id PK
        uuid user_id FK
        uuid exercise_id FK
        decimalfield best_score_percent
        positiveintegerfield attempts_count
        booleanfield is_completed
        datetimefield last_attempt_at
    }
    UserLearningActivity {
        uuid id PK
        uuid user_id FK
        charfield activity_type
        uuid lesson_id FK
        uuid exercise_id FK
        uuidfield client_activity_uuid
        datetimefield started_at
        datetimefield ended_at
        positiveintegerfield duration_seconds
    }
    UserLearningGoal {
        uuid id PK
        uuid user_id FK
        charfield goal_type
        positiveintegerfield target_value
        booleanfield is_active
        datefield starts_on
        datefield ends_on
    }
    DailyLearningPlan {
        uuid id PK
        uuid user_id FK
        datefield plan_date
        datetimefield generated_at
        charfield generator_version
        charfield status
        positiveintegerfield target_minutes
    }
    DailyLearningTask {
        uuid id PK
        uuid plan_id FK
        charfield task_type
        uuid lesson_id FK
        uuid exercise_id FK
        positiveintegerfield target_count
        positiveintegerfield sort_order
        charfield status
        datetimefield completed_at
    }
    LearningStatistics {
        uuid id PK
        uuid user_id FK
        datefield stat_date
        positiveintegerfield study_seconds
        positiveintegerfield lessons_completed
        positiveintegerfield exercises_completed
        positiveintegerfield reviews_done
    }
    Course {
        uuid id PK
    }
    CourseContentVersion {
        uuid id PK
    }
    CourseEnrollment {
        uuid id PK
    }
    Exercise {
        uuid id PK
    }
    Lesson {
        uuid id PK
    }
    Unit {
        uuid id PK
    }
    User {
        uuid id PK
    }
    User ||--o{ UserCourseProgress : "user"
    Course ||--o{ UserCourseProgress : "course"
    CourseEnrollment |o--o{ UserCourseProgress : "enrollment"
    Lesson |o--o{ UserCourseProgress : "last_lesson"
    User ||--o{ UserUnitProgress : "user"
    Unit ||--o{ UserUnitProgress : "unit"
    User ||--o{ UserLessonProgress : "user"
    Lesson ||--o{ UserLessonProgress : "lesson"
    CourseContentVersion |o--o{ UserLessonProgress : "content_version"
    User ||--o{ UserExerciseProgress : "user"
    Exercise ||--o{ UserExerciseProgress : "exercise"
    User ||--o{ UserLearningActivity : "user"
    Lesson |o--o{ UserLearningActivity : "lesson"
    Exercise |o--o{ UserLearningActivity : "exercise"
    User ||--o{ UserLearningGoal : "user"
    User ||--o{ DailyLearningPlan : "user"
    DailyLearningPlan ||--o{ DailyLearningTask : "plan"
    Lesson |o--o{ DailyLearningTask : "lesson"
    Exercise |o--o{ DailyLearningTask : "exercise"
    User ||--o{ LearningStatistics : "user"
```

## 6. Gamification ERD

Models: XPTransaction, Achievement, UserAchievement, Badge, UserBadge, Streak, League, LeagueSeason, LeagueMembership, Challenge, ChallengeParticipation, LeaderboardSnapshot.

```mermaid
erDiagram
    XPTransaction {
        uuid id PK
        uuid user_id FK
        integerfield amount
        charfield reason
        charfield source_type
        uuidfield source_id
        charfield idempotency_key
        uuid reverses_id FK
    }
    Achievement {
        uuid id PK
        charfield code
        charfield title
        textfield description
        jsonfield criteria
        positiveintegerfield xp_reward
        uuid icon_media_id FK
    }
    UserAchievement {
        uuid id PK
        uuid user_id FK
        uuid achievement_id FK
        datetimefield unlocked_at
        jsonfield progress_snapshot
    }
    Badge {
        uuid id PK
        charfield code
        charfield title
        textfield description
        charfield tier
        uuid icon_media_id FK
        booleanfield is_active
    }
    UserBadge {
        uuid id PK
        uuid user_id FK
        uuid badge_id FK
        datetimefield earned_at
        charfield source_type
        uuidfield source_id
    }
    Streak {
        uuid id PK
        uuid user_id FK
        positiveintegerfield current_length
        positiveintegerfield longest_length
        datefield last_active_date
        positiveintegerfield freeze_count
        jsonfield freeze_used_dates
    }
    League {
        uuid id PK
        charfield code
        charfield name
        positiveintegerfield tier_order
        positiveintegerfield promotion_count
        positiveintegerfield demotion_count
    }
    LeagueSeason {
        uuid id PK
        charfield name
        datetimefield starts_at
        datetimefield ends_at
        charfield status
    }
    LeagueMembership {
        uuid id PK
        uuid user_id FK
        uuid league_id FK
        uuid season_id FK
        charfield group_key
        positiveintegerfield season_xp
        positiveintegerfield final_rank
        datetimefield joined_at
    }
    Challenge {
        uuid id PK
        charfield code
        charfield title
        textfield description
        charfield challenge_type
        jsonfield criteria
    }
    ChallengeParticipation {
        uuid id PK
        uuid user_id FK
        uuid challenge_id FK
        positiveintegerfield progress_value
        positiveintegerfield target_value
        charfield status
        datetimefield completed_at
        uuid reward_transaction_id FK
    }
    LeaderboardSnapshot {
        uuid id PK
        charfield scope
        charfield scope_key
        charfield period
        uuid user_id FK
        positiveintegerfield rank
        positiveintegerfield xp_value
    }
    MediaAsset {
        uuid id PK
    }
    User {
        uuid id PK
    }
    User ||--o{ XPTransaction : "user"
    XPTransaction |o--o{ XPTransaction : "reverses"
    MediaAsset |o--o{ Achievement : "icon_media"
    User ||--o{ UserAchievement : "user"
    Achievement ||--o{ UserAchievement : "achievement"
    MediaAsset |o--o{ Badge : "icon_media"
    User ||--o{ UserBadge : "user"
    Badge ||--o{ UserBadge : "badge"
    User ||--|| Streak : "user"
    User ||--o{ LeagueMembership : "user"
    League ||--o{ LeagueMembership : "league"
    LeagueSeason ||--o{ LeagueMembership : "season"
    User ||--o{ ChallengeParticipation : "user"
    Challenge ||--o{ ChallengeParticipation : "challenge"
    XPTransaction |o--o{ ChallengeParticipation : "reward_transaction"
    User ||--o{ LeaderboardSnapshot : "user"
```

## 7. Monetization ERD

Models: SubscriptionPlan, Subscription, SubscriptionTransaction, PurchaseReceipt, Entitlement, PremiumFeature, UserEntitlement, AdvertisementPlacement, AdvertisementEvent, RewardedAdReward.

```mermaid
erDiagram
    SubscriptionPlan {
        uuid id PK
        charfield code
        charfield name
        charfield plan_type
        charfield billing_period
        decimalfield price_amount
    }
    Subscription {
        uuid id PK
        uuid user_id FK
        uuid plan_id FK
        charfield store
        charfield store_subscription_id
        charfield status
        datetimefield started_at
        datetimefield current_period_start
    }
    SubscriptionTransaction {
        uuid id PK
        uuid subscription_id FK
        uuid user_id FK
        charfield store
        charfield store_transaction_id
        charfield transaction_type
        decimalfield amount
        charfield currency_code
    }
    PurchaseReceipt {
        uuid id PK
        uuid user_id FK
        charfield store
        charfield product_id
        charfield receipt_reference
        charfield verification_status
        datetimefield verified_at
        uuid transaction_id FK
    }
    Entitlement {
        uuid id PK
        charfield code
        charfield name
        textfield description
        manytomanyfield plans
        booleanfield is_active
    }
    PremiumFeature {
        uuid id PK
        charfield code
        charfield name
        uuid required_entitlement_id FK
        charfield gate_type
        positiveintegerfield free_limit
        booleanfield is_active
    }
    UserEntitlement {
        uuid id PK
        uuid user_id FK
        uuid entitlement_id FK
        charfield source
        charfield source_reference
        datetimefield starts_at
        datetimefield expires_at
        datetimefield revoked_at
    }
    AdvertisementPlacement {
        uuid id PK
        charfield placement_key
        charfield screen
        charfield ad_format
        charfield ad_unit_id
        positiveintegerfield frequency_cap_per_day
    }
    AdvertisementEvent {
        uuid id PK
        uuid user_id FK
        uuid placement_id FK
        charfield event_type
        uuidfield client_event_uuid
        charfield ad_network
        integerfield revenue_micros
        datetimefield occurred_at
    }
    RewardedAdReward {
        uuid id PK
        uuid user_id FK
        uuid placement_id FK
        uuid ad_event_id FK
        charfield reward_type
        positiveintegerfield reward_amount
        charfield idempotency_key
        datetimefield granted_at
        datetimefield expires_at
    }
    User {
        uuid id PK
    }
    User ||--o{ Subscription : "user"
    SubscriptionPlan ||--o{ Subscription : "plan"
    Subscription |o--o{ SubscriptionTransaction : "subscription"
    User |o--o{ SubscriptionTransaction : "user"
    User ||--o{ PurchaseReceipt : "user"
    SubscriptionTransaction |o--o{ PurchaseReceipt : "transaction"
    SubscriptionPlan }o--o{ Entitlement : "plans"
    Entitlement ||--o{ PremiumFeature : "required_entitlement"
    User ||--o{ UserEntitlement : "user"
    Entitlement ||--o{ UserEntitlement : "entitlement"
    User |o--o{ AdvertisementEvent : "user"
    AdvertisementPlacement ||--o{ AdvertisementEvent : "placement"
    User ||--o{ RewardedAdReward : "user"
    AdvertisementPlacement ||--o{ RewardedAdReward : "placement"
    AdvertisementEvent ||--|| RewardedAdReward : "ad_event"
```

## 8. Teacher and Community ERD

Models: TeacherProfile, TeacherResource, LessonPlan, LessonPlanSection, AnswerKey, TeacherCourseAccess, CommunityPost, PostComment, PostReaction, PostBookmark, UserFollow, CommunityReport, ModerationAction.

```mermaid
erDiagram
    TeacherProfile {
        uuid id PK
        uuid user_id FK
        textfield bio
        textfield qualifications
        jsonfield specializations
        booleanfield is_verified
        datetimefield verified_at
    }
    TeacherResource {
        uuid id PK
        charfield title
        charfield resource_type
        uuid course_id FK
        uuid lesson_id FK
        uuid media_id FK
        textfield body
        charfield visibility
        charfield status
        uuid created_by_id FK
    }
    LessonPlan {
        uuid id PK
        uuid lesson_id FK
        uuid unit_id FK
        charfield title
        textfield objectives
        positiveintegerfield duration_minutes
        charfield status
        uuid created_by_id FK
    }
    LessonPlanSection {
        uuid id PK
        uuid lesson_plan_id FK
        charfield stage
        charfield title
        textfield instructions
        positiveintegerfield duration_minutes
        positiveintegerfield sort_order
    }
    AnswerKey {
        uuid id PK
        uuid lesson_id FK
        uuid assessment_id FK
        charfield title
        textfield body
        uuid media_id FK
        charfield status
    }
    TeacherCourseAccess {
        uuid id PK
        uuid teacher_id FK
        uuid course_id FK
        charfield access_level
        uuid granted_by_id FK
        datetimefield granted_at
        datetimefield revoked_at
    }
    CommunityPost {
        uuid id PK
        uuid author_id FK
        textfield body
        uuid media_id FK
        charfield category
        charfield cefr_level
        charfield status
        positiveintegerfield like_count
    }
    PostComment {
        uuid id PK
        uuid post_id FK
        uuid author_id FK
        uuid parent_comment_id FK
        textfield body
        charfield status
        positiveintegerfield like_count
        datetimefield deleted_at
    }
    PostReaction {
        uuid id PK
        uuid user_id FK
        uuid post_id FK
        uuid comment_id FK
        charfield reaction_type
    }
    PostBookmark {
        uuid id PK
        uuid user_id FK
        uuid post_id FK
    }
    UserFollow {
        uuid id PK
        uuid follower_id FK
        uuid followed_id FK
        charfield status
    }
    CommunityReport {
        uuid id PK
        uuid reporter_id FK
        uuid post_id FK
        uuid comment_id FK
        uuid reported_user_id FK
        charfield reason
        textfield details
        charfield status
        uuid reviewed_by_id FK
        datetimefield reviewed_at
    }
    ModerationAction {
        uuid id PK
        uuid report_id FK
        uuid moderator_id FK
        charfield action_type
        charfield target_type
        uuidfield target_id
        textfield reason
        datetimefield expires_at
    }
    Assessment {
        uuid id PK
    }
    Course {
        uuid id PK
    }
    Lesson {
        uuid id PK
    }
    MediaAsset {
        uuid id PK
    }
    Unit {
        uuid id PK
    }
    User {
        uuid id PK
    }
    User ||--|| TeacherProfile : "user"
    Course |o--o{ TeacherResource : "course"
    Lesson |o--o{ TeacherResource : "lesson"
    MediaAsset |o--o{ TeacherResource : "media"
    User |o--o{ TeacherResource : "created_by"
    Lesson |o--o{ LessonPlan : "lesson"
    Unit |o--o{ LessonPlan : "unit"
    User |o--o{ LessonPlan : "created_by"
    LessonPlan ||--o{ LessonPlanSection : "lesson_plan"
    Lesson |o--o{ AnswerKey : "lesson"
    Assessment |o--o{ AnswerKey : "assessment"
    MediaAsset |o--o{ AnswerKey : "media"
    User ||--o{ TeacherCourseAccess : "teacher"
    Course ||--o{ TeacherCourseAccess : "course"
    User |o--o{ TeacherCourseAccess : "granted_by"
    User ||--o{ CommunityPost : "author"
    MediaAsset |o--o{ CommunityPost : "media"
    CommunityPost ||--o{ PostComment : "post"
    User ||--o{ PostComment : "author"
    PostComment |o--o{ PostComment : "parent_comment"
    User ||--o{ PostReaction : "user"
    CommunityPost |o--o{ PostReaction : "post"
    PostComment |o--o{ PostReaction : "comment"
    User ||--o{ PostBookmark : "user"
    CommunityPost ||--o{ PostBookmark : "post"
    User ||--o{ UserFollow : "follower"
    User ||--o{ UserFollow : "followed"
    User |o--o{ CommunityReport : "reporter"
    CommunityPost |o--o{ CommunityReport : "post"
    PostComment |o--o{ CommunityReport : "comment"
    User |o--o{ CommunityReport : "reported_user"
    User |o--o{ CommunityReport : "reviewed_by"
    CommunityReport |o--o{ ModerationAction : "report"
    User |o--o{ ModerationAction : "moderator"
```

## 9. Notifications and Analytics ERD

Models: Notification, NotificationPreference, NotificationDelivery, PushNotificationToken, LearningEvent, UserActivitySummary, CourseAnalytics, ContentAnalytics.

```mermaid
erDiagram
    Notification {
        uuid id PK
        uuid user_id FK
        charfield notification_type
        charfield title
        textfield body
        charfield deep_link
        jsonfield data
    }
    NotificationPreference {
        uuid id PK
        uuid user_id FK
        booleanfield daily_reminder_enabled
        booleanfield streak_reminder_enabled
        booleanfield review_reminder_enabled
        booleanfield announcements_enabled
        booleanfield marketing_enabled
    }
    NotificationDelivery {
        uuid id PK
        uuid notification_id FK
        charfield channel
        uuid device_id FK
        charfield status
        charfield provider_message_id
        charfield failure_reason
        datetimefield attempted_at
    }
    PushNotificationToken {
        uuid id PK
        uuid user_id FK
        uuid device_id FK
        charfield token
        charfield platform
        booleanfield is_active
        datetimefield last_used_at
        datetimefield revoked_at
    }
    LearningEvent {
        uuid id PK
        uuid user_id FK
        charfield event_name
        positiveintegerfield event_version
        uuidfield session_id
        jsonfield properties
        datetimefield occurred_at
    }
    UserActivitySummary {
        uuid id PK
        uuid user_id FK
        datefield stat_date
        positiveintegerfield sessions_count
        positiveintegerfield active_seconds
        positiveintegerfield lessons_completed
        positiveintegerfield exercises_attempted
    }
    CourseAnalytics {
        uuid id PK
        uuid course_id FK
        datefield stat_date
        positiveintegerfield enrollments
        positiveintegerfield active_learners
        positiveintegerfield lessons_completed
        decimalfield completion_rate_percent
    }
    ContentAnalytics {
        uuid id PK
        charfield content_type
        uuidfield content_id
        datefield stat_date
        positiveintegerfield attempts
        decimalfield correct_percent
    }
    Course {
        uuid id PK
    }
    User {
        uuid id PK
    }
    UserDevice {
        uuid id PK
    }
    User ||--o{ Notification : "user"
    User ||--|| NotificationPreference : "user"
    Notification ||--o{ NotificationDelivery : "notification"
    UserDevice |o--o{ NotificationDelivery : "device"
    User ||--o{ PushNotificationToken : "user"
    UserDevice ||--o{ PushNotificationToken : "device"
    User |o--o{ LearningEvent : "user"
    User ||--o{ UserActivitySummary : "user"
    Course ||--o{ CourseAnalytics : "course"
```

## 10. Offline Synchronization ERD

Models: SyncOperation, SyncCheckpoint, ContentDownload, UserSyncState.

```mermaid
erDiagram
    SyncOperation {
        uuid id PK
        uuid user_id FK
        uuid device_id FK
        uuidfield client_operation_uuid
        charfield operation_type
        charfield entity_type
        uuidfield entity_id
        charfield payload_hash
    }
    SyncCheckpoint {
        uuid id PK
        uuid user_id FK
        uuid device_id FK
        charfield scope
        charfield cursor
        datetimefield last_synced_at
    }
    ContentDownload {
        uuid id PK
        uuid user_id FK
        uuid device_id FK
        uuid course_id FK
        uuid lesson_id FK
        uuid content_version_id FK
        bigintegerfield pack_size_bytes
        charfield status
        datetimefield downloaded_at
        datetimefield expires_at
    }
    UserSyncState {
        uuid id PK
        uuid user_id FK
        datetimefield last_sync_at
        positiveintegerfield pending_operations
        datetimefield last_conflict_at
        positiveintegerfield sync_version
    }
    Course {
        uuid id PK
    }
    CourseContentVersion {
        uuid id PK
    }
    Lesson {
        uuid id PK
    }
    User {
        uuid id PK
    }
    UserDevice {
        uuid id PK
    }
    User ||--o{ SyncOperation : "user"
    UserDevice |o--o{ SyncOperation : "device"
    User ||--o{ SyncCheckpoint : "user"
    UserDevice ||--o{ SyncCheckpoint : "device"
    User ||--o{ ContentDownload : "user"
    UserDevice ||--o{ ContentDownload : "device"
    Course |o--o{ ContentDownload : "course"
    Lesson |o--o{ ContentDownload : "lesson"
    CourseContentVersion ||--o{ ContentDownload : "content_version"
    User ||--|| UserSyncState : "user"
```

## 11. Skills Content ERD (Listening, Speaking, Reading/Writing, Grammar, Dialogue/Stories)

Models: AudioAsset, AudioTranscript, AudioSpeaker, AudioSegment, ListeningExercise, ListeningQuestion, SpeakingExercise, PronunciationExercise, SpeakingAttempt, SpeakingFeedback, PronunciationResult, ReadingPassage, ReadingExercise, ReadingQuestion, WritingExercise, WritingSubmission, WritingFeedback, GrammarTopic, GrammarRule, GrammarExample, GrammarExercise, GrammarLesson, Dialogue, DialogueLine, DialogueSpeaker, Story, StorySection, StoryVocabulary, StoryQuestion.

```mermaid
erDiagram
    AudioAsset {
        uuid id PK
        uuid media_id FK
        positiveintegerfield duration_seconds
        charfield accent
        charfield cefr_level
        positiveintegerfield speech_rate_wpm
        charfield license_status
    }
    AudioTranscript {
        uuid id PK
        uuid audio_id FK
        uuid language_id FK
        textfield full_text
        charfield status
    }
    AudioSpeaker {
        uuid id PK
        charfield name
        charfield accent
        charfield voice_type
        charfield gender_presentation
        booleanfield is_active
    }
    AudioSegment {
        uuid id PK
        uuid audio_id FK
        uuid speaker_id FK
        positiveintegerfield start_ms
        positiveintegerfield end_ms
        textfield transcript_text
        positiveintegerfield sort_order
    }
    ListeningExercise {
        uuid id PK
        uuid exercise_id FK
        uuid audio_id FK
        uuid transcript_id FK
        positiveintegerfield max_plays
        booleanfield allow_speed_control
        booleanfield show_transcript_after_attempt
    }
    ListeningQuestion {
        uuid id PK
        uuid listening_exercise_id FK
        uuid question_id FK
        uuid segment_id FK
        positiveintegerfield sort_order
    }
    SpeakingExercise {
        uuid id PK
        uuid exercise_id FK
        textfield prompt_text
        uuid model_audio_id FK
        positiveintegerfield preparation_seconds
        positiveintegerfield max_recording_seconds
        charfield feedback_mode
    }
    PronunciationExercise {
        uuid id PK
        uuid exercise_id FK
        textfield target_text
        charfield target_ipa
        charfield focus
        uuid model_audio_id FK
        uuid vocabulary_id FK
    }
    SpeakingAttempt {
        uuid id PK
        uuid user_id FK
        uuid speaking_exercise_id FK
        uuid pronunciation_exercise_id FK
        uuid recording_media_id FK
        uuidfield client_attempt_uuid
        positiveintegerfield duration_seconds
        textfield transcript_text
        charfield status
        datetimefield submitted_at
    }
    SpeakingFeedback {
        uuid id PK
        uuid attempt_id FK
        charfield source
        charfield provider
        textfield feedback_text
        jsonfield rubric_scores
        uuid created_by_id FK
    }
    PronunciationResult {
        uuid id PK
        uuid attempt_id FK
        charfield provider
        decimalfield overall_score
        decimalfield accuracy_score
        decimalfield fluency_score
        jsonfield phoneme_results
    }
    ReadingPassage {
        uuid id PK
        charfield title
        textfield body
        charfield cefr_level
        positiveintegerfield word_count
        charfield genre
        uuid audio_id FK
    }
    ReadingExercise {
        uuid id PK
        uuid exercise_id FK
        uuid passage_id FK
        charfield reading_mode
    }
    ReadingQuestion {
        uuid id PK
        uuid reading_exercise_id FK
        uuid question_id FK
        positiveintegerfield evidence_start
        positiveintegerfield evidence_end
        positiveintegerfield sort_order
    }
    WritingExercise {
        uuid id PK
        uuid exercise_id FK
        textfield prompt_text
        charfield writing_type
        positiveintegerfield min_words
        positiveintegerfield max_words
        jsonfield rubric
    }
    WritingSubmission {
        uuid id PK
        uuid user_id FK
        uuid writing_exercise_id FK
        uuidfield client_submission_uuid
        textfield submission_text
        positiveintegerfield word_count
        charfield status
        datetimefield submitted_at
    }
    WritingFeedback {
        uuid id PK
        uuid submission_id FK
        charfield source
        charfield provider
        textfield feedback_text
        jsonfield corrections
        jsonfield rubric_scores
        uuid created_by_id FK
    }
    GrammarTopic {
        uuid id PK
        slugfield slug
        charfield title
        charfield cefr_level
        charfield category
        textfield description
    }
    GrammarRule {
        uuid id PK
        uuid topic_id FK
        charfield title
        textfield explanation
        charfield formula
        textfield common_mistakes
        positiveintegerfield sort_order
    }
    GrammarExample {
        uuid id PK
        uuid rule_id FK
        textfield example_text
        booleanfield is_correct_example
        uuid audio_media_id FK
        positiveintegerfield sort_order
    }
    GrammarExercise {
        uuid id PK
        uuid exercise_id FK
        uuid topic_id FK
        uuid rule_id FK
    }
    GrammarLesson {
        uuid id PK
        uuid lesson_id FK
        uuid topic_id FK
        positiveintegerfield sort_order
        booleanfield is_primary
    }
    Dialogue {
        uuid id PK
        charfield title
        charfield situation
        charfield cefr_level
        uuid audio_id FK
        uuid lesson_id FK
        charfield status
        charfield source
    }
    DialogueLine {
        uuid id PK
        uuid dialogue_id FK
        uuid speaker_id FK
        textfield line_text
        positiveintegerfield start_ms
        positiveintegerfield end_ms
        positiveintegerfield sort_order
    }
    DialogueSpeaker {
        uuid id PK
        uuid dialogue_id FK
        charfield character_name
        uuid audio_speaker_id FK
        charfield role_description
    }
    Story {
        uuid id PK
        charfield title
        textfield summary
        charfield cefr_level
        uuid cover_media_id FK
        uuid audio_id FK
        positiveintegerfield estimated_minutes
        charfield status
    }
    StorySection {
        uuid id PK
        uuid story_id FK
        charfield title
        textfield body
        uuid passage_id FK
        uuid audio_segment_id FK
        positiveintegerfield sort_order
    }
    StoryVocabulary {
        uuid id PK
        uuid story_id FK
        uuid vocabulary_id FK
        uuid section_id FK
        positiveintegerfield sort_order
    }
    StoryQuestion {
        uuid id PK
        uuid story_id FK
        uuid section_id FK
        uuid question_id FK
        positiveintegerfield sort_order
    }
    Exercise {
        uuid id PK
    }
    ExerciseQuestion {
        uuid id PK
    }
    Language {
        uuid id PK
    }
    Lesson {
        uuid id PK
    }
    MediaAsset {
        uuid id PK
    }
    User {
        uuid id PK
    }
    Vocabulary {
        uuid id PK
    }
    MediaAsset ||--|| AudioAsset : "media"
    AudioAsset ||--o{ AudioTranscript : "audio"
    Language ||--o{ AudioTranscript : "language"
    AudioAsset ||--o{ AudioSegment : "audio"
    AudioSpeaker |o--o{ AudioSegment : "speaker"
    Exercise ||--|| ListeningExercise : "exercise"
    AudioAsset ||--o{ ListeningExercise : "audio"
    AudioTranscript |o--o{ ListeningExercise : "transcript"
    ListeningExercise ||--o{ ListeningQuestion : "listening_exercise"
    ExerciseQuestion ||--|| ListeningQuestion : "question"
    AudioSegment |o--o{ ListeningQuestion : "segment"
    Exercise ||--|| SpeakingExercise : "exercise"
    AudioAsset |o--o{ SpeakingExercise : "model_audio"
    Exercise ||--|| PronunciationExercise : "exercise"
    AudioAsset |o--o{ PronunciationExercise : "model_audio"
    Vocabulary |o--o{ PronunciationExercise : "vocabulary"
    User ||--o{ SpeakingAttempt : "user"
    SpeakingExercise |o--o{ SpeakingAttempt : "speaking_exercise"
    PronunciationExercise |o--o{ SpeakingAttempt : "pronunciation_exercise"
    MediaAsset ||--o{ SpeakingAttempt : "recording_media"
    SpeakingAttempt ||--o{ SpeakingFeedback : "attempt"
    User |o--o{ SpeakingFeedback : "created_by"
    SpeakingAttempt ||--|| PronunciationResult : "attempt"
    AudioAsset |o--o{ ReadingPassage : "audio"
    Exercise ||--|| ReadingExercise : "exercise"
    ReadingPassage ||--o{ ReadingExercise : "passage"
    ReadingExercise ||--o{ ReadingQuestion : "reading_exercise"
    ExerciseQuestion ||--|| ReadingQuestion : "question"
    Exercise ||--|| WritingExercise : "exercise"
    User ||--o{ WritingSubmission : "user"
    WritingExercise ||--o{ WritingSubmission : "writing_exercise"
    WritingSubmission ||--o{ WritingFeedback : "submission"
    User |o--o{ WritingFeedback : "created_by"
    GrammarTopic ||--o{ GrammarRule : "topic"
    GrammarRule ||--o{ GrammarExample : "rule"
    MediaAsset |o--o{ GrammarExample : "audio_media"
    Exercise ||--|| GrammarExercise : "exercise"
    GrammarTopic ||--o{ GrammarExercise : "topic"
    GrammarRule |o--o{ GrammarExercise : "rule"
    Lesson ||--o{ GrammarLesson : "lesson"
    GrammarTopic ||--o{ GrammarLesson : "topic"
    AudioAsset |o--o{ Dialogue : "audio"
    Lesson |o--o{ Dialogue : "lesson"
    Dialogue ||--o{ DialogueLine : "dialogue"
    DialogueSpeaker ||--o{ DialogueLine : "speaker"
    Dialogue ||--o{ DialogueSpeaker : "dialogue"
    AudioSpeaker |o--o{ DialogueSpeaker : "audio_speaker"
    MediaAsset |o--o{ Story : "cover_media"
    AudioAsset |o--o{ Story : "audio"
    Story ||--o{ StorySection : "story"
    ReadingPassage |o--o{ StorySection : "passage"
    AudioSegment |o--o{ StorySection : "audio_segment"
    Story ||--o{ StoryVocabulary : "story"
    Vocabulary ||--o{ StoryVocabulary : "vocabulary"
    StorySection |o--o{ StoryVocabulary : "section"
    Story ||--o{ StoryQuestion : "story"
    StorySection |o--o{ StoryQuestion : "section"
    ExerciseQuestion ||--|| StoryQuestion : "question"
```

## 12. Overall System ERD

Major entities only; every domain above connects through User, Course/Lesson/Exercise content, MediaAsset, and Language. Full relationships are in diagrams 1–11.

```mermaid
erDiagram
    User {
        uuid id PK
        emailfield email
        charfield password
        booleanfield is_active
        booleanfield is_staff
        booleanfield is_superuser
    }
    Course {
        uuid id PK
        uuid category_id FK
        uuid series_id FK
        slugfield slug
        charfield title
        charfield subtitle
        textfield description
        charfield cefr_from
        uuid cover_media_id FK
    }
    CourseCategory {
        uuid id PK
        slugfield slug
        charfield name
        textfield description
        charfield icon_name
        positiveintegerfield sort_order
    }
    CourseSeries {
        uuid id PK
        slugfield slug
        charfield title
        charfield publisher
        textfield description
        charfield source
    }
    Unit {
        uuid id PK
        uuid course_id FK
        uuid course_level_id FK
        slugfield slug
        charfield title
        textfield description
        charfield cefr_level
        positiveintegerfield sort_order
        uuid content_version_id FK
    }
    Lesson {
        uuid id PK
        uuid unit_id FK
        slugfield slug
        charfield title
        textfield summary
        charfield cefr_level
        charfield skill_focus
        uuid content_version_id FK
    }
    Exercise {
        uuid id PK
        uuid lesson_id FK
        uuid lesson_section_id FK
        uuid exercise_type_id FK
        charfield title
        charfield cefr_level
        charfield skill
        positiveintegerfield difficulty
        positiveintegerfield xp_value
    }
    ExerciseAttempt {
        uuid id PK
        uuid user_id FK
        uuid exercise_id FK
        uuidfield client_attempt_uuid
        charfield status
        decimalfield score_percent
        positiveintegerfield correct_count
        positiveintegerfield total_count
        uuid content_version_id FK
    }
    Assessment {
        uuid id PK
        uuid course_id FK
        charfield title
        charfield assessment_type
        charfield cefr_from
        charfield cefr_to
        positiveintegerfield time_limit_minutes
    }
    Vocabulary {
        uuid id PK
        charfield lemma
        charfield normalized_lemma
        charfield entry_type
        charfield part_of_speech
        charfield ipa
    }
    UserVocabulary {
        uuid id PK
        uuid user_id FK
        uuid vocabulary_id FK
        charfield status
        booleanfield is_bookmarked
        textfield personal_note
        charfield source
        datetimefield first_seen_at
    }
    ReviewSchedule {
        uuid id PK
        uuid user_id FK
        charfield item_type
        uuid vocabulary_id FK
        datetimefield due_at
        decimalfield interval_days
        charfield state
        charfield algorithm
    }
    UserLessonProgress {
        uuid id PK
        uuid user_id FK
        uuid lesson_id FK
        charfield status
        decimalfield best_score_percent
        positiveintegerfield attempts_count
        datetimefield first_completed_at
        datetimefield last_studied_at
        uuid content_version_id FK
    }
    DailyLearningPlan {
        uuid id PK
        uuid user_id FK
        datefield plan_date
        datetimefield generated_at
        charfield generator_version
        charfield status
        positiveintegerfield target_minutes
    }
    XPTransaction {
        uuid id PK
        uuid user_id FK
        integerfield amount
        charfield reason
        charfield source_type
        uuidfield source_id
        charfield idempotency_key
        uuid reverses_id FK
    }
    Streak {
        uuid id PK
        uuid user_id FK
        positiveintegerfield current_length
        positiveintegerfield longest_length
        datefield last_active_date
        positiveintegerfield freeze_count
        jsonfield freeze_used_dates
    }
    Subscription {
        uuid id PK
        uuid user_id FK
        uuid plan_id FK
        charfield store
        charfield store_subscription_id
        charfield status
        datetimefield started_at
        datetimefield current_period_start
    }
    UserEntitlement {
        uuid id PK
        uuid user_id FK
        uuid entitlement_id FK
        charfield source
        charfield source_reference
        datetimefield starts_at
        datetimefield expires_at
        datetimefield revoked_at
    }
    AdvertisementPlacement {
        uuid id PK
        charfield placement_key
        charfield screen
        charfield ad_format
        charfield ad_unit_id
        positiveintegerfield frequency_cap_per_day
    }
    Notification {
        uuid id PK
        uuid user_id FK
        charfield notification_type
        charfield title
        textfield body
        charfield deep_link
        jsonfield data
    }
    LearningEvent {
        uuid id PK
        uuid user_id FK
        charfield event_name
        positiveintegerfield event_version
        uuidfield session_id
        jsonfield properties
        datetimefield occurred_at
    }
    SyncOperation {
        uuid id PK
        uuid user_id FK
        uuid device_id FK
        uuidfield client_operation_uuid
        charfield operation_type
        charfield entity_type
        uuidfield entity_id
        charfield payload_hash
    }
    MediaAsset {
        uuid id PK
        charfield object_key
        charfield bucket
        charfield media_type
        charfield mime_type
        bigintegerfield size_bytes
        uuid uploaded_by_id FK
    }
    Language {
        uuid id PK
        charfield code
        charfield name
        charfield native_name
        booleanfield is_rtl
        booleanfield is_ui_supported
        uuid fallback_language_id FK
    }
    CourseCategory ||--o{ Course : "category"
    CourseSeries |o--o{ Course : "series"
    MediaAsset |o--o{ Course : "cover_media"
    Course ||--o{ Unit : "course"
    Unit ||--o{ Lesson : "unit"
    Lesson |o--o{ Exercise : "lesson"
    User ||--o{ ExerciseAttempt : "user"
    Exercise ||--o{ ExerciseAttempt : "exercise"
    Course |o--o{ Assessment : "course"
    User ||--o{ UserVocabulary : "user"
    Vocabulary ||--o{ UserVocabulary : "vocabulary"
    User ||--o{ ReviewSchedule : "user"
    Vocabulary |o--o{ ReviewSchedule : "vocabulary"
    User ||--o{ UserLessonProgress : "user"
    Lesson ||--o{ UserLessonProgress : "lesson"
    User ||--o{ DailyLearningPlan : "user"
    User ||--o{ XPTransaction : "user"
    XPTransaction |o--o{ XPTransaction : "reverses"
    User ||--|| Streak : "user"
    User ||--o{ Subscription : "user"
    User ||--o{ UserEntitlement : "user"
    User ||--o{ Notification : "user"
    User |o--o{ LearningEvent : "user"
    User ||--o{ SyncOperation : "user"
    User |o--o{ MediaAsset : "uploaded_by"
    Language |o--o{ Language : "fallback_language"
```

## Relationship notes and overlap resolutions

- **VocabularyReview vs ReviewSchedule/ReviewAnswer:** `UserVocabulary` is the
  notebook entry; `VocabularyReview` is the per-user-item SRS *state snapshot*
  (grade, repetitions, lapses, algorithm parameters); `ReviewSchedule` is the
  generic scheduling record (due time, interval, state) shared by item types;
  `ReviewAnswer` is the immutable event history. One canonical responsibility
  each — no duplicated history.
- **Story vs ReadingPassage:** `ReadingPassage` is a single self-contained
  text; `Story` is a serialized work of `StorySection`s, and a section may
  reference a passage instead of copying text.
- **AudioSpeaker vs DialogueSpeaker:** `AudioSpeaker` is the shared voice
  registry; `DialogueSpeaker` is a character in one dialogue, optionally
  voiced by an `AudioSpeaker`.
- **QuestionAnswer vs AnswerKey:** `QuestionAnswer` is the server-only grading
  key; `AnswerKey` is a teacher-facing document. Neither is serialized to
  student clients before an attempt.
- **Progress aggregates:** `UserLessonProgress` and attempt/review history are
  sources of truth; course/unit/daily aggregates are rebuildable caches.
- **XP:** `XPTransaction` is the ledger; balances, league XP, and leaderboard
  snapshots are derived. `idempotency_key` uniqueness prevents duplicate awards.
- **Entitlements:** `Subscription`/`PurchaseReceipt` are evidence;
  `UserEntitlement` is the server-authoritative effective grant checked on
  gated requests. Client purchase status is never trusted.
- **BR-ADS-01:** `AdvertisementPlacement` has a check constraint excluding
  `home_screen`; there is no placement row, flag, or config that can enable
  HomeScreen ads.

## Design validation review (Day 3 §14)

| Check | Result |
|---|---|
| Missing relationships | Every domain connects via User, content tree, MediaAsset, or Language; orphan check over the registry found no isolated model |
| Duplicate entities | Overlaps resolved explicitly: VocabularyReview/ReviewSchedule/ReviewAnswer, Story/ReadingPassage, AudioSpeaker/DialogueSpeaker, QuestionAnswer/AnswerKey |
| Circular dependencies | App graph is acyclic under Day 2 tiers (core → accounts → content → progress/review/gamification → monetization/notifications; analytics read-only); cross-app FKs use string references; sync models assigned to `progress`, not `core`, to keep `core` dependency-free |
| Cardinality | 1:1 for profile/settings/privacy/language-preference/streak/sync-state and exercise-extension bindings; M2M only for tags and entitlement-plan mapping |
| Foreign keys / on_delete | PROTECT for content and history, CASCADE for owned children, SET_NULL for optional references — stated per field in the specification |
| Unique constraints | Natural keys, partial one-active rules, and idempotency keys listed per model |
| Indexes | Each non-FK index maps to a named query pattern in database_indexing_strategy.md |
| Integrity | Check constraints for ranges and exactly-one-target rules; cross-row rules assigned to services in database_business_rules.md |
| Over-complex abstractions | Generic exercise engine + thin skill bindings; no polymorphic content FKs except ContentTranslation/ContentAnalytics (allow-listed type + UUID, justified) |
| Unnecessary tables | 6 supporting models only, each justified in the registry; future-phase models designed but not built in MVP |
| Scalability risks | High-volume append-only tables identified with partitioning triggers; aggregates rebuildable; no capacity claim without load testing |
| Architecture consistency | 22 Day 2 apps all own models; Drift local DB mirrors published content/progress/outbox only; Redis holds no source of truth; media in object storage |
