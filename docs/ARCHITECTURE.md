# Architecture: LearnOS — AI-Powered Personalized Learning OS

## Purpose

This document describes the high-level architecture for LearnOS. It aligns with the tech stack (Next.js, FastAPI, Supabase, Redis, OpenAI, AWS S3/CloudFront) and the feature set in docs/PRD.md. Implementation must place components in the correct layers described here.

---

## High-Level View

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  Clients: Student UI (web), Instructor UI (web), Admin UI (web)            │
│           Mobile (post-MVP)                                                 │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  AWS ALB / API Gateway (TLS termination, routing)                          │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
         ┌────────────────────────────┼────────────────────────────┐
         ▼                            ▼                            ▼
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│  Next.js App    │         │  FastAPI Backend │         │  CloudFront CDN │
│  (SSR + Static) │         │  (REST + WS)    │         │  (Video/Content │
│  Student +      │         │                 │         │   Delivery)     │
│  Instructor +   │         │                 │         │                 │
│  Admin UI       │         │                 │         │                 │
└────────┬────────┘         └────────┬────────┘         └────────┬────────┘
         │                            │                            │
         │                   ┌────────┴────────┐                   │
         │                   │  Services Layer  │                   │
         │                   │                  │                   │
         │                   │  ┌────────────┐  │                   │
         │                   │  │ Course      │  │                   │
         │                   │  │ Learning    │  │                   │
         │                   │  │ Path        │  │                   │
         │                   │  │ AI Tutor    │  │                   │
         │                   │  │ Recommend   │  │                   │
         │                   │  │ Assessment  │  │                   │
         │                   │  │ Analytics   │  │                   │
         │                   │  │ Video       │  │                   │
         │                   │  │ Knowledge   │  │                   │
         │                   │  │   Graph     │  │                   │
         │                   │  │ Ingestion   │  │                   │
         │                   │  │ Notification│  │                   │
         │                   │  └────────────┘  │                   │
         │                   └────────┬────────┘                   │
         │                            │                            │
         │                   ┌────────┴────────┐                   │
         │                   │  Repositories   │                   │
         │                   └────────┬────────┘                   │
         │                            │                            │
         ▼                            ▼                            ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ┌──────────┐
