# Database Schema: LearnOS — AI-Powered Personalized Learning OS

## Overview

The application uses **Supabase (PostgreSQL + pgvector)** as the primary data store. This document describes the logical schema for LearnOS. All schema changes must be applied via migrations. Data is consumed by Student, Instructor, and Admin interfaces; auth and RBAC scope access per role. See docs/PRD.md.

---

## Conventions

- **Primary keys:** UUID `id` for all main entities.
- **Timestamps:** `created_at`, `updated_at` (timestamptz, default now()) on all core tables.
- **Soft delete:** Use `deleted_at` (timestamptz, nullable) where soft delete is required; filter in queries.
- **Tenancy:** Include `organization_id` on all business tables; enforce via RLS.
- **Indexes:** Add indexes for foreign keys, common filters (status, organization_id, created_at), and search.
- **Naming:** snake_case for all tables and columns. Singular table names for entities.

---

## Enums (PostgreSQL)

```sql
CREATE TYPE course_status AS ENUM ('draft', 'review', 'published', 'archived');
CREATE TYPE lesson_type AS ENUM ('video', 'text', 'pdf', 'slides', 'code', 'interactive');
CREATE TYPE content_type AS ENUM ('markdown', 'html', 'url', 'file');
CREATE TYPE enrollment_status AS ENUM ('active', 'completed', 'dropped', 'suspended');
CREATE TYPE progress_status AS ENUM ('not_started', 'in_progress', 'completed');
CREATE TYPE assessment_type AS ENUM ('quiz', 'exam', 'pre_assessment', 'practice');
CREATE TYPE question_type AS ENUM ('mcq', 'multi_select', 'true_false', 'short_answer', 'coding', 'essay');
CREATE TYPE difficulty_level AS ENUM ('beginner', 'intermediate', 'advanced', 'expert');
CREATE TYPE knowledge_node_type AS ENUM ('concept', 'skill', 'topic', 'prerequisite');
CREATE TYPE certificate_status AS ENUM ('issued', 'expired', 'revoked');
CREATE TYPE notification_type AS ENUM ('system', 'achievement', 'deadline', 'recommendation', 'instructor', 'enrollment', 'assessment');
CREATE TYPE user_role AS ENUM ('admin', 'instructor', 'student', 'org_manager');
CREATE TYPE sender_type AS ENUM ('student', 'ai', 'system');
CREATE TYPE document_status AS ENUM ('pending', 'processing', 'ready', 'failed');
CREATE TYPE edge_type AS ENUM ('prerequisite', 'related', 'builds_on');
CREATE TYPE feedback_type AS ENUM ('thumbs_up', 'thumbs_down', 'skip', 'enroll');
CREATE TYPE video_event_type AS ENUM ('play', 'pause', 'seek', 'speed_change', 'segment_watched', 'buffer', 'complete');
```

---

## Core Entities

### tenants

- **Purpose:** Multi-tenant organization isolation.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK, default gen_random_uuid() | |
| `name` | text | NOT NULL | Organization name |
| `slug` | text | NOT NULL, UNIQUE | URL-safe identifier |
| `domain` | text | NULLABLE | Custom domain |
| `settings` | jsonb | DEFAULT '{}' | Feature flags, branding, limits |
| `plan` | text | DEFAULT 'starter' | starter, pro, enterprise |
| `max_learners` | int | DEFAULT 100 | Plan limit |
| `max_storage_gb` | int | DEFAULT 50 | Storage limit |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `slug` (unique).

---

### users

