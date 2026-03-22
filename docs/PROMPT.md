# Generation Prompt — LearnOS (P4)

> Timestamp: 2026-03-22
> Source: COMMON-PROMPT.md with PROJECT TAG: P4

---

You are the principal architect generating Phase 1 documentation for **P4: LearnOS** — an AI-Powered Personalized Learning OS.

## Project Identity
- **Product Name:** LearnOS (Euron Course Project P4)
- **GitHub:** `aiagentwithdhruv/learnos`
- **Subdomain:** learnos.aiwithdhruv.com
- **Local Path:** `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/`
- **Type:** AI-powered adaptive learning platform SaaS
- **What it is:** A Netflix-like AI education platform that adapts content in real time — personalized learning paths, AI tutors (chat + voice), recommendation systems, and engagement analytics.
- **Real-World Use:** EdTech companies, corporate L&D, universities.

## Full ML Suite (from PROJECTS.md)
- Student behavior tracking
- Recommendation system (collaborative + content-based filtering)
- Knowledge graph-based learning paths
- AI tutor chatbot (RAG-powered)
- Video engagement analytics
- Dropout & success prediction

## Tech Stack (Common for all projects)
| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14+, TypeScript, Tailwind CSS |
| Backend | Python 3.11+, FastAPI, Pydantic v2 |
| Database | Supabase (PostgreSQL + pgvector) |
| Cache/Queue | Redis |
| AI | OpenAI API (GPT-4o for reasoning, Haiku for classification) |
| AI Orchestration | LangGraph (post-MVP) |
| Auth | Supabase Auth + JWT, RBAC |
| Deployment | Docker, AWS (ECS Fargate, ALB, S3, CloudFront) |
| Email | Resend / AWS SES |

## Additional Tech (Domain-specific)
- Content Storage: AWS S3 + CloudFront CDN
- Video: HLS streaming, video analytics
- ML: Recommendation models, knowledge graphs, prediction models
- Feature Store: Redis for online features

## Maps To (Dhruv's Work)
- Euron platform improvements
- Future-Proof Bootcamp delivery
- Mala's course — could be the platform
- euron-qa skill for student support

## Revenue Mapping
- Sellable as: EdTech platform / Corporate L&D
- Price Range: $5-15K custom

## RULES
- DO NOT start coding. Only generate documentation files.
- Match the quality and depth of P1 (SupportIQ) reference docs.
- Each project is a sellable SaaS product.
- All database schemas must be multi-tenant (organization_id scoping + RLS).
- All APIs must be versioned (/api/v1/).
- Separate probabilistic AI (LLM decisions) from deterministic code (execution).
- Cost-optimize AI: use Haiku/cheap models for classification, GPT-4o only for reasoning.
- Design system colors same as P1: brand blue #0A66C2, bg #F3F6F8, surface #FFFFFF, etc.
- Consider FERPA compliance for student data.

## YOUR TASK: Generate ALL 7 files

### File 1: `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/docs/PRD.md`

