# LearnOS

**AI-Powered Personalized Learning OS**

LearnOS adapts learning in real time — AI tutors that guide with Socratic method, personalized paths via knowledge graphs, hybrid recommendations, adaptive assessments, and video engagement analytics. Built to 3x completion rates and cut training costs by 40%.

Built for EdTech companies, corporate L&D teams, and universities.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-14+-black?logo=next.js&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6?logo=typescript&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL+pgvector-3FCF8E?logo=supabase&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## The Problem

Corporate training is broken. Companies spend **$1,200-$1,800 per employee per year** on training with **less than 30% completion rates**.

- **85-95% dropout** on self-paced courses — learners disengage silently
- **One-size-fits-all** content fails beginners and bores experts
- Instructors managing 100-500+ learners **can't personalize** at scale
- Existing LMS platforms serve **static catalogs** with no intelligent recommendations
- Video engagement is a **black box** — instructors have zero insight into what works
- **Knowledge gaps compound** — missing prerequisites in Module 2 become failures in Module 8

## How LearnOS Solves It

```
New learner signs up
    -> Onboarding quiz assesses goals, experience, interests
    -> AI generates personalized learning path (knowledge graph + gap analysis)
    -> Student starts first lesson (video + content + AI tutor sidebar)
    -> AI tutor answers questions using Socratic method (RAG on course materials)
    -> Assessments adapt difficulty based on mastery level
    -> Recommendations surface next best content (collaborative + content-based filtering)
    -> At-risk detection alerts instructors when engagement drops
    -> Completion rate: 3x industry average
```

---

## Features

### AI Tutor (RAG-Powered)
- Chat-based AI tutor on every lesson page, grounded in course materials
- Socratic method — guides toward answers, doesn't give them directly
- Source citations from course content with page/section references
- Multi-turn conversation with context retention
- WebSocket streaming for real-time responses
- Escalation to human instructor when confidence is low

### Personalized Learning Paths
- AI-generated paths based on goals, skill level, and knowledge gaps
- Knowledge graph-driven prerequisite mapping
- Adaptive path adjustment after assessment performance
- Milestone-based progression with estimated completion time
- Multiple tracks per goal (beginner, intermediate, advanced)

### Recommendation Engine
- Hybrid collaborative + content-based filtering
- Cold-start handling for new learners (content-based only until interaction data builds)
- Personalized "Next Up" suggestions on dashboard
- Feedback loop for improving recommendations
- Batch computation with Redis caching

### Knowledge Graph
- Visual concept map with prerequisite edges
- Gap analysis — detect missing prerequisites before starting a course
- Cycle detection and validation
- Node/edge CRUD for instructors
- Powers learning path generation

### Assessment System
- MCQ with auto-grading and immediate feedback
- Open-ended questions with AI-powered grading (GPT-4o)
- Pre-assessment for skill placement
- Post-assessment for mastery verification
- Score analytics per concept/topic

### Video Player & Analytics
- HLS adaptive streaming via AWS CloudFront
- Playback speed control (0.5x - 2x)
- Engagement event tracking (play, pause, seek, complete)
- Drop-off detection per video segment
- Completion percentage per lesson

### Progress Tracking
- Per-lesson, per-section, per-course completion tracking
- Time-on-task measurement
- Streak system (consecutive learning days)
- Milestone achievements
- Student dashboard with visual progress

