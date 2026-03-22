# CLAUDE.md — LearnOS

> Last updated: 2026-03-22

You are the principal architect and senior software engineer for this repository.

## Project Identity

**Product Name:** LearnOS (Euron Course Project P4)
**GitHub:** `aiagentwithdhruv/learnos`
**Subdomain:** learnos.aiwithdhruv.com
**Type:** AI-powered personalized learning SaaS platform
**MVP Goal:** Ship a functional web-based learning platform with AI tutor (RAG), personalized learning paths, recommendation engine, knowledge graph, assessments, and analytics.
**Full Vision:** 18-module adaptive learning OS (AI tutor, voice tutoring, gamification, certificates, discussion forums, dropout prediction) that 3x completion rates and cuts training costs by 40%. See `docs/PRD.md`.
**Target Customers:** EdTech companies, corporate L&D departments, universities.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14+, TypeScript, Tailwind CSS |
| Backend | Python 3.11+, FastAPI, Pydantic v2 |
| Database | Supabase (PostgreSQL + pgvector) |
| Cache/Queue | Redis |
| AI | OpenAI API (GPT-4o for tutoring/grading, Haiku for classification, text-embedding-3-small) |
| AI Orchestration | LangGraph (multi-agent, typed state, supervisor) — post-MVP |
| Auth | Supabase Auth + JWT, RBAC |
| Storage | AWS S3 (video, PDF, images) |
| CDN | AWS CloudFront (HLS video streaming) |
| Deployment | Docker, AWS (ECS Fargate, ALB, S3, CloudFront) |

**Cost Targets:** AI tutor response < $0.03 | Haiku classification $0.001/request | Recommendation $0.002/request | Embedding $0.0001/chunk

---

## MVP Scope — What to Build NOW

### INCLUDE in MVP (Phase 1)

1. **Auth & RBAC** — Login/signup, role-based access (admin, instructor, student), JWT via Supabase Auth
2. **Course Management** — Course CRUD, sections, lessons, publishing workflow
3. **Content Library** — Video, text, PDF upload and management; S3 + CloudFront delivery
4. **Video Player** — HLS streaming, playback controls, basic engagement events
5. **Learning Paths** — AI-generated paths based on goals/skill assessment; manual creation
6. **AI Tutor (RAG)** — Chat on every lesson page, KB-powered responses, citations, WebSocket streaming
7. **Assessments** — MCQ, short answer; auto-grading; pre-assessment for placement
8. **Knowledge Graph** — Node/edge CRUD; prerequisite mapping; gap detection
9. **Recommendation Engine** — Content-based + collaborative filtering; cold-start handling
10. **Progress Tracking** — Lesson/section/course completion; time tracking; streaks
11. **Student Dashboard** — Progress overview, recommendations, streak, next actions
12. **Instructor Dashboard** — Class overview, student drill-down, content metrics
13. **Basic Analytics** — Enrollment, completion, engagement metrics per org
14. **Notifications** — In-app + email for key events
15. **Admin Panel** — User management, AI config, system health
16. **Content Ingestion** — Async PDF/text processing, chunking, embedding for RAG

### EXCLUDE from MVP (Post-launch — see docs/PRD.md for full 18 modules)

- Voice-based AI tutoring
- Gamification (XP, badges, leaderboards)
- Certificates (auto-generation, verification)
- Discussion forums
- SCORM/xAPI import
- Advanced video analytics (heatmaps, chapter generation)
- Dropout/success prediction ML models
- Mobile native app
- LangGraph multi-agent orchestration
- Multi-language support
- SSO / SAML integration

---

## Key Docs (Read Before Coding)

- `docs/PRD.md` — Product requirements (18 modules), user flows, milestones, pricing
- `docs/ARCHITECTURE.md` — Layers, data flow, AI pipeline, key decisions
- `docs/API_SPEC.md` — 16 API sections, endpoints, schemas, error responses
- `docs/DB_SCHEMA.md` — 34 tables, indexes, RLS policies, enums
- `docs/DEPLOYMENT.md` — Docker, AWS, CI/CD setup