- **Purpose:** Identity for admins, instructors, students; linked to Supabase Auth.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK, default gen_random_uuid() | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `auth_id` | uuid | NOT NULL, UNIQUE | Supabase Auth user ID |
| `email` | text | NOT NULL | |
| `display_name` | text | NOT NULL | |
| `avatar_url` | text | NULLABLE | |
| `role` | user_role | NOT NULL | admin, instructor, student, org_manager |
| `is_active` | boolean | DEFAULT true | |
| `metadata` | jsonb | DEFAULT '{}' | Preferences, onboarding data |
| `last_login_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `email`, `auth_id` (unique), `role`.

---

### user_profiles

- **Purpose:** Extended learner profile for personalization and recommendations.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK, default gen_random_uuid() | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL, UNIQUE | |
| `goals` | jsonb | DEFAULT '[]' | Learning goals |
| `experience_level` | difficulty_level | NULLABLE | Self-assessed level |
| `role_title` | text | NULLABLE | Job role (for L&D) |
| `interests` | jsonb | DEFAULT '[]' | Topic interests |
| `preferred_learning_style` | text | NULLABLE | visual, reading, hands-on |
| `daily_time_budget_minutes` | int | DEFAULT 30 | Available time per day |
| `onboarding_completed` | boolean | DEFAULT false | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `user_id` (unique), `organization_id`.

---

### courses

- **Purpose:** Course entity with metadata, status, and ownership.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK, default gen_random_uuid() | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `instructor_id` | uuid | FK → users.id, NOT NULL | |
| `title` | text | NOT NULL | |
| `slug` | text | NOT NULL | URL-safe, unique within org |
| `description` | text | NULLABLE | |
| `thumbnail_url` | text | NULLABLE | |
| `category` | text | NULLABLE | |
| `tags` | jsonb | DEFAULT '[]' | |
| `difficulty` | difficulty_level | NOT NULL | |
| `status` | course_status | DEFAULT 'draft' | |
| `estimated_hours` | float | NULLABLE | |
| `prerequisites` | jsonb | DEFAULT '[]' | Course IDs |
| `version` | int | DEFAULT 1 | |
| `rating_avg` | float | DEFAULT 0.0 | Cached average |
| `rating_count` | int | DEFAULT 0 | |
| `enrollment_count` | int | DEFAULT 0 | Cached count |
| `published_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |
| `deleted_at` | timestamptz | NULLABLE | |

**Indexes:** `organization_id`, `instructor_id`, `status`, `category`, `difficulty`, `created_at`.
**Unique:** `(organization_id, slug)`.

---

### course_sections

- **Purpose:** Ordered sections within a course.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `title` | text | NOT NULL | |
| `description` | text | NULLABLE | |
| `order_index` | int | NOT NULL | Sort order |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `course_id`, `organization_id`.
**Unique:** `(course_id, order_index)`.

---

### lessons

- **Purpose:** Individual lesson within a section.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `section_id` | uuid | FK → course_sections.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | Denormalized for fast queries |
| `title` | text | NOT NULL | |
| `type` | lesson_type | NOT NULL | video, text, pdf, etc. |
| `content_url` | text | NULLABLE | S3 URL for video/PDF |
| `content_text` | text | NULLABLE | Markdown/HTML for text lessons |
| `duration_minutes` | int | NULLABLE | |
| `order_index` | int | NOT NULL | |
| `is_free_preview` | boolean | DEFAULT false | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `section_id`, `course_id`, `organization_id`.
**Unique:** `(section_id, order_index)`.

---

### lesson_content

- **Purpose:** Chunked and embedded content for RAG retrieval.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `lesson_id` | uuid | FK → lessons.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `content` | text | NOT NULL | Chunk text |
| `embedding` | vector(1536) | NULLABLE | pgvector embedding |
| `chunk_index` | int | NOT NULL | Order within lesson |
| `metadata` | jsonb | DEFAULT '{}' | page, section, source |
| `status` | document_status | DEFAULT 'pending' | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `lesson_id`, `course_id`, `organization_id`, `status`.
**Vector index:** IVFFlat or HNSW on `embedding` for similarity search.

---

### learning_paths