│  Supabase       │  │  Redis          │  │  AWS S3         │  │  OpenAI  │
│  (PostgreSQL +  │  │  (Cache, Queue, │  │  (Video, PDF,   │  │  API     │
│   pgvector +    │  │   Feature Store,│  │   Content       │  │          │
│   Auth + RLS)   │  │   Rate Limit)   │  │   Storage)      │  │          │
└─────────────────┘  └─────────────────┘  └─────────────────┘  └──────────┘
```

---

## Component Roles

### Interfaces

- **Student UI (web):** Served by Next.js. Course player, learning path, AI tutor chat, assessments, progress dashboard, recommendations. Routes under `/(student)/*`.
- **Instructor UI (web):** Served by Next.js. Course builder, content management, student analytics, assessment management, discussion moderation. Routes under `/(instructor)/*`.
- **Admin UI (web):** Served by Next.js. Org management, user management, AI config, system health, API keys, audit logs. Routes under `/(admin)/*`.
- **All share** one Next.js app with role-based routing via middleware.

### Frontend — Web (Next.js + TypeScript)

- **Responsibilities:** SSR/static pages for all three interfaces; real-time AI tutor via WebSocket; video player with engagement events; interactive knowledge graph visualization; course builder with drag-and-drop.
- **Communication:** REST to FastAPI for CRUD; WebSocket for AI tutor streaming and live notifications.
- **Layers:** `app/`, `components/`, `hooks/`, `lib/`, `services/`, `types/`.

### Backend (Python + FastAPI)

- **Responsibilities:** REST and WebSocket APIs; business logic in services; persistence via repositories; content ingestion pipeline; RAG retrieval; recommendation computation; assessment grading; analytics aggregation; video event processing.
- **Layers:**
  - **Routes:** HTTP and WebSocket entrypoints; thin, validation and dependency injection only.
  - **Services:** Course, LearningPath, AITutor, Recommendation, Assessment, KnowledgeGraph, Analytics, Video, Ingestion, Notification, Progress.
  - **Repositories:** Supabase (PostgreSQL) access; all DB access through this layer.
  - **Integrations:** OpenAI (completions, embeddings), S3 (upload, signed URLs), Redis (cache, queues), CloudFront (CDN URLs).
  - **Workers:** Async tasks for ingestion, embedding generation, recommendation batch computation, video transcription, analytics aggregation.
  - **Core:** Config, security, logging, middleware.

### Data Stores

- **Supabase (PostgreSQL + pgvector):** Source of truth for courses, lessons, users, enrollments, progress, assessments, knowledge graph, conversations, recommendations, audit logs. pgvector for content embeddings (RAG).
- **Redis:** Cache (recommendations, user sessions, course metadata), rate limiting, feature store (online ML features for recommendations), async job queues.
- **AWS S3:** Video files, PDF uploads, images, generated certificates. Lifecycle policies for cost management.
- **CloudFront CDN:** Video streaming delivery (HLS), static content, global low-latency access.

### External Services

- **OpenAI:** GPT-4o for AI tutoring and essay grading, text-embedding-3-small for content embeddings, Haiku (Claude) for classification and intent detection.
- **AWS:** S3 (storage), CloudFront (CDN), ECS Fargate (compute), ALB (load balancing), SQS (async jobs).

---

## Cross-Cutting Concerns

- **AuthN/AuthZ:** Supabase Auth + JWT; RBAC (admin, instructor, student); organization-scoped access.
- **Multi-tenancy:** `organization_id` on all business tables; RLS policies; tenant-scoped API responses and caches.
- **Observability:** Structured JSON logging (request_id, user_id, org_id); CloudWatch metrics; AI-specific tracking (tokens, cost, latency, accuracy).
- **Security:** No secrets in code; FERPA compliance for student data; PII detection; audit logs for all data access; prompt injection resistance for AI tutor.
- **Cost Control:** Dual-LLM strategy; embedding cache to avoid recomputation; CDN for static/video delivery; Redis caching for hot data.

---

## Data Flow: Personalized Learning Path Generation

```
1. Student completes onboarding quiz
   → POST /api/v1/learning-paths/generate
   → learning_path_service receives goals, experience, role

2. Service queries knowledge graph
   → knowledge_graph_repo fetches all nodes and edges for target skills
   → Identifies required prerequisites and current mastery levels

3. Service builds candidate path
   → Topological sort of knowledge graph nodes
   → Filters nodes where mastery > threshold (skip known content)
   → Maps nodes to courses and lessons

4. AI enrichment (GPT-4o)
   → Prompt: "Given this learner profile and these courses, optimize the
     learning path for fastest mastery. Consider difficulty progression."
   → Returns ordered path with estimated durations

5. Path stored and served
   → learning_path_repo saves path nodes with ordering
   → Response: ordered list of courses/lessons with milestones
   → Path recalculated after each assessment (adaptive)
```

## Data Flow: AI Tutor Conversation

```
1. Student opens AI tutor on lesson page
   → WebSocket /ws/tutor/{conversation_id}

2. Student sends question
   → Message stored: ai_tutor_messages table

3. Context assembly
   → rag_service retrieves relevant chunks from current lesson + course
   → Includes: lesson content, nearby chunks, previous Q&A in conversation
   → Intent classification (Haiku): is this a factual Q, concept explanation,
     code help, or off-topic?

4. Response generation (GPT-4o)
   → System prompt: Socratic tutor, cite sources, don't give direct answers
   → Context: retrieved chunks + conversation history + learner profile
   → Streamed response via WebSocket

5. Post-response
   → Message + citations stored in DB
   → ai_decision_log entry: model, tokens, cost, latency, confidence
   → If confidence < 0.6: suggest "Ask your instructor" with flag
```

## Data Flow: Video Engagement Tracking

```
1. Student watches video in player
   → Frontend sends events every 10 seconds via REST (batched)
   → Events: play, pause, seek, speed_change, segment_watched, buffer

2. Video service processes events
   → POST /api/v1/video/{lesson_id}/events (batch)
   → video_service validates and stores in video_events table
   → Updates lesson_progress (percentage watched, total time)

3. Aggregation (async worker)
   → Periodic job aggregates events per video
   → Computes: engagement heatmap, average watch %, drop-off points,
     rewatch segments, completion rate
   → Stores aggregates in Redis (hot) + analytics tables (cold)

4. Instructor views analytics
   → GET /api/v1/analytics/video/{lesson_id}
   → Returns heatmap data, drop-off chart, engagement metrics
   → Highlights: "40% of learners skip segment 3:20-5:10"
```

---

## AI/ML Pipeline

### Model Assignment (Dual-LLM Cost Optimization)

| Task | Model | Cost/Call | Rationale |
|------|-------|-----------|-----------|
| Intent classification | Haiku | ~$0.001 | Fast, cheap, high-volume |
| Topic tagging | Haiku | ~$0.001 | Bulk classification |
| AI tutor response | GPT-4o | ~$0.02-0.03 | Requires reasoning + citations |
| Essay/short-answer grading | GPT-4o | ~$0.02 | Needs rubric understanding |
| Content embedding | text-embedding-3-small | ~$0.0001/chunk | One-time per chunk |
| Recommendation scoring | Custom (Python) | ~$0.002 | Collaborative + content-based filtering |
| Learning path generation | GPT-4o | ~$0.03 | Complex reasoning + personalization |
| Dropout prediction | Custom (scikit-learn) | ~$0 | Local model, batch inference |

### Recommendation Pipeline

```
Offline (batch, every 6 hours):
  1. Compute user-item interaction matrix (enrollments, progress, ratings)
  2. Run collaborative filtering (ALS or neural CF)
  3. Run content-based scoring (TF-IDF or embedding similarity)
  4. Blend scores (weighted hybrid)
  5. Store top-N recommendations per user in Redis

Online (per request):
  1. Fetch pre-computed recommendations from Redis
  2. Apply real-time filters (already enrolled, prerequisites not met)
  3. Re-rank based on current context (time of day, device, recent activity)
  4. Return top-K with explanation ("Because you liked...")
```

### Knowledge Graph Intelligence

```
Nodes: Concepts/Skills (e.g., "Python Basics", "Recursion", "Dynamic Programming")
Edges: Prerequisites (directed), Related-To (undirected)

Gap Detection:
  1. Identify target node (goal concept)
  2. Traverse prerequisites (BFS/DFS backward)
  3. Check learner mastery per node (from assessments)
  4. Return list of unmastered prerequisite nodes = gaps

Path Generation:
  1. Topological sort from gaps to target
  2. Map nodes to courses/lessons
  3. Optimize ordering (easier first, related concepts together)
```

---

## Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Monolith vs. microservices | Modular monolith (backend) | Faster to ship MVP; split later if needed |
| Video storage | S3 + CloudFront HLS | Cost-effective, global CDN, adaptive streaming |
| Vector store | pgvector (Supabase) | No additional service; good enough for MVP scale |
| Recommendation approach | Hybrid (collab + content-based) | Best accuracy; collab alone fails with cold-start |
| Knowledge graph storage | PostgreSQL (nodes + edges tables) | Simpler than Neo4j; sufficient for MVP; can migrate later |
| AI tutor delivery | WebSocket streaming | Real-time feel; matches chat UX expectations |
| Assessment grading | LLM (GPT-4o) for open-ended, deterministic for MCQ | Cost-effective; only use expensive model where needed |
| Feature store | Redis | Fast online serving; avoid separate ML infrastructure |
| Content ingestion | Async workers (Redis queue) | Non-blocking; retry-safe; scales independently |
| Multi-tenancy | Shared DB with RLS | Cost-effective; Supabase-native; simpler ops |

---

## Infrastructure Details

### Content Delivery (S3 + CloudFront)

```
Upload Flow:
  Instructor uploads video → Backend generates presigned S3 URL
  → Frontend uploads directly to S3 (multipart for large files)
  → S3 event triggers transcoding pipeline (post-MVP)
  → CloudFront distribution serves HLS stream

Access Control:
  → Signed CloudFront URLs (time-limited) for enrolled students only
  → Backend validates enrollment before issuing signed URL
```

### Redis Usage Map

| Purpose | Key Pattern | TTL | Notes |
|---------|------------|-----|-------|
| Recommendations | `rec:{user_id}` | 6h | Pre-computed top-N |
| User session | `session:{session_id}` | 24h | Auth state, preferences |
| Course metadata | `course:{course_id}` | 1h | Cached for read-heavy pages |
| Rate limiting | `rate:{user_id}:{endpoint}` | 60s | Prevent abuse |
| Feature store | `feat:{user_id}` | 1h | ML features for real-time scoring |
| Ingestion queue | `queue:ingestion` | — | Async job queue |
| AI tutor rate | `tutor_rate:{user_id}` | 60s | Limit tutor requests |

### Async Workers

| Worker | Queue | Purpose | Frequency |
|--------|-------|---------|-----------|
| Ingestion | `queue:ingestion` | Parse, chunk, embed documents | On upload |
| Recommendation | `queue:recommendations` | Batch recompute all user recs | Every 6h |
| Analytics | `queue:analytics` | Aggregate video events, progress | Every 1h |
| Notification | `queue:notifications` | Send email/in-app notifications | On event |
| Cleanup | `queue:cleanup` | Archive old logs, expired sessions | Daily |

---

## References

- **PRD:** docs/PRD.md
- **API:** docs/API_SPEC.md
- **Data model:** docs/DB_SCHEMA.md
- **Deployment:** docs/DEPLOYMENT.md