---

## Architecture Overview

```
Clients: Student (web) + Instructor (web) + Admin (web)
              |
         ALB / API Gateway
              |
    +---------+---------+---------+
    |                   |         |
Next.js App        FastAPI     CloudFront CDN
(Student +         Backend     (Video/Content
 Instructor +      (REST +      Streaming)
 Admin)            WebSocket)
    |                   |
    |          Services Layer
    |          (Course, LearningPath,
    |           AITutor, Recommendation,
    |           Assessment, KnowledgeGraph,
    |           Analytics, Video, Ingestion,
    |           Notification, Progress)
    |                   |
    |          Repositories
    |                   |
    +----> Supabase (PostgreSQL + pgvector)
                        |
              Redis (cache, queues, feature store)
                        |
              OpenAI API (completions, embeddings)
                        |
              AWS S3 (video, PDF, content storage)
```

**Three roles, one app:**
- **Student routes** (`/(student)/*`): Course player, learning path, AI tutor, assessments, progress
- **Instructor routes** (`/(instructor)/*`): Course builder, student analytics, assessment management
- **Admin routes** (`/(admin)/*`): User management, AI config, system health, audit logs
- Role-based access via middleware; shared component library

---

## LangGraph Agents (5) — Post-MVP

| Agent | Role | Model | Triggers |
|-------|------|-------|----------|
| Intent Agent | Classify student question intent, topic, complexity | Haiku | Every tutor message |
| Tutor Agent | Generate Socratic response with RAG context and citations | GPT-4o | After intent classification |
| Recommendation Agent | Compute personalized course recommendations | Custom + Haiku | On dashboard load, post-enrollment |
| Assessment Agent | Grade open-ended answers, generate explanations | GPT-4o | On assessment submission |
| Path Generation Agent | Generate/adjust personalized learning paths | GPT-4o | On onboarding, post-assessment |

**State:** `LearnerState(TypedDict)` — user_id, org_id, conversation_id, lesson_id, intent, topic, mastery_levels, knowledge_gaps, recommended_courses, assessment_scores, ai_cost_usd, errors.

**Key Patterns:**
1. **Dual-LLM Cost Optimization** — Haiku for bulk classification, GPT-4o for reasoning
2. **Socratic Method** — AI guides toward answers, doesn't give them directly
3. **Audit Every AI Decision** — Log model, tokens, cost, latency, decision, confidence
4. **RAG with Citations** — Every tutor response grounded in course materials with source attribution

---

## Project Structure

### Backend (`/backend`)