- **Purpose:** Personalized or curated learning paths.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NULLABLE | NULL for template paths |
| `title` | text | NOT NULL | |
| `description` | text | NULLABLE | |
| `goal` | text | NULLABLE | Target skill/outcome |
| `is_ai_generated` | boolean | DEFAULT false | |
| `is_template` | boolean | DEFAULT false | Reusable template |
| `estimated_hours` | float | NULLABLE | |
| `status` | progress_status | DEFAULT 'not_started' | |
| `completed_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `status`, `is_template`.

---

### learning_path_nodes

- **Purpose:** Ordered items in a learning path (courses, lessons, assessments).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `path_id` | uuid | FK → learning_paths.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NULLABLE | |
| `lesson_id` | uuid | FK → lessons.id, NULLABLE | |
| `assessment_id` | uuid | FK → assessments.id, NULLABLE | |
| `knowledge_node_id` | uuid | FK → knowledge_graph_nodes.id, NULLABLE | |
| `order_index` | int | NOT NULL | |
| `is_milestone` | boolean | DEFAULT false | |
| `status` | progress_status | DEFAULT 'not_started' | |
| `completed_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `path_id`, `organization_id`, `status`.
**Unique:** `(path_id, order_index)`.

---

### enrollments

- **Purpose:** Student enrollment in a course.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `status` | enrollment_status | DEFAULT 'active' | |
| `progress_percentage` | float | DEFAULT 0.0 | Cached |
| `enrolled_at` | timestamptz | DEFAULT now() | |
| `completed_at` | timestamptz | NULLABLE | |
| `last_accessed_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `course_id`, `status`.
**Unique:** `(user_id, course_id)`.

---

### progress_records

- **Purpose:** Course-level progress tracking.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `lessons_completed` | int | DEFAULT 0 | |
| `lessons_total` | int | DEFAULT 0 | |
| `time_spent_minutes` | int | DEFAULT 0 | |
| `last_lesson_id` | uuid | FK → lessons.id, NULLABLE | Resume point |
| `status` | progress_status | DEFAULT 'not_started' | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `course_id`.
**Unique:** `(user_id, course_id)`.

---

### lesson_progress

- **Purpose:** Per-lesson progress tracking.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `lesson_id` | uuid | FK → lessons.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `status` | progress_status | DEFAULT 'not_started' | |
| `percentage_complete` | float | DEFAULT 0.0 | Video watch %, scroll % |
| `time_spent_minutes` | int | DEFAULT 0 | |
| `completed_at` | timestamptz | NULLABLE | |
| `last_position_seconds` | int | DEFAULT 0 | Video resume position |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `user_id`, `lesson_id`, `course_id`, `organization_id`.
**Unique:** `(user_id, lesson_id)`.

---

### assessments

- **Purpose:** Assessments (quizzes, exams, pre-assessments).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `section_id` | uuid | FK → course_sections.id, NULLABLE | |
| `title` | text | NOT NULL | |
| `description` | text | NULLABLE | |
| `type` | assessment_type | NOT NULL | |
| `time_limit_minutes` | int | NULLABLE | NULL = untimed |
| `passing_score` | float | DEFAULT 70.0 | Percentage |
| `max_attempts` | int | DEFAULT 3 | |
| `randomize_questions` | boolean | DEFAULT true | |
| `show_explanations` | boolean | DEFAULT true | |
| `is_adaptive` | boolean | DEFAULT false | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `course_id`, `section_id`, `type`.

---

### assessment_questions

- **Purpose:** Questions within an assessment.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `assessment_id` | uuid | FK → assessments.id, NOT NULL | |
| `type` | question_type | NOT NULL | |
| `content` | text | NOT NULL | Question text (markdown) |
| `options` | jsonb | NULLABLE | For MCQ/multi-select |
| `correct_answer` | jsonb | NOT NULL | Encrypted or hashed |
| `explanation` | text | NULLABLE | Shown after answer |
| `points` | float | DEFAULT 1.0 | |
| `difficulty` | difficulty_level | NOT NULL | |
| `grading_rubric` | text | NULLABLE | For AI grading of open-ended |
| `knowledge_node_id` | uuid | FK → knowledge_graph_nodes.id, NULLABLE | Maps to concept |
| `order_index` | int | NOT NULL | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `assessment_id`, `organization_id`, `difficulty`, `knowledge_node_id`.

---

### assessment_submissions

- **Purpose:** Student's submission of an assessment.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `assessment_id` | uuid | FK → assessments.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `attempt_number` | int | NOT NULL | |
| `score` | float | NULLABLE | Percentage, set after grading |
| `total_points` | float | NULLABLE | |
| `earned_points` | float | NULLABLE | |
| `passed` | boolean | NULLABLE | |
| `time_taken_minutes` | float | NULLABLE | |
| `started_at` | timestamptz | NOT NULL | |
| `submitted_at` | timestamptz | NULLABLE | |
| `graded_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `assessment_id`, `user_id`, `submitted_at`.
**Unique:** `(assessment_id, user_id, attempt_number)`.

