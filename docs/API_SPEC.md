# API Specification: LearnOS — AI-Powered Personalized Learning OS

## Overview

This document defines the API surface for LearnOS. The backend is FastAPI (Python). **API consumers:** (1) **Student UI** (web); (2) **Instructor UI** (web); (3) **Admin UI** (web). All three use the same versioned APIs; access is scoped by RBAC. See docs/PRD.md and docs/ARCHITECTURE.md.

---

## Base and Conventions

- **Base URL:** `https://<api-host>/api/v1` (or per environment).
- **Versioning:** URL path `/api/v1`; new breaking changes under `/api/v2`.
- **Auth:** JWT via Supabase Auth (`Authorization: Bearer <token>`) or API key (`X-API-Key`).
- **Tenant context:** `X-Organization-Id` header or derived from JWT claims. All queries scoped by organization.
- **Responses:** JSON; consistent envelope:
  - Success: `{"data": ..., "message": "ok"}`
  - List: `{"data": [...], "total": N, "next_cursor": "...", "message": "ok"}`
  - Error: `{"error": {"code": "...", "message": "...", "details": ...}}`
- **Status codes:** 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 429 Too Many Requests, 500 Internal Server Error.
- **Pagination:** Cursor-based (`cursor`, `limit`) for all list endpoints. Default limit: 20, max: 100.
- **Rate limiting:** Applied to authenticated endpoints; 429 with `Retry-After` when exceeded.
- **Idempotency:** Support `Idempotency-Key` header for POST where duplicate submission is a risk (enrollment, assessment submission).

---

## 1. Auth

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| POST | `/auth/signup` | Register new user (email, password, role) | Public |
| POST | `/auth/login` | Login, return JWT + refresh token | Public |
| POST | `/auth/refresh` | Refresh access token | Any authenticated |
| POST | `/auth/logout` | Invalidate refresh token | Any authenticated |
| GET | `/auth/me` | Get current user profile and roles | Any authenticated |
| PATCH | `/auth/me` | Update profile (display_name, avatar, preferences) | Any authenticated |
| POST | `/auth/forgot-password` | Send password reset email | Public |
| POST | `/auth/reset-password` | Reset password with token | Public |

---

## 2. Courses

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/courses` | List courses (filters: status, category, difficulty, search; pagination) | Any authenticated |
| GET | `/courses/{id}` | Get course detail (with sections, instructor, stats) | Any authenticated |
| POST | `/courses` | Create course | Instructor, Admin |
| PATCH | `/courses/{id}` | Update course metadata | Instructor (owner), Admin |
| DELETE | `/courses/{id}` | Soft delete course | Instructor (owner), Admin |
| POST | `/courses/{id}/publish` | Publish course (draft → published) | Instructor (owner), Admin |
| POST | `/courses/{id}/archive` | Archive course | Instructor (owner), Admin |
| POST | `/courses/{id}/clone` | Clone course as draft | Instructor, Admin |
| GET | `/courses/{id}/curriculum` | Get full curriculum (sections + lessons in order) | Any authenticated |
| POST | `/courses/{id}/enroll` | Enroll current user in course | Student |
| DELETE | `/courses/{id}/enroll` | Unenroll from course | Student |
| GET | `/courses/{id}/enrollments` | List enrolled students (pagination) | Instructor (owner), Admin |
| GET | `/courses/{id}/reviews` | List reviews and ratings | Any authenticated |
| POST | `/courses/{id}/reviews` | Submit review (rating 1-5, comment) | Student (enrolled) |

---

## 3. Lessons & Content

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/courses/{course_id}/sections` | List sections in order | Any authenticated |
| POST | `/courses/{course_id}/sections` | Create section | Instructor (owner), Admin |
| PATCH | `/sections/{id}` | Update section (title, order) | Instructor (owner), Admin |
| DELETE | `/sections/{id}` | Delete section | Instructor (owner), Admin |
| POST | `/sections/reorder` | Reorder sections (body: ordered IDs) | Instructor (owner), Admin |
| GET | `/sections/{section_id}/lessons` | List lessons in order | Any authenticated |
| POST | `/sections/{section_id}/lessons` | Create lesson | Instructor (owner), Admin |
| GET | `/lessons/{id}` | Get lesson detail (content, type, duration) | Any authenticated (enrolled) |
| PATCH | `/lessons/{id}` | Update lesson | Instructor (owner), Admin |
| DELETE | `/lessons/{id}` | Delete lesson | Instructor (owner), Admin |
| POST | `/lessons/reorder` | Reorder lessons within section | Instructor (owner), Admin |
| POST | `/lessons/{id}/content` | Upload or set lesson content (video, text, PDF) | Instructor (owner), Admin |
| GET | `/lessons/{id}/content` | Get lesson content (signed URL for video/PDF) | Student (enrolled), Instructor |
| POST | `/upload/presigned-url` | Get S3 presigned URL for direct upload | Instructor, Admin |