```
backend/
  app/
    main.py                 # FastAPI app entry
    core/
      config.py             # Settings via env vars (pydantic-settings)
      security.py           # Auth, JWT validation, RBAC
      middleware.py          # CORS, logging, tenant context
      exceptions.py         # Centralized error handling
    routes/
      auth.py               # Login, signup, token refresh
      courses.py            # Course CRUD, enrollment
      lessons.py            # Lesson CRUD, content management
      sections.py           # Section CRUD, reordering
      learning_paths.py     # Path CRUD, AI generation
      tutor.py              # WebSocket AI tutor, completions
      assessments.py        # Assessment CRUD, submit, grade
      recommendations.py    # Get recommendations, feedback
      progress.py           # Progress tracking endpoints
      knowledge_graph.py    # Node/edge CRUD, visualization
      video.py              # Upload, stream, engagement events
      analytics.py          # Dashboard metrics, reports
      notifications.py      # CRUD, preferences
      admin.py              # User mgmt, AI config, API keys
      certificates.py       # Generate, verify (post-MVP)
      health.py             # Health check endpoint
    services/
      course_service.py     # Course logic, publishing
      lesson_service.py     # Lesson management
      learning_path_service.py  # Path generation, adaptation
      tutor_service.py      # RAG retrieval + LLM response
      assessment_service.py # Grading, adaptive difficulty
      recommendation_service.py # Hybrid recommendation engine
      progress_service.py   # Progress computation, streaks
      knowledge_graph_service.py # Graph operations, gap detection
      video_service.py      # Video processing, engagement
      analytics_service.py  # Metrics aggregation
      notification_service.py # Notification dispatch
      rag_service.py        # Embedding, retrieval, context assembly
      ingestion_service.py  # Content parsing, chunking, embedding
    repositories/
      user_repo.py
      course_repo.py
      lesson_repo.py
      enrollment_repo.py
      learning_path_repo.py
      assessment_repo.py
      progress_repo.py
      knowledge_graph_repo.py
      recommendation_repo.py
      video_repo.py
      tutor_repo.py
      notification_repo.py
      analytics_repo.py
    models/                 # SQLAlchemy / Supabase models
    schemas/                # Pydantic request/response schemas
    integrations/
      openai_client.py      # OpenAI API wrapper
      supabase_client.py    # Supabase client init
      redis_client.py       # Redis connection
      s3_client.py          # S3 upload, presigned URLs
      cloudfront_client.py  # Signed URL generation
    workers/
      ingestion_worker.py   # Async content processing
      recommendation_worker.py # Batch recommendation compute
      analytics_worker.py   # Video event aggregation
      notification_worker.py # Email dispatch
    tests/
  requirements.txt
  requirements-dev.txt
  Dockerfile
```

### Frontend (`/frontend`)

```
frontend/
  app/
    layout.tsx              # Root layout
    page.tsx                # Landing / redirect
    (auth)/
      login/page.tsx
      signup/page.tsx
      onboarding/page.tsx   # Goals, experience, interests quiz
    (student)/
      dashboard/page.tsx    # Progress, recommendations, streaks
      courses/page.tsx      # Course catalog
      courses/[id]/page.tsx # Course detail
      courses/[id]/learn/page.tsx  # Lesson player + AI tutor
      paths/page.tsx        # My learning paths
      paths/[id]/page.tsx   # Path detail with progress
      assessments/[id]/page.tsx # Take assessment
      progress/page.tsx     # Progress analytics
      certificates/page.tsx # My certificates (post-MVP)
    (instructor)/
      dashboard/page.tsx    # Class overview, metrics
      courses/page.tsx      # My courses
      courses/new/page.tsx  # Course builder
      courses/[id]/edit/page.tsx # Edit course
      courses/[id]/students/page.tsx # Student progress
      assessments/page.tsx  # Assessment management
      analytics/page.tsx    # Content analytics
    (admin)/
      dashboard/page.tsx    # System overview
      users/page.tsx        # User management
      organizations/page.tsx # Org management
      settings/page.tsx     # AI config, system settings
      audit/page.tsx        # Audit logs
  components/
    ui/                     # Design system primitives (Button, Card, Input, etc.)
    layout/                 # Sidebar, Header, Footer, Navigation
    course/                 # CourseCard, CourseGrid, CourseBadge
    player/                 # VideoPlayer, LessonContent, LessonNav
    tutor/                  # TutorChat, MessageBubble, TutorInput
    assessment/             # QuizCard, QuestionRenderer, ResultsView
    progress/               # ProgressBar, StreakCounter, SkillRadar
    knowledge-graph/        # GraphViewer, NodeDetail
    recommendation/         # RecommendationCard, RecommendationList
    dashboard/              # MetricCard, ChartWrapper, ActivityFeed
    admin/                  # UserTable, ConfigPanel, AuditLogViewer
  hooks/
    useWebSocket.ts         # AI tutor WebSocket hook
    useAuth.ts              # Auth state
    useProgress.ts          # Progress data fetching
    useRecommendations.ts   # Recommendation fetching
    useVideoPlayer.ts       # Video player state + engagement events
  lib/
    api.ts                  # API client (fetch wrapper)
    constants.ts
    utils.ts
  services/
    auth.ts
    courses.ts
    lessons.ts
    tutor.ts
    assessments.ts
    progress.ts
    recommendations.ts
    analytics.ts
  types/
    index.ts                # Shared TypeScript types
  public/
  tailwind.config.ts
  next.config.ts
  tsconfig.json
  package.json
  Dockerfile
```