Full product requirements document with:
- Problem statement (real $ pain points — companies spend $1,200-$1,800/employee/year on training with <30% completion, students drop out without personalization, instructors can't track 100s of learners)
- Core users table (Student/Learner, Instructor, Course Creator, Admin, Organization Manager)
- Core modules (15-18 feature areas with bullet points): Course Management, Learning Paths, AI Tutor, Content Library, Video Player & Analytics, Assessments & Quizzes, Knowledge Graph, Recommendation Engine, Student Dashboard, Instructor Dashboard, Progress Tracking, Gamification, Certificates, Analytics & Reporting, Notification System, Admin Panel, Content Ingestion, Discussion Forums
- MVP scope (what to build NOW vs post-MVP)
- User flows (4-5 critical journeys: student enrolls and gets personalized path, student asks AI tutor, instructor creates course, admin views analytics, student completes assessment)
- Milestones (5-6 phases)
- Pricing (Starter $500/mo for 100 learners, Pro $2K/mo for 1000, Enterprise $5K+ unlimited)
- Success metrics

### File 2: `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/docs/ARCHITECTURE.md`

System architecture with:
- ASCII architecture diagram showing: Clients → ALB → Next.js + FastAPI → Services (Course, Learning Path, AI Tutor, Recommendation, Assessment, Analytics, Video) → Repos → Supabase + Redis + S3 + OpenAI
- Layer breakdown
- Data flow for 3 flows: personalized learning path generation, AI tutor conversation, video engagement tracking
- AI/ML pipeline (Haiku for classification/intent, GPT-4o for tutoring, embedding models for recommendations, prediction models for dropout)
- Key decisions with rationale
- Infrastructure details (S3 for content, CloudFront for delivery)

### File 3: `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/docs/API_SPEC.md`

Full API specification with endpoint groups:
1. Auth (login, signup, refresh, roles)
2. Courses (CRUD, publish, enroll, curriculum)
3. Lessons/Content (CRUD, ordering, video upload)
4. Learning Paths (generate, customize, progress)
5. AI Tutor (chat, suggest, explain)
6. Assessments (CRUD, submit, grade, analytics)
7. Recommendations (get, feedback)
8. Progress (track, milestones, streaks)
9. Analytics (student, course, instructor, org-wide)
10. Knowledge Graph (nodes, edges, visualize)
11. Video (upload, stream, engagement events)
12. Certificates (generate, verify)
13. Notifications (CRUD, preferences)
14. Admin (config, users, orgs)
15. WebSocket events for live tutoring
16. Health check

### File 4: `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/docs/DB_SCHEMA.md`

Full database schema (25+ tables):
- tenants, users, user_profiles, courses, course_sections, lessons, lesson_content, learning_paths, learning_path_nodes, enrollments, progress_records, lesson_progress, assessments, assessment_questions, assessment_submissions, assessment_answers, knowledge_graph_nodes, knowledge_graph_edges, recommendations, recommendation_feedback, video_events, certificates, discussions, discussion_replies, notifications, gamification_points, badges, user_badges, streaks, ai_tutor_conversations, ai_tutor_messages, ai_decision_logs, audit_logs, api_keys
- All with organization_id scoping, RLS policies, indexes, enums
- Enums: course_status, lesson_type, content_type, enrollment_status, progress_status, assessment_type, question_type, difficulty_level, knowledge_node_type, certificate_status, notification_type

### File 5: `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/docs/DEPLOYMENT.md`

Deployment guide matching P1's structure:
- Docker setup
- AWS ECS Fargate + ALB + S3 + CloudFront (for video/content delivery)
- Environment variables
- CI/CD (GitHub Actions)
- Monitoring and health checks

### File 6: Updated `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/CLAUDE.md`

Rewrite to match P1 SupportIQ CLAUDE.md structure:
- Project Identity block
- Tech Stack table
- Cost Targets (AI tutor response < $0.03, classification $0.001, recommendation $0.002)
- MVP Scope (include/exclude)
- Key Docs section
- Architecture Overview (ASCII)
- LangGraph Agents (5): Intent Agent, Tutor Agent, Recommendation Agent, Assessment Agent, Path Generation Agent
- Project Structure (backend + frontend folder trees)
- Design System (same "Euron" design as P1)
- Database Schema summary
- API Endpoints summary
- Key Flows (4)
- Build Order (4 phases)
- Coding Conventions
- Environment Variables
- Development Workflow
- References

### File 7: `/Volumes/Dhruv_SSD/AIwithDhruv/Claude/Euron/Zero-to-Production-AI-Product-Engineering/learning-os/docs/PROMPT.md`

Save the full prompt that was used to generate these docs (the COMMON-PROMPT.md content with PROJECT TAG: P4). Format:
```
# Generation Prompt — LearnOS (P4)
> Timestamp: 2026-03-22
> Source: COMMON-PROMPT.md with PROJECT TAG: P4

[Full prompt text]
```

NOW WRITE ALL 7 FILES. Make them production-grade, detailed, and matching or exceeding the quality of P1 SupportIQ docs.