---

### assessment_answers

- **Purpose:** Individual answers within a submission.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `submission_id` | uuid | FK → assessment_submissions.id, NOT NULL | |
| `question_id` | uuid | FK → assessment_questions.id, NOT NULL | |
| `answer` | jsonb | NOT NULL | Student's answer |
| `is_correct` | boolean | NULLABLE | |
| `points_earned` | float | DEFAULT 0.0 | |
| `ai_feedback` | text | NULLABLE | AI grading feedback |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `submission_id`, `question_id`, `organization_id`.

---

### knowledge_graph_nodes

- **Purpose:** Concepts/skills in the knowledge graph.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `name` | text | NOT NULL | Concept name |
| `description` | text | NULLABLE | |
| `type` | knowledge_node_type | NOT NULL | |
| `difficulty` | difficulty_level | NULLABLE | |
| `course_id` | uuid | FK → courses.id, NULLABLE | Primary course mapping |
| `lesson_id` | uuid | FK → lessons.id, NULLABLE | Primary lesson mapping |
| `metadata` | jsonb | DEFAULT '{}' | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `type`, `course_id`, `lesson_id`.
**Unique:** `(organization_id, name)`.

---

### knowledge_graph_edges

- **Purpose:** Relationships between knowledge graph nodes.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `source_node_id` | uuid | FK → knowledge_graph_nodes.id, NOT NULL | |
| `target_node_id` | uuid | FK → knowledge_graph_nodes.id, NOT NULL | |
| `edge_type` | edge_type | NOT NULL | prerequisite, related, builds_on |
| `weight` | float | DEFAULT 1.0 | Strength of relationship |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `source_node_id`, `target_node_id`.
**Unique:** `(source_node_id, target_node_id, edge_type)`.

---

### recommendations

- **Purpose:** Pre-computed recommendations per user.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `score` | float | NOT NULL | Relevance score |
| `reason` | text | NULLABLE | "Because you liked..." |
| `algorithm` | text | NOT NULL | collaborative, content_based, hybrid |
| `rank` | int | NOT NULL | Position in recommendation list |
| `is_dismissed` | boolean | DEFAULT false | |
| `computed_at` | timestamptz | NOT NULL | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `score DESC`, `computed_at`.

---

### recommendation_feedback

- **Purpose:** User feedback on recommendations for model improvement.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `recommendation_id` | uuid | FK → recommendations.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `feedback` | feedback_type | NOT NULL | thumbs_up, thumbs_down, skip, enroll |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `feedback`, `created_at`.

---

### video_events

- **Purpose:** Raw video engagement events for analytics.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `lesson_id` | uuid | FK → lessons.id, NOT NULL | |
| `event_type` | video_event_type | NOT NULL | |
| `position_seconds` | float | NOT NULL | Current playback position |
| `duration_seconds` | float | NULLABLE | For segment_watched events |
| `playback_speed` | float | DEFAULT 1.0 | |
| `metadata` | jsonb | DEFAULT '{}' | Additional event data |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `lesson_id`, `user_id`, `event_type`, `created_at`.
**Note:** High-volume table. Partition by `created_at` monthly. Archive older than 90 days.

---

### certificates