---

## Design System — "Euron" (Strict)

All UI must follow this system. No deviations.

### Color Palette

| Token | Value | Usage |
|-------|-------|-------|
| `primary` | `#0A66C2` | Buttons, links, active states, brand accent |
| `primary-hover` | `#004182` | Hover/active on primary elements |
| `bg` | `#F3F6F8` | Page background |
| `surface` | `#FFFFFF` | Cards, panels, modals |
| `border` | `#E5E7EB` | Card borders, dividers, input borders |
| `text-primary` | `#111827` | Headings, body text |
| `text-muted` | `#6B7280` | Secondary text, captions, placeholders |
| `success` | `#057642` | Success states, completion indicators |
| `warning` | `#B45309` | Warning states, at-risk indicators |
| `error` | `#B91C1C` | Error states, failed assessments |
| `input-border` | `#D1D5DB` | Default input borders |

Blue is the dominant color. All other colors used sparingly and functionally.

### Typography

- **Font:** Inter (import from Google Fonts)
- **Headings:** weight 600-700
- **Body:** weight 400-500

| Element | Size | Weight |
|---------|------|--------|
| Page title | 28-32px | 700 |
| Section header | 20-24px | 600 |
| Card title | 16-18px | 600 |
| Body text | 14-16px | 400 |
| Caption / meta | 12px | 400 |

Line height: 1.4-1.6 for all text.

### Cards

```css
background: #FFFFFF;
border: 1px solid #E5E7EB;
border-radius: 8px;
box-shadow: none; /* flat, stable, professional */
```

### Buttons

**Primary:** `bg: #0A66C2, color: #FFF, border-radius: 999px (pill), font-weight: 600`
**Secondary:** `bg: transparent, border: 1px solid #0A66C2, color: #0A66C2, pill`
**Tertiary:** Text only, muted gray.

### Forms & Inputs

- Height: 40-44px | Border: 1px solid #D1D5DB | Focus: border #0A66C2 + `ring-1 ring-blue-500/20`
- Labels above inputs | Placeholder in muted gray

### Icons & Motion

- Outline/stroke-based only (Lucide React or Heroicons outline)
- Hover transitions: 100-150ms ease | No bounce, no flashy animations

### Tailwind Config

```js
colors: {
  brand: { DEFAULT: '#0A66C2', hover: '#004182' },
  surface: '#FFFFFF',
  bg: '#F3F6F8',
  border: '#E5E7EB',
  'input-border': '#D1D5DB',
  'text-primary': '#111827',
  'text-muted': '#6B7280',
  success: '#057642',
  warning: '#B45309',
  error: '#B91C1C',
}
```

---

## Database Schema (MVP subset)

| Table | Purpose |
|-------|---------|
| `tenants` | Multi-tenant org isolation |
| `users` | Admin, instructor, student identity |
| `user_profiles` | Extended learner profile for personalization |
| `courses` | Course metadata, status, ownership |
| `course_sections` | Ordered sections within courses |
| `lessons` | Individual lessons with content |
| `lesson_content` | Chunked text + pgvector embeddings for RAG |
| `learning_paths` | Personalized or curated paths |
| `learning_path_nodes` | Ordered items in paths |
| `enrollments` | Student-course enrollment |
| `progress_records` | Course-level progress |
| `lesson_progress` | Per-lesson progress |
| `assessments` | Quizzes and exams |
| `assessment_questions` | Questions with types and grading |
| `assessment_submissions` | Student submissions |
| `assessment_answers` | Individual answers |
| `knowledge_graph_nodes` | Concepts/skills |
| `knowledge_graph_edges` | Prerequisite relationships |
| `recommendations` | Pre-computed recommendations |
| `ai_tutor_conversations` | AI chat sessions |
| `ai_tutor_messages` | Individual chat messages |
| `ai_decision_logs` | AI audit trail |
| `audit_logs` | Action trail for FERPA compliance |