### Additional Features
- **Multi-Tenant** — Organization-scoped data isolation with PostgreSQL RLS
- **RBAC** — Admin, instructor, student roles with fine-grained permissions
- **Course Builder** — Sections, lessons, drag-and-drop ordering, publishing workflow
- **Content Library** — Video, text, PDF upload to S3 with CloudFront delivery
- **Analytics** — Org-wide metrics, at-risk learner detection, AI usage tracking
- **Notifications** — In-app + email for key events (enrollment, completion, alerts)
- **Certificates** — Auto-generation on course/path completion (post-MVP)

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Next.js 14+, TypeScript, Tailwind CSS | Dashboard UI (25+ pages, 30+ components) |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2 | REST API + WebSocket (100+ endpoints) |
| **Database** | Supabase (PostgreSQL + pgvector) | 34 tables with RLS, vector similarity search |
| **Cache** | Redis | Recommendations cache, feature store, rate limiting |
| **AI (LLM)** | OpenAI GPT-4o + GPT-4o-mini | Tutoring, grading, path generation, classification |
| **AI (Embeddings)** | text-embedding-3-small | RAG for AI tutor knowledge base |
| **Storage** | AWS S3 | Video, PDF, content storage |
| **CDN** | AWS CloudFront | HLS video streaming |
| **Graph** | NetworkX (Python) | Knowledge graph operations |
| **Deployment** | Docker, AWS ECS Fargate | Container orchestration |

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose
- [Supabase](https://supabase.com) project (free tier works)
- [OpenAI](https://platform.openai.com) API key
- AWS account (for S3 + CloudFront) — optional for local dev

### 1. Clone and configure

```bash
git clone https://github.com/aiagentwithdhruv/learnos.git
cd learnos

# Backend config
cp .env.example backend/.env
# Edit backend/.env with your API keys

# Frontend config
cp .env.example frontend/.env.local
# Edit frontend/.env.local with your Supabase keys
```

### 2. Run with Docker (recommended)

```bash
docker compose up
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Redis | localhost:6379 |

### 3. Database setup

```bash
# Option A: Supabase CLI
supabase db push

# Option B: Run SQL directly in Supabase Dashboard
# Execute migration files in supabase/migrations/ in order (001-013)
```

### 4. Run without Docker (development)

```bash
# Terminal 1: Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm install
npm run dev

# Terminal 3: Redis
docker run -p 6379:6379 redis:7-alpine
```

---

## Architecture

```
          Student / Instructor / Admin
                      |
                 AWS ALB
            (TLS + WebSocket)
                      |
        +-------------+-------------+
        |                           |
  Next.js 14                  FastAPI Backend
(Role-gated UI)            (REST + WebSocket API)
        |                           |
        |              +------------+------------+
        |              |                         |
        |        Services Layer              Workers
        |     (Course, LearningPath,      (Ingestion,
        |      AITutor, Recommendation,    Analytics,
        |      Assessment, KnowledgeGraph, Recommendation
        |      Progress, Analytics,        batch)
        |      Video, Notification)              |
        |              |                         |
        |        Repositories                    |
        |              |                         |
        +----> Supabase (PostgreSQL + pgvector) <+
                        |
              +---------+---------+
              |         |         |
           Redis     OpenAI    AWS S3
         (cache,    (LLM +    (content)
          features)  embed)       |
                              CloudFront
                              (HLS CDN)
```

### AI Tutor Flow

```
Student asks question on lesson page
    -> WebSocket to backend
    -> Classify intent (GPT-4o-mini, $0.001)
    -> Retrieve relevant chunks from pgvector (top 5, cosine similarity)
    -> Generate Socratic response with citations (GPT-4o, $0.02-0.03)
    -> Stream response via WebSocket
    -> Log AI decision (model, tokens, cost, latency)
    -> Store conversation for context continuity
```

### Recommendation Pipeline

```
Student completes lesson / enrolls in course / rates content
    -> Event stored in progress_records / recommendation_feedback
    -> Batch job computes recommendations (every 6h or on-demand):
        1. Content-based: course embeddings + student skill profile
        2. Collaborative: similar learners' enrollment patterns
        3. Knowledge graph: prerequisite satisfaction check
        4. Blend: 0.4 content + 0.4 collaborative + 0.2 graph
    -> Top 10 cached in Redis (TTL: 6h)
    -> Served on student dashboard
```

---

## API Overview

| Section | Endpoints | Description |
|---------|-----------|-------------|
| **Auth** | 6 | Login, signup, refresh, logout, profile, onboarding |
| **Courses** | 12 | CRUD, publish, enroll, curriculum, search, catalog |
| **Lessons** | 10 | CRUD, content, ordering, video upload |
| **Learning Paths** | 8 | Generate, CRUD, progress, adjust |
| **AI Tutor** | 6 | Chat (WebSocket), completions, conversations, history |
| **Assessments** | 10 | CRUD, submit, grade, analytics, questions |
| **Recommendations** | 5 | Get, feedback, refresh, similar courses |
| **Progress** | 8 | Track, milestones, streaks, time-on-task |
| **Knowledge Graph** | 8 | Nodes, edges, visualize, gap analysis |
| **Video** | 6 | Upload, stream URL, engagement events |
| **Analytics** | 8 | Student, course, instructor, org-wide, at-risk |
| **Certificates** | 4 | Generate, verify, list |
| **Notifications** | 5 | CRUD, preferences, mark read |
| **Admin** | 10 | Users, orgs, AI config, audit, usage |
| **WebSocket** | 2 | AI tutor stream, dashboard updates |
| **Health** | 2 | Basic + detailed health check |

**Base URL:** `/api/v1`

Interactive docs at `/docs` (Swagger) and `/redoc` (ReDoc) when running locally.

---

## Database Schema

34 tables with multi-tenant isolation (RLS), 16 PostgreSQL enums, pgvector for RAG:

| Category | Tables |
|----------|--------|
| **Core** | tenants, users, user_profiles |
| **Courses** | courses, course_sections, lessons, lesson_content (pgvector) |
| **Learning** | learning_paths, learning_path_nodes, enrollments |
| **Progress** | progress_records, lesson_progress, streaks |
| **Assessment** | assessments, assessment_questions, assessment_submissions, assessment_answers |
| **Knowledge** | knowledge_graph_nodes, knowledge_graph_edges |
| **Recommendations** | recommendations, recommendation_feedback |
| **Engagement** | video_events, discussions, discussion_replies |
| **Gamification** | gamification_points, badges, user_badges |
| **AI** | ai_tutor_conversations, ai_tutor_messages, ai_decision_logs |
| **System** | certificates, notifications, audit_logs, api_keys |

**Vector Search:** `lesson_content` table has pgvector embeddings with IVFFlat index + `match_lesson_content` PostgreSQL function for RAG similarity search.

---

## AI Cost Model

| Component | Model | Cost per Request |
|-----------|-------|-----------------|
| Intent Classification | GPT-4o-mini | ~$0.001 |
| AI Tutor Response | GPT-4o (with RAG) | ~$0.02-0.03 |
| Assessment Grading | GPT-4o | ~$0.02-0.05 |
| Path Generation | GPT-4o | ~$0.03-0.05 |
| Content Embedding | text-embedding-3-small | ~$0.0001/chunk |
| Recommendations | Heuristic + Redis | $0.00 |
| **Avg per student/day** | | **~$0.10-0.20** |

---

## Project Structure

```
learnos/
├── backend/                    # Python FastAPI
│   ├── app/
│   │   ├── main.py             # App entry + lifespan
│   │   ├── core/               # Config, security, middleware, exceptions
│   │   ├── routes/             # 16 API routers
│   │   ├── services/           # 14 business logic services
│   │   ├── repositories/       # 13 data access repos
│   │   ├── schemas/            # 14 Pydantic model files
│   │   ├── integrations/       # OpenAI, Supabase, Redis, S3 clients
│   │   └── workers/            # Async job processors
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Next.js 14 TypeScript
│   ├── app/                    # 25+ pages (auth, student, instructor, admin)
│   ├── components/             # 30+ components (UI + domain)
│   ├── hooks/                  # useAuth, useWebSocket, useCourses, useProgress
│   ├── lib/                    # API client, WebSocket, utils
│   ├── services/               # Typed API service modules
│   ├── types/                  # Full TypeScript type definitions
│   └── Dockerfile
├── supabase/
│   └── migrations/             # 13 SQL files (34 tables, RLS, indexes, pgvector)
├── docs/
│   ├── PRD.md                  # Product requirements (18 modules)
│   ├── ARCHITECTURE.md         # System architecture + data flows
│   ├── API_SPEC.md             # Full API specification (16 sections)
│   ├── DB_SCHEMA.md            # Database schema documentation
│   ├── DEPLOYMENT.md           # AWS ECS deployment guide
│   └── PROMPT.md               # Generation prompt
├── docker-compose.yml
├── CLAUDE.md                   # AI coding instructions
└── README.md
```

---

## Environment Variables

### Backend (`backend/.env`)

```env
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_ROLE_KEY=eyJ...
DATABASE_URL=postgresql://...

OPENAI_API_KEY=sk-xxx

REDIS_URL=redis://localhost:6379

AWS_S3_BUCKET=learnos-content
AWS_S3_CONTENT_BUCKET=learnos-videos
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=xxx
AWS_REGION=ap-south-1
AWS_CLOUDFRONT_DOMAIN=dxxxxxxx.cloudfront.net

APP_ENV=development
FRONTEND_URL=http://localhost:3000
JWT_SECRET=change-me
RESEND_API_KEY=re_xxx
```

### Frontend (`frontend/.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJ...
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [Product Requirements](docs/PRD.md) | 18 feature modules, user flows, milestones, pricing |
| [Architecture](docs/ARCHITECTURE.md) | System design, data flows, AI pipeline, key decisions |
| [API Specification](docs/API_SPEC.md) | 100+ endpoints, WebSocket events, request/response schemas |
| [Database Schema](docs/DB_SCHEMA.md) | 34 tables, indexes, RLS policies, pgvector, relationship diagram |
| [Deployment Guide](docs/DEPLOYMENT.md) | Docker, AWS ECS Fargate, S3, CloudFront, CI/CD |

---

## Roadmap

- [x] AI tutor with RAG (Socratic method, citations)
- [x] Personalized learning paths (AI-generated)
- [x] Knowledge graph (prerequisites, gap analysis)
- [x] Hybrid recommendation engine (collaborative + content-based)
- [x] Assessment system (MCQ + AI grading)
- [x] Video player with HLS streaming (CloudFront)
- [x] Progress tracking with streaks
- [x] Multi-tenant RBAC (admin, instructor, student)
- [x] Course builder with sections and lessons
- [x] Analytics dashboard (student, instructor, org)
- [ ] Voice-based AI tutoring
- [ ] Gamification (XP, badges, leaderboards)
- [ ] Certificate auto-generation
- [ ] Discussion forums
- [ ] Dropout prediction ML model
- [ ] SCORM/xAPI import
- [ ] Advanced video analytics (heatmaps, chapter generation)
- [ ] Mobile native app

---

## Key Learnings

> Architecture decisions and production insights from building this system.

1. **Socratic method in AI tutoring is hard to enforce.** GPT-4o defaults to giving direct answers. System prompts need explicit "ask a guiding question instead of answering" + few-shot examples. Temperature 0.7 helps creativity while staying grounded.
2. **Hybrid recommendations need cold-start fallback.** New learners have zero interaction data, so collaborative filtering returns nothing. Content-based filtering on skill profiles + course embeddings fills the gap until enough data accumulates.
3. **Knowledge graphs prevent the "Swiss cheese" problem.** Without prerequisite checking, learners build on shaky foundations. Gap analysis before enrollment catches this early.
4. **pgvector IVFFlat index needs 10K+ rows** to be effective. For smaller datasets, use exact search (no index). The `match_lesson_content` PostgreSQL function handles both cases.
5. **S3 + CloudFront signed URLs** for video streaming keep content secure while leveraging CDN caching. Generate short-lived URLs (1h) per session.

---

## Screenshots

<!-- PRODUCT SCREENSHOTS — Replace with actual screenshots after first deploy -->
<!-- ![Student Dashboard](docs/screenshots/student-dashboard.png) -->
<!-- ![AI Tutor](docs/screenshots/ai-tutor.png) -->
<!-- ![Course Builder](docs/screenshots/course-builder.png) -->
<!-- ![Learning Path](docs/screenshots/learning-path.png) -->
<!-- ![Analytics](docs/screenshots/analytics.png) -->

---

## Social Snippets

### LinkedIn Post
```
Just shipped LearnOS — a production-grade AI learning platform.

It adapts to each learner in real time:
- AI tutor (Socratic method + RAG) on every lesson page
- Knowledge graph-driven personalized learning paths
- Hybrid recommendations (collaborative + content-based)
- Adaptive assessments with AI grading
- Video engagement analytics

34 database tables. 100+ API endpoints. pgvector for RAG.
Built with FastAPI + Next.js 14 + Supabase + OpenAI.

Corporate L&D spends $1,200-$1,800/employee/year with <30% completion.
LearnOS targets 3x completion at lower cost.

Full code: github.com/aiagentwithdhruv/learnos

#AI #EdTech #ProductEngineering #AiwithDhruv
```

### Twitter/X Thread
```
1/ Just built a production AI learning platform from scratch.

Not a Udemy clone. An adaptive system that personalizes everything.

Here's the architecture:

2/ Student asks AI tutor a question →
GPT-4o-mini classifies intent ($0.001) →
pgvector retrieves relevant course content (top 5 chunks) →
GPT-4o generates Socratic response with citations ($0.03)

Cost per student per day: ~$0.10-0.20.

3/ The knowledge graph is the secret weapon.

Prerequisite edges between concepts → gap analysis before enrollment →
no more "Swiss cheese" learning where Module 8 fails because Module 2 was skipped.

4/ Code: github.com/aiagentwithdhruv/learnos
```

---

## Contributing

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## Credits

Built during [Euron's Zero-to-Production: AI Product Engineering](https://euron.one/course/zero-to-production-ai-product-engineering) course.

Production-grade implementation by [@AiwithDhruv](https://github.com/aiagentwithdhruv).

---

## License

MIT License. See [LICENSE](LICENSE) for details.

---

**Built by [Dhruv](https://aiwithdhruv.com)** | [LinkedIn](https://linkedin.com/in/aiagentwithdhruv) | [YouTube](https://youtube.com/@aiwithdhruv)