---

## 4. Learning Paths

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/learning-paths` | List learning paths (filters: status, goal; pagination) | Any authenticated |
| GET | `/learning-paths/{id}` | Get path detail (nodes, progress, milestones) | Any authenticated |
| POST | `/learning-paths` | Create manual learning path | Instructor, Admin |
| PATCH | `/learning-paths/{id}` | Update path metadata | Instructor (owner), Admin |
| DELETE | `/learning-paths/{id}` | Delete learning path | Instructor (owner), Admin |
| POST | `/learning-paths/generate` | AI-generate personalized path (body: goals, experience, role) | Student |
| POST | `/learning-paths/{id}/regenerate` | Re-generate path based on latest assessment data | Student |
| GET | `/learning-paths/{id}/nodes` | Get ordered nodes in path | Any authenticated |
| POST | `/learning-paths/{id}/nodes` | Add node to path | Instructor (owner), Admin |
| PATCH | `/learning-paths/{id}/nodes/{node_id}` | Update node (order, status) | Instructor, Student (own) |
| GET | `/learning-paths/my` | Get current user's active learning path(s) | Student |
| GET | `/learning-paths/{id}/progress` | Get progress on a path (per node) | Student (own), Instructor |

---

## 5. AI Tutor

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| WebSocket | `/ws/tutor/{conversation_id}` | Live AI tutor chat; send question, receive streamed response with citations | Student |
| POST | `/tutor/conversations` | Create new tutor conversation (body: lesson_id or course_id) | Student |
| GET | `/tutor/conversations` | List student's tutor conversations (pagination) | Student |
| GET | `/tutor/conversations/{id}` | Get conversation with messages | Student |
| POST | `/tutor/completions` | Synchronous tutor response (fallback for non-WS) | Student |
| POST | `/tutor/suggest` | Get AI suggestion based on lesson context (body: lesson_id, topic) | Student |
| POST | `/tutor/explain` | Explain a concept in simpler terms (body: concept, difficulty_level) | Student |

### WebSocket Protocol (`/ws/tutor/{conversation_id}`)

**Client sends:**
```json
{
  "type": "message",
  "content": "What is the time complexity of merge sort?",
  "lesson_id": "uuid"
}
```

**Server streams:**
```json
{
  "type": "token",
  "content": "Merge"
}
{
  "type": "token",
  "content": " sort"
}
...
{
  "type": "complete",
  "message_id": "uuid",
  "citations": [{"chunk_id": "uuid", "source": "Lesson 5: Sorting Algorithms", "snippet": "..."}],
  "confidence": 0.85
}
```

---

## 6. Assessments

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/assessments` | List assessments (filters: course_id, section_id, type; pagination) | Any authenticated |
| GET | `/assessments/{id}` | Get assessment detail (questions if student hasn't submitted, else with answers) | Any authenticated |
| POST | `/assessments` | Create assessment | Instructor, Admin |
| PATCH | `/assessments/{id}` | Update assessment | Instructor (owner), Admin |
| DELETE | `/assessments/{id}` | Delete assessment | Instructor (owner), Admin |
| GET | `/assessments/{id}/questions` | List questions (randomized for students) | Any authenticated |
| POST | `/assessments/{id}/questions` | Add question(s) to assessment | Instructor (owner), Admin |
| PATCH | `/questions/{id}` | Update question | Instructor (owner), Admin |
| DELETE | `/questions/{id}` | Delete question | Instructor (owner), Admin |
| POST | `/assessments/{id}/submit` | Submit assessment answers (idempotency key) | Student |
| GET | `/assessments/{id}/submissions` | List submissions for assessment | Instructor (owner), Admin |
| GET | `/submissions/{id}` | Get submission detail (answers, scores, explanations) | Student (own), Instructor |
| GET | `/assessments/{id}/analytics` | Assessment analytics (avg score, difficulty index, pass rate) | Instructor (owner), Admin |
| POST | `/assessments/pre-assess` | Take pre-assessment for placement (body: course_id or path_id) | Student |

---

## 7. Recommendations

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/recommendations` | Get personalized recommendations for current user | Student |
| GET | `/recommendations/trending` | Get trending courses across org | Any authenticated |
| GET | `/recommendations/similar/{course_id}` | Get courses similar to given course | Any authenticated |
| POST | `/recommendations/feedback` | Submit feedback on a recommendation (thumbs_up/down, reason) | Student |
| GET | `/recommendations/history` | Get recommendation history for current user | Student |
| POST | `/recommendations/onboarding` | Submit onboarding preferences for cold-start | Student |

---

## 8. Progress Tracking

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/progress/courses` | Get progress for all enrolled courses (current user) | Student |
| GET | `/progress/courses/{course_id}` | Get detailed progress for a course (sections, lessons) | Student |
| POST | `/progress/lessons/{lesson_id}` | Update lesson progress (body: status, time_spent, percentage) | Student |
| POST | `/progress/lessons/{lesson_id}/complete` | Mark lesson as completed | Student |
| GET | `/progress/streaks` | Get current streak data (current, longest, history) | Student |
| GET | `/progress/milestones` | Get milestones achieved and upcoming | Student |
| GET | `/progress/time-spent` | Get time-spent analytics (daily, weekly, monthly) | Student |
| GET | `/progress/students/{student_id}` | Get student's progress (instructor view) | Instructor, Admin |
| GET | `/progress/courses/{course_id}/students` | Get all students' progress for a course | Instructor (owner), Admin |

---

## 9. Analytics

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/analytics/dashboard` | Org-wide metrics: active learners, completion rate, engagement | Admin, Instructor |
| GET | `/analytics/courses/{course_id}` | Course-level funnel: enrolled → started → completed | Instructor (owner), Admin |
| GET | `/analytics/students/{student_id}` | Individual student analytics | Instructor, Admin |
| GET | `/analytics/instructors/{instructor_id}` | Instructor performance metrics | Admin |
| GET | `/analytics/organization` | Org-wide aggregates: total enrollments, avg completion, costs | Admin |
| GET | `/analytics/video/{lesson_id}` | Video engagement analytics (heatmap, drop-off, completion) | Instructor (owner), Admin |
| GET | `/analytics/ai-usage` | AI usage: tutor conversations, tokens, cost per learner | Admin |
| GET | `/analytics/at-risk` | At-risk learner list (based on engagement signals) | Instructor, Admin |
| POST | `/analytics/export` | Export report as CSV/PDF (body: type, date_range, filters) | Admin |

---

## 10. Knowledge Graph

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/knowledge-graph/nodes` | List all nodes (concepts/skills) with filters | Any authenticated |
| GET | `/knowledge-graph/nodes/{id}` | Get node detail (connected edges, mapped courses) | Any authenticated |
| POST | `/knowledge-graph/nodes` | Create node | Instructor, Admin |
| PATCH | `/knowledge-graph/nodes/{id}` | Update node | Instructor (owner), Admin |
| DELETE | `/knowledge-graph/nodes/{id}` | Delete node | Instructor (owner), Admin |
| GET | `/knowledge-graph/edges` | List edges (prerequisite relationships) | Any authenticated |
| POST | `/knowledge-graph/edges` | Create edge (source → target prerequisite) | Instructor, Admin |
| DELETE | `/knowledge-graph/edges/{id}` | Delete edge | Instructor (owner), Admin |
| GET | `/knowledge-graph/visualize` | Get full graph data for visualization (nodes + edges) | Any authenticated |
| GET | `/knowledge-graph/gaps/{student_id}` | Detect knowledge gaps for a student | Student (own), Instructor, Admin |
| GET | `/knowledge-graph/prerequisites/{node_id}` | Get prerequisite chain for a node | Any authenticated |

---

## 11. Video

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| POST | `/video/upload` | Initiate video upload (returns presigned S3 URL) | Instructor, Admin |
| POST | `/video/{lesson_id}/confirm` | Confirm upload complete, trigger processing | Instructor, Admin |
| GET | `/video/{lesson_id}/stream` | Get signed CloudFront URL for HLS stream | Student (enrolled), Instructor |
| POST | `/video/{lesson_id}/events` | Submit engagement events (batch: play, pause, seek, segment) | Student |
| GET | `/video/{lesson_id}/transcript` | Get video transcript (auto-generated) | Any authenticated |
| GET | `/video/{lesson_id}/chapters` | Get auto-generated chapters | Any authenticated |
| GET | `/video/{lesson_id}/bookmarks` | Get student's bookmarks for video | Student |
| POST | `/video/{lesson_id}/bookmarks` | Create bookmark at timestamp | Student |
| DELETE | `/video/bookmarks/{id}` | Delete bookmark | Student (own) |

---

## 12. Certificates

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| POST | `/certificates/generate` | Generate certificate (body: course_id or path_id) | System (auto on completion) |
| GET | `/certificates` | List user's certificates | Student |
| GET | `/certificates/{id}` | Get certificate detail | Any authenticated |
| GET | `/certificates/verify/{code}` | Public verification by unique code | Public |
| GET | `/certificates/{id}/download` | Download certificate as PDF | Student (own) |

---

## 13. Notifications

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/notifications` | List notifications for current user (pagination) | Any authenticated |
| GET | `/notifications/unread-count` | Get unread notification count | Any authenticated |
| PATCH | `/notifications/{id}/read` | Mark notification as read | Any authenticated |
| POST | `/notifications/mark-all-read` | Mark all notifications as read | Any authenticated |
| GET | `/notifications/preferences` | Get notification preferences | Any authenticated |
| PATCH | `/notifications/preferences` | Update notification preferences | Any authenticated |
| POST | `/notifications/send` | Send notification to user(s) (body: user_ids, type, content) | Instructor, Admin |

---

## 14. Admin

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/admin/organizations` | List organizations (super-admin) | Admin |
| POST | `/admin/organizations` | Create organization | Admin |
| PATCH | `/admin/organizations/{id}` | Update organization settings | Admin |
| GET | `/admin/users` | List users (filters: role, status; pagination) | Admin |
| POST | `/admin/users/invite` | Invite user(s) by email with role | Admin |
| PATCH | `/admin/users/{id}` | Update user role/status | Admin |
| DELETE | `/admin/users/{id}` | Deactivate user | Admin |
| GET | `/admin/config/ai` | Get AI configuration (models, limits, temperature) | Admin |
| PATCH | `/admin/config/ai` | Update AI configuration | Admin |
| GET | `/admin/api-keys` | List API keys (masked) | Admin |
| POST | `/admin/api-keys` | Create API key (returns raw key once) | Admin |
| DELETE | `/admin/api-keys/{id}` | Revoke API key | Admin |
| GET | `/admin/audit-logs` | List audit logs (filters, pagination) | Admin |
| GET | `/admin/system/health` | System health overview | Admin |
| GET | `/admin/system/usage` | Usage stats: storage, AI tokens, active users | Admin |

---

## 15. WebSocket Events

### AI Tutor (`/ws/tutor/{conversation_id}`)
See Section 5 for protocol details.

### Live Notifications (`/ws/notifications`)

**Server pushes:**
```json
{
  "type": "notification",
  "data": {
    "id": "uuid",
    "type": "achievement",
    "title": "7-Day Streak!",
    "message": "You've studied for 7 days in a row!",
    "created_at": "2026-03-22T10:00:00Z"
  }
}
```

### Progress Updates (`/ws/progress`)

**Server pushes** (for instructor live dashboard):
```json
{
  "type": "student_progress",
  "data": {
    "student_id": "uuid",
    "lesson_id": "uuid",
    "status": "completed",
    "course_progress": 0.65
  }
}
```

---

## 16. Health Check

| Method | Path | Description | Roles |
|--------|------|-------------|-------|
| GET | `/health` | Basic health check (returns 200 if API is running) | Public |
| GET | `/health/detailed` | Detailed health: DB, Redis, S3, OpenAI connectivity | Admin |

**Response (basic):**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-03-22T10:00:00Z"
}
```

**Response (detailed):**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "components": {
    "database": {"status": "healthy", "latency_ms": 5},
    "redis": {"status": "healthy", "latency_ms": 2},
    "s3": {"status": "healthy"},
    "openai": {"status": "healthy", "latency_ms": 150}
  },
  "timestamp": "2026-03-22T10:00:00Z"
}
```

---

## Error Response Format

All errors follow this structure:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request body",
    "details": [
      {"field": "email", "message": "Must be a valid email address"}
    ]
  }
}
```

### Standard Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid request body or parameters |
| `UNAUTHORIZED` | 401 | Missing or invalid authentication |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Duplicate resource (e.g., already enrolled) |
| `RATE_LIMITED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Unexpected server error |
| `AI_ERROR` | 503 | AI service unavailable or failed |
| `INGESTION_FAILED` | 422 | Content ingestion pipeline failed |

---

## References

- **PRD:** docs/PRD.md
- **Architecture:** docs/ARCHITECTURE.md
- **DB schema:** docs/DB_SCHEMA.md
- **Deployment:** docs/DEPLOYMENT.md