Full schema with all 34 tables (including gamification, certificates, discussions, video_events): see `docs/DB_SCHEMA.md`.

**Conventions:** UUID PKs, timestamptz, organization_id + RLS, enums for status/type/difficulty/roles.

---

## API Endpoints (MVP subset)

**Base:** `/api/v1`

| Area | Key Endpoints |
|------|--------------|
| Auth | `POST /auth/login`, `/auth/signup`, `/auth/refresh`, `GET /auth/me` |
| Courses | `GET/POST /courses`, `PATCH /courses/{id}`, `POST /courses/{id}/enroll`, `GET /courses/{id}/curriculum` |
| Lessons | `GET/POST /sections/{id}/lessons`, `GET /lessons/{id}`, `POST /lessons/{id}/content` |
| Learning Paths | `POST /learning-paths/generate`, `GET /learning-paths/my`, `GET /learning-paths/{id}/progress` |
| AI Tutor | `WebSocket /ws/tutor/{conversation_id}`, `POST /tutor/completions` |
| Assessments | `GET/POST /assessments`, `POST /assessments/{id}/submit`, `GET /submissions/{id}` |
| Recommendations | `GET /recommendations`, `POST /recommendations/feedback` |
| Progress | `GET /progress/courses`, `POST /progress/lessons/{id}`, `GET /progress/streaks` |
| Knowledge Graph | `GET/POST /knowledge-graph/nodes`, `GET /knowledge-graph/gaps/{student_id}` |
| Video | `POST /video/upload`, `GET /video/{id}/stream`, `POST /video/{id}/events` |
| Analytics | `GET /analytics/dashboard`, `GET /analytics/courses/{id}`, `GET /analytics/at-risk` |
| Admin | `GET/PATCH /admin/users/{id}`, `GET/PATCH /admin/config/ai` |
| Health | `GET /health`, `GET /health/detailed` |

Full API (16 sections, 100+ endpoints): see `docs/API_SPEC.md`.

---

## Key Flows (MVP)

### 1. Student gets personalized learning path
```
Student signs up → Completes onboarding quiz (goals, experience, role)
→ POST /learning-paths/generate → knowledge_graph queried for prerequisites
→ GPT-4o optimizes course ordering → Path stored → Student starts first lesson
→ After each assessment, path re-evaluates and adapts
```

### 2. Student asks AI tutor
```
Student on lesson page → WebSocket /ws/tutor/{conversation_id}
→ Student sends question → Haiku classifies intent
→ rag_service retrieves lesson chunks → GPT-4o generates Socratic response
→ Streamed via WebSocket with citations → Message stored in DB
```

### 3. Instructor creates course
```
Instructor opens course builder → Creates course → Adds sections → Adds lessons
→ Videos uploaded to S3 → Async: transcribe → chunk → embed for RAG
→ Creates assessments → Maps knowledge graph nodes → Publishes
```

### 4. Assessment with adaptive grading
```
Student finishes section → Assessment unlocked → Pre-assessment offered
→ Student takes quiz → MCQ auto-graded → Short answers graded by GPT-4o
→ Results with explanations → Mastery scores update knowledge graph
→ Learning path adjusts if gaps detected
```

---

## Build Order

### Phase 1 — Foundation
1. Project scaffolding (backend + frontend)
2. Supabase setup + migrations (core tables: tenants, users, courses, sections, lessons)
3. Auth (login/signup/JWT/RBAC)
4. Health check endpoint
5. Basic layout shell (sidebar, header, role-based routing)