- **Purpose:** Completion certificates.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NULLABLE | |
| `path_id` | uuid | FK → learning_paths.id, NULLABLE | |
| `verification_code` | text | NOT NULL, UNIQUE | Public verification |
| `title` | text | NOT NULL | |
| `status` | certificate_status | DEFAULT 'issued' | |
| `pdf_url` | text | NULLABLE | S3 URL |
| `issued_at` | timestamptz | NOT NULL | |
| `expires_at` | timestamptz | NULLABLE | For compliance courses |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `verification_code` (unique), `course_id`.

---

### discussions

- **Purpose:** Course-level discussion threads.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NOT NULL | |
| `lesson_id` | uuid | FK → lessons.id, NULLABLE | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `title` | text | NOT NULL | |
| `content` | text | NOT NULL | |
| `is_pinned` | boolean | DEFAULT false | |
| `is_resolved` | boolean | DEFAULT false | |
| `upvote_count` | int | DEFAULT 0 | |
| `reply_count` | int | DEFAULT 0 | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `course_id`, `lesson_id`, `user_id`, `created_at`.

---

### discussion_replies

- **Purpose:** Replies to discussion threads.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `discussion_id` | uuid | FK → discussions.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `content` | text | NOT NULL | |
| `is_best_answer` | boolean | DEFAULT false | |
| `is_ai_generated` | boolean | DEFAULT false | |
| `upvote_count` | int | DEFAULT 0 | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `discussion_id`, `organization_id`, `created_at`.

---

### notifications

- **Purpose:** User notifications.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `type` | notification_type | NOT NULL | |
| `title` | text | NOT NULL | |
| `message` | text | NOT NULL | |
| `data` | jsonb | DEFAULT '{}' | Link, action, context |
| `is_read` | boolean | DEFAULT false | |
| `read_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `is_read`, `type`, `created_at`.

---

### gamification_points

- **Purpose:** Track XP points and activities.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `points` | int | NOT NULL | Points earned |
| `reason` | text | NOT NULL | lesson_complete, quiz_pass, streak, etc. |
| `source_type` | text | NULLABLE | lesson, assessment, streak |
| `source_id` | uuid | NULLABLE | ID of source entity |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `created_at`.

---

### badges

- **Purpose:** Badge definitions.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NULLABLE | NULL = global badge |
| `name` | text | NOT NULL | |
| `description` | text | NOT NULL | |
| `icon_url` | text | NULLABLE | |
| `criteria` | jsonb | NOT NULL | Conditions to earn |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`.

---

### user_badges

- **Purpose:** Badges earned by users.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `badge_id` | uuid | FK → badges.id, NOT NULL | |
| `earned_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `badge_id`.
**Unique:** `(user_id, badge_id)`.

---

### streaks

- **Purpose:** Learning streak tracking.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL, UNIQUE | |
| `current_streak` | int | DEFAULT 0 | |
| `longest_streak` | int | DEFAULT 0 | |
| `last_activity_date` | date | NULLABLE | |
| `streak_protected` | boolean | DEFAULT false | Used streak freeze |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id` (unique).

---

### ai_tutor_conversations