### Phase 2 — Content + AI
6. Course CRUD + video upload (S3 presigned URLs)
7. Content ingestion pipeline (parse > chunk > embed > store)
8. RAG retrieval service
9. AI tutor WebSocket + streaming responses
10. Tutor conversation persistence

### Phase 3 — Intelligence
11. Knowledge graph node/edge CRUD + visualization
12. Learning path generation (AI + graph-based)
13. Recommendation engine (hybrid: collaborative + content-based)
14. Assessment CRUD + MCQ auto-grading + AI grading for open-ended
15. Pre-assessment for placement

### Phase 4 — Polish
16. Student dashboard (progress, recommendations, streaks)
17. Instructor dashboard (class overview, content metrics)
18. Basic analytics (enrollment, completion, engagement)
19. Notifications (in-app + email)
20. Admin panel (user management, AI config)
21. Progress tracking + streak logic
22. Error handling, loading states, empty states
23. Basic tests for services and auth
24. Docker setup + deployment config

---

## Coding Conventions

### Backend (Python/FastAPI)
- **Architecture:** Routes > Services > Repositories (clean layered)
- Routes are thin — validation + dependency injection only
- Business logic in services, DB access through repositories
- Pydantic v2 for all request/response schemas
- Async I/O for all external calls (OpenAI, Supabase, Redis, S3)
- Error response: `{"error": {"code": "...", "message": "...", "details": ...}}`
- Structured JSON logging with `request_id`, `user_id`, `organization_id`
- Never hardcode secrets

### Frontend (Next.js/TypeScript)
- App Router (Next.js 14+), TypeScript strict mode
- Small, reusable components; separate presentation from logic
- Handle loading, error, and empty states on every page
- WebSocket for live AI tutor via `useWebSocket` hook
- Role-based routing middleware
- API calls through centralized `lib/api.ts`

### Security
- No secrets in code, Docker layers, or client bundles
- Validate all user input server-side
- RBAC enforced at API layer
- RLS enabled on tenant-scoped tables
- Treat uploads, URLs, prompts as untrusted
- FERPA compliance: audit all student data access
- Prompt injection resistance for AI tutor

### Testing
- Tests for all service methods and auth flows
- Mock external services (OpenAI, Supabase, S3) in tests
- Cover validation, failure, and edge cases
- Integration tests for RAG pipeline and assessment grading

---

## Environment Variables

```env
# Supabase
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
DATABASE_URL=

# OpenAI
OPENAI_API_KEY=

# Redis
REDIS_URL=

# AWS S3
AWS_S3_CONTENT_BUCKET=
AWS_S3_CERTIFICATES_BUCKET=
AWS_S3_UPLOAD_BUCKET=
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=

# CloudFront
CLOUDFRONT_DISTRIBUTION_ID=
CLOUDFRONT_DOMAIN=
CLOUDFRONT_KEY_PAIR_ID=

# App
APP_ENV=development
API_BASE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000
JWT_SECRET=
```

---

## Development Workflow

1. **Start backend:** `cd backend && uvicorn app.main:app --reload --port 8000`
2. **Start frontend:** `cd frontend && npm run dev`
3. **Start Redis:** `docker run -p 6379:6379 redis:alpine`
4. **Run migrations:** `supabase db push`
5. **Run tests:** `cd backend && pytest` / `cd frontend && npm test`
6. **Start worker:** `cd backend && python -m app.workers.main`

---

## Prompt Persistence Rule

Every prompt must be saved to `prompts/prompt-history.md`:
- Format: ISO 8601 timestamp + exact prompt text
- Append only, never delete existing entries
- Never save secrets/tokens

---

## References

- PRD (18 modules): `docs/PRD.md`
- Architecture: `docs/ARCHITECTURE.md`
- API Spec (16 sections): `docs/API_SPEC.md`
- DB Schema (34 tables): `docs/DB_SCHEMA.md`
- Deployment: `docs/DEPLOYMENT.md`