- **Purpose:** AI tutor chat conversations.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NOT NULL | |
| `course_id` | uuid | FK → courses.id, NULLABLE | |
| `lesson_id` | uuid | FK → lessons.id, NULLABLE | |
| `title` | text | NULLABLE | Auto-generated from first message |
| `message_count` | int | DEFAULT 0 | |
| `created_at` | timestamptz | DEFAULT now() | |
| `updated_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `user_id`, `course_id`, `lesson_id`, `created_at`.

---

### ai_tutor_messages

- **Purpose:** Messages within AI tutor conversations.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `conversation_id` | uuid | FK → ai_tutor_conversations.id, NOT NULL | |
| `sender_type` | sender_type | NOT NULL | student, ai, system |
| `content` | text | NOT NULL | |
| `citations` | jsonb | DEFAULT '[]' | Source chunks referenced |
| `confidence` | float | NULLABLE | AI confidence score |
| `tokens_used` | int | NULLABLE | Total tokens for this message |
| `cost_usd` | float | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `conversation_id`, `organization_id`, `created_at`.

---

### ai_decision_logs

- **Purpose:** Audit trail for every AI decision (FERPA compliance, debugging, cost tracking).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `user_id` | uuid | FK → users.id, NULLABLE | |
| `agent_type` | text | NOT NULL | intent, tutor, recommendation, grading, path_generation |
| `model` | text | NOT NULL | gpt-4o, haiku, embedding, custom |
| `input_tokens` | int | NULLABLE | |
| `output_tokens` | int | NULLABLE | |
| `decision` | jsonb | NOT NULL | What was decided |
| `confidence` | float | NULLABLE | |
| `cost_usd` | float | NULLABLE | |
| `latency_ms` | int | NULLABLE | |
| `success` | boolean | DEFAULT true | |
| `error` | text | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `agent_type`, `user_id`, `created_at`.

---

### audit_logs

- **Purpose:** Action trail for compliance (FERPA, GDPR).

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `actor_id` | uuid | FK → users.id, NULLABLE | |
| `action` | text | NOT NULL | e.g., course.created, user.enrolled |
| `resource_type` | text | NOT NULL | course, user, assessment, etc. |
| `resource_id` | uuid | NULLABLE | |
| `details` | jsonb | DEFAULT '{}' | |
| `ip_address` | text | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `actor_id`, `resource_type`, `action`, `created_at`.

---

### api_keys

- **Purpose:** API key management for integrations and developer access.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| `id` | uuid | PK | |
| `organization_id` | uuid | FK → tenants.id, NOT NULL | |
| `name` | text | NOT NULL | |
| `key_hash` | text | NOT NULL | Hashed key |
| `scopes` | jsonb | DEFAULT '["read"]' | Allowed scopes |
| `expires_at` | timestamptz | NULLABLE | |
| `last_used_at` | timestamptz | NULLABLE | |
| `created_at` | timestamptz | DEFAULT now() | |

**Indexes:** `organization_id`, `key_hash`.

---

## Row Level Security (RLS)

Enable RLS on all tenant-scoped tables. Policy pattern:

```sql
-- Example for courses table
ALTER TABLE courses ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON courses
  USING (organization_id = current_setting('app.current_org_id')::uuid);

CREATE POLICY tenant_insert ON courses
  FOR INSERT WITH CHECK (organization_id = current_setting('app.current_org_id')::uuid);
```

**Apply to all tables with `organization_id`.**

Additional role-based policies:
- `enrollments`: Students can only read/modify their own enrollments.
- `progress_records`, `lesson_progress`: Students can only read/modify their own progress.
- `assessment_submissions`, `assessment_answers`: Students can only read their own submissions. Instructors can read submissions for their courses.
- `ai_tutor_conversations`, `ai_tutor_messages`: Students can only access their own conversations.
- `notifications`: Users can only read their own notifications.
- `audit_logs`, `api_keys`: Admin-only access.

---

## Table Count Summary

| Category | Tables | Count |
|----------|--------|-------|
| Core | tenants, users, user_profiles | 3 |
| Courses | courses, course_sections, lessons, lesson_content | 4 |
| Learning | learning_paths, learning_path_nodes, enrollments | 3 |
| Progress | progress_records, lesson_progress, streaks | 3 |
| Assessments | assessments, assessment_questions, assessment_submissions, assessment_answers | 4 |
| Knowledge | knowledge_graph_nodes, knowledge_graph_edges | 2 |
| Recommendations | recommendations, recommendation_feedback | 2 |
| Video | video_events | 1 |
| AI | ai_tutor_conversations, ai_tutor_messages, ai_decision_logs | 3 |
| Social | discussions, discussion_replies | 2 |
| Gamification | gamification_points, badges, user_badges | 3 |
| Platform | certificates, notifications, audit_logs, api_keys | 4 |
| **Total** | | **34** |

---

## References

- **PRD:** docs/PRD.md
- **Architecture:** docs/ARCHITECTURE.md
- **API:** docs/API_SPEC.md
- **Deployment:** docs/DEPLOYMENT.md
