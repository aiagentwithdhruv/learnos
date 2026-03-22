# Product Requirements Document — LearnOS

## Product Name

LearnOS — AI-Powered Personalized Learning OS

## Problem

Corporate training is broken. Companies spend **$1,200-$1,800 per employee per year** on training programs with **less than 30% completion rates**. The global corporate L&D market is $370B+ and growing, yet:

1. **One-size-fits-all content fails.** Every learner gets the same linear path regardless of prior knowledge, learning speed, or role. Result: boredom for advanced learners, frustration for beginners, and dropout across the board.
2. **Instructors can't personalize at scale.** A single instructor managing 100-500+ learners cannot track individual progress, identify at-risk students, or adapt content in real time. Manual intervention doesn't scale.
3. **Students drop out silently.** Without early-warning systems, learners disengage and disappear. By the time anyone notices, it's too late. EdTech platforms report 85-95% dropout rates for self-paced courses.
4. **No intelligent recommendations.** Existing LMS platforms serve static catalogs. Learners waste hours searching for the right next course. There's no "Netflix for learning" that surfaces exactly what you need, when you need it.
5. **Assessment is shallow.** Multiple-choice quizzes test recall, not understanding. There's no adaptive assessment that adjusts difficulty based on mastery, no AI that can explain *why* an answer is wrong.
6. **Video engagement is a black box.** Instructors upload hours of video with zero insight into which segments learners rewatch, skip, or drop off at. Content improvement is guesswork.
7. **Knowledge gaps compound.** Without knowledge graph-based prerequisites, learners build on shaky foundations. Gaps in Module 2 become failures in Module 8.

**The opportunity:** An AI-powered learning platform that adapts in real time — personalized paths, AI tutors, intelligent recommendations, predictive analytics — can 3x completion rates, cut training costs by 40%, and deliver measurable learning outcomes.

---

## Core Users

| User | Role | Key Needs |
|------|------|-----------|
| **Student / Learner** | Consumes courses, follows learning paths, interacts with AI tutor, takes assessments | Personalized path, clear progress, instant help, engaging content |
| **Instructor** | Creates courses, monitors students, reviews analytics, manages assessments | Easy authoring, student insights, engagement data, AI-assisted grading |
| **Course Creator** | Builds curriculum, uploads content, designs assessments, manages knowledge graph | Bulk content tools, template library, graph editor, analytics |
| **Organization Manager** | Manages teams, assigns learning paths, tracks org-wide metrics, manages budget | Team analytics, compliance tracking, ROI reporting, bulk enrollment |
| **Admin** | System configuration, user management, AI settings, tenant management | Full control panel, usage monitoring, security settings, API keys |

---

## Core Modules (18 Feature Areas)

### 1. Course Management
- Course CRUD (title, description, thumbnail, category, tags, difficulty)
- Course sections and lesson ordering (drag-and-drop curriculum builder)
- Course publishing workflow (draft → review → published → archived)
- Course versioning (track changes, rollback)
- Course cloning and templates
- Prerequisite course configuration
- Multi-format content support (video, text, PDF, interactive)
- Course ratings and reviews

### 2. Learning Paths
- AI-generated personalized learning paths based on goals, skill level, and role
- Manual learning path creation by instructors/admins
- Adaptive path adjustment based on assessment performance
- Milestone-based progression (unlock next module after mastery)
- Multiple path options per goal (beginner → advanced tracks)
- Path completion certificates
- Estimated time-to-completion with dynamic updates

### 3. AI Tutor (RAG-Powered)
- Chat-based AI tutor available on every lesson page
- Context-aware responses grounded in course materials (RAG)
- Socratic method — guides toward answers rather than giving them directly
- Code explanation and debugging assistance (for technical courses)
- Follow-up question understanding (multi-turn conversation)
- Source citations from course materials
- Escalation to human instructor when confidence is low
- Voice-based tutoring (post-MVP)

### 4. Content Library
- Centralized content repository across all courses
- Content types: video, text/markdown, PDF, slides, code notebooks, interactive exercises
- Content tagging and categorization
- Content reuse across multiple courses
- Version control for content updates
- Content effectiveness scoring (engagement, completion, quiz pass rate)
- Bulk upload and import (SCORM, xAPI compatibility — post-MVP)

### 5. Video Player & Analytics
- HLS adaptive streaming (quality auto-adjusts to bandwidth)
- Playback speed control (0.5x - 2x)
- Bookmarks and notes at timestamps
- Engagement heatmap (which segments are watched, rewatched, skipped)
- Drop-off point detection
- Auto-generated chapters from transcript
- Searchable video transcripts
- Picture-in-picture support
- CloudFront CDN delivery for low-latency global playback

### 6. Assessments & Quizzes
- Multiple question types: MCQ, multi-select, true/false, short answer, coding challenge, essay
- Adaptive difficulty (adjusts based on learner performance)
- AI-powered grading for short answer and essay (with rubric)
- Timed and untimed modes
- Randomized question pools (prevent cheating)
- Detailed explanations for incorrect answers
- Assessment analytics (difficulty index, discrimination index)
- Pre-assessment for placement (skip what you already know)

### 7. Knowledge Graph
- Visual knowledge graph showing concept relationships
- Prerequisite mapping (Concept A → requires Concept B)
- Gap detection (identify missing prerequisites for a learner)
- Graph-based learning path generation
- Interactive graph explorer for students
- Instructor tools to build and edit graph nodes/edges
- Auto-suggestion of edges based on content analysis (post-MVP)

### 8. Recommendation Engine
- Collaborative filtering (learners like you also took...)
- Content-based filtering (based on your interests and history...)
- Knowledge graph-aware recommendations (fill your gaps first)
- Trending courses and popular paths
- "Continue where you left off" smart resume
- Time-based recommendations (short lessons for busy days)
- Feedback loop: thumbs up/down on recommendations to improve accuracy
- Cold-start handling for new users (onboarding quiz)

### 9. Student Dashboard
- Progress overview (courses in progress, completed, bookmarked)
- Learning streak tracker (daily/weekly consistency)
- Skill radar chart (strengths and gaps visualization)
- Next recommended actions ("Continue Module 3", "Take Quiz 5")
- Time spent analytics (daily, weekly, monthly)
- Achievement badges and certificates
- Upcoming deadlines and milestones
- AI tutor quick-access

### 10. Instructor Dashboard
- Class overview (enrollment, completion, average scores)
- Student-level drill-down (progress, engagement, at-risk flags)
- Content performance metrics (which lessons have highest drop-off)
- Assessment analytics (question-level performance)
- AI-assisted student outreach (suggested messages for at-risk students)
- Course revenue and enrollment trends
- Discussion forum moderation queue
- Bulk actions (send announcements, assign paths)

### 11. Progress Tracking
- Lesson-level progress (not started, in progress, completed)
- Section and course completion percentages
- Time-on-task tracking (actual time spent per lesson)
- Assessment scores and attempt history
- Mastery level per knowledge graph node
- Progress syncing across devices
- Progress export (for compliance and reporting)

### 12. Gamification
- XP points for lesson completion, quiz scores, streaks, participation
- Level system (Beginner → Expert with thresholds)
- Achievement badges (First Course, 7-Day Streak, Top Scorer, etc.)
- Leaderboards (course-level, org-level, global)
- Daily/weekly challenges
- Streak protection (miss one day without breaking streak)
- Gamification settings per organization (enable/disable)

### 13. Certificates
- Auto-generated certificates on course/path completion
- Customizable certificate templates (org branding)
- Unique verification codes and public verification URLs
- PDF download and LinkedIn share
- Expiration and renewal for compliance courses
- Batch certificate generation for cohorts

### 14. Analytics & Reporting
- Organization-wide metrics (enrollment, completion, engagement, costs)
- Course-level analytics (funnel: enrolled → started → completed)
- Learner cohort analysis (by department, role, location)
- AI usage metrics (tutor conversations, tokens, cost per learner)
- Dropout prediction alerts (at-risk learner identification)
- Success prediction (likelihood of completion)
- Exportable reports (CSV, PDF)
- Scheduled report delivery (email)

### 15. Notification System
- In-app notifications (new course, deadline, achievement)
- Email notifications (configurable per user)
- Push notifications (mobile — post-MVP)
- Notification preferences (frequency, channels, types)
- Instructor notifications (new enrollment, student at-risk, quiz completed)
- Admin notifications (system health, usage limits)
- Digest mode (daily/weekly summary)

### 16. Admin Panel
- Tenant/organization management (create, configure, billing)
- User management (invite, roles, deactivate)
- AI configuration (model selection, temperature, cost limits)
- System health monitoring
- API key management
- Feature flags per organization
- Content moderation tools
- Audit log viewer

### 17. Content Ingestion Pipeline
- Async document processing (PDF, DOCX, slides → parsed text)
- Video transcription (Whisper or external STT)
- Text chunking with configurable strategies
- Embedding generation (OpenAI text-embedding-3-small)
- Knowledge graph node extraction from content
- Status tracking (pending → processing → ready → failed)
- Retry and error handling for failed ingestion

### 18. Discussion Forums
- Course-level discussion threads
- Lesson-specific Q&A
- AI-suggested answers for common questions
- Upvoting and best-answer marking
- Instructor pinned posts
- @mentions and notifications
- Search across forums

---

## MVP Scope

### INCLUDE in MVP (Phase 1)

1. **Auth & RBAC** — Login/signup, role-based access (admin, instructor, student), JWT via Supabase Auth
2. **Course Management** — Course CRUD, sections, lessons, publishing workflow
3. **Content Library** — Video, text, PDF upload and management; S3 + CloudFront delivery
4. **Video Player** — HLS streaming, playback controls, basic engagement events
5. **Learning Paths** — AI-generated paths based on goals/skill assessment; manual path creation
6. **AI Tutor (RAG)** — Chat on every lesson page, KB-powered responses, citations, WebSocket streaming
7. **Assessments** — MCQ, short answer; auto-grading; pre-assessment for placement
8. **Knowledge Graph** — Basic node/edge CRUD; prerequisite mapping; gap detection
9. **Recommendation Engine** — Content-based + collaborative filtering; cold-start onboarding
10. **Progress Tracking** — Lesson/section/course completion; time tracking; streaks
11. **Student Dashboard** — Progress overview, recommendations, streak, next actions
12. **Instructor Dashboard** — Class overview, student drill-down, content metrics
13. **Basic Analytics** — Enrollment, completion, engagement metrics per org
14. **Notifications** — In-app + email for key events
15. **Admin Panel** — User management, AI config, system health
16. **Content Ingestion** — Async PDF/text processing, chunking, embedding for RAG

### EXCLUDE from MVP (Post-launch)

- Voice-based AI tutoring
- Gamification (XP, badges, leaderboards)
- Certificates (auto-generation, verification)
- Discussion forums
- SCORM/xAPI import
- Advanced video analytics (heatmaps, chapter generation)
- Dropout/success prediction ML models
- Mobile native app
- LangGraph multi-agent orchestration
- Scheduled reports and exports
- Advanced knowledge graph (auto-node extraction from content)
- Multi-language support
- SSO / SAML integration
- Bulk enrollment and cohort management

---

## User Flows

### 1. Student Enrolls and Gets Personalized Path

```
Student signs up → Completes onboarding quiz (goals, experience, role)
→ System generates skill profile → AI generates personalized learning path
→ Path shown with milestones and estimated timeline
→ Student starts first lesson → Progress tracked automatically
→ After each assessment, path adjusts based on performance
```

### 2. Student Asks AI Tutor

```
Student is on lesson page → Clicks "Ask AI Tutor"
→ WebSocket /ws/tutor/{conversation_id} opens
→ Student types question → RAG retrieves relevant lesson chunks
→ GPT-4o generates Socratic response with citations
→ Multi-turn conversation continues → Messages stored in DB
→ If confidence < threshold → Suggest "Ask your instructor"
```

### 3. Instructor Creates Course

```
Instructor opens course builder → Creates course (title, description, category)
→ Adds sections → Adds lessons (video upload, text, PDF)
→ Videos uploaded to S3 → Transcribed → Chunked → Embedded for RAG
→ Creates assessments for each section → Maps knowledge graph nodes
→ Sets prerequisites → Reviews in preview mode → Publishes course
```

### 4. Admin Views Organization Analytics

```
Admin logs in → Opens Analytics dashboard
→ Sees org-wide metrics: active learners, completion rate, avg engagement
→ Drills into course-level funnel (enrolled → started → completed)
→ Views at-risk learner list (predicted dropouts)
→ Exports monthly report as CSV → Schedules automated email delivery
```

### 5. Student Completes Assessment

```
Student finishes lesson section → Assessment unlocked
→ Pre-assessment offered (skip if you know this)
→ Student takes quiz → Adaptive difficulty adjusts per question
→ Short answers graded by AI (GPT-4o with rubric)
→ Results shown with explanations for incorrect answers
→ Mastery score updates knowledge graph node
→ Learning path adjusts if gaps detected
```

---

## Milestones

| Phase | What | Target |
|-------|------|--------|
| **v0.1** | Auth + Course CRUD + Video upload + Basic player | Week 2 |
| **v0.2** | Content ingestion pipeline + RAG + AI Tutor chat | Week 4 |
| **v0.3** | Learning paths (AI-generated) + Knowledge graph + Recommendations | Week 6 |
| **v0.4** | Assessments + Progress tracking + Student/Instructor dashboards | Week 8 |
| **v0.5** | Analytics + Notifications + Admin panel + Multi-tenant | Week 10 |
| **v1.0** | Polish, testing, deployment, first customer onboarding | Week 12 |

---

## Pricing

| Package | Price | Includes |
|---------|-------|----------|
| **Starter** | $500/mo | Up to 100 learners, 50 courses, AI tutor (5K messages/mo), 50GB storage, email support |
| **Pro** | $2,000/mo | Up to 1,000 learners, unlimited courses, AI tutor (50K messages/mo), 500GB storage, analytics, custom branding |
| **Enterprise** | $5,000+ setup + $3,000/mo | Unlimited learners, SSO/SAML, advanced analytics, dedicated support, custom integrations, SLA guarantee |

**Unit Economics:**
- AI tutor message: ~$0.02-0.03 (RAG retrieval + GPT-4o)
- Classification/intent: ~$0.001 (Haiku)
- Recommendation computation: ~$0.002 per request
- Video storage: ~$0.023/GB/mo (S3) + $0.085/GB transfer (CloudFront)
- Target gross margin: 75-85%

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Course completion rate | > 60% (vs industry 15-30%) |
| AI tutor resolution rate | > 80% without instructor escalation |
| Average time-to-first-lesson | < 5 minutes after signup |
| Student engagement (weekly active) | > 70% of enrolled |
| Recommendation click-through rate | > 25% |
| Assessment pass rate improvement | > 20% with adaptive paths |
| AI cost per learner per month | < $2.00 |
| System uptime | 99.9% |
| Zero data leakage between tenants | 100% |
| FERPA compliance | Full |

---

## Product Development Lifecycle

```
BRD → PRD →
    ├── Requirements from customer           done (EdTech/L&D use case)
    ├── Tech stack decisions                  done (FastAPI, Next.js, Supabase, LangGraph)
    ├── Third party services                  done (OpenAI, AWS S3, CloudFront)
    ├── Feature details                       done (18 modules above)
    ├── Timeline breakdown                    done (v0.1-v1.0 milestones)
    └── Sprint-wise delivery plan             done (6 sprints below)
            │
            ▼
    Customer Approval                         Sell to EdTech / Corp L&D / University
    NDA Sign-off
    Create Team:
            ├── PM                            → Dhruv
            ├── Lead                          → Claude Code
            ├── Devs                          → Dhruv + Claude Code
            └── Designer                      → v0.dev + Tailwind
                    │
                    ▼
            Design (UI/UX)                    Wireframes
            Sprint Planning →
                    ├── Frontend (Web)        Next.js + TypeScript
                    ├── Backend (APIs + AI)   FastAPI + LangGraph
                    ├── Testing               Pytest + Playwright
                    └── Mobile                (v2)
```

### Sprint-Wise Delivery Plan

| Sprint | Duration | Focus | Deliverables |
|--------|----------|-------|-------------|
| **1** | Week 1-2 | Foundation | DB schema, Supabase auth, project scaffold, Docker Compose, course CRUD API |
| **2** | Week 3-4 | Content + AI | Video upload (S3), content ingestion pipeline, RAG pipeline, AI tutor chat |
| **3** | Week 5-6 | Intelligence | Learning path generation, knowledge graph, recommendation engine, assessments |
| **4** | Week 7-8 | Frontend | Student dashboard, instructor dashboard, course player, AI tutor UI |
| **5** | Week 9-10 | Platform | Analytics, notifications, admin panel, multi-tenant isolation, progress tracking |
| **6** | Week 11-12 | Launch | E2E tests, bug fixes, Docker production, deploy, first customer onboarding |

### Post-Deploy

| Phase | Duration | What Happens |
|-------|----------|-------------|
| **Handover** | Week 13-14 | Documentation, admin training, runbooks, knowledge transfer |
| **Hypercare** | 30-90 days | Bug fixes, AI accuracy monitoring, recommendation tuning, dropout model calibration |
| **Support Contract** | Monthly | Content updates, model tuning, analytics reports, uptime SLA |

**AI-specific hypercare:**
- Monitor AI tutor accuracy (target: 80%+ resolution)
- Track recommendation relevance (target: 25%+ CTR)
- Monitor cost per learner (target: < $2/mo)
- Knowledge graph coverage scoring
- Dropout prediction accuracy (if enabled)
- Embedding quality and retrieval relevance

**Support contract = recurring revenue:** $5K setup becomes $3K/mo ongoing.

---

## Compliance Considerations

### FERPA (Family Educational Rights and Privacy Act)
- Student education records must be protected
- Access limited to authorized personnel only
- Audit trail for all data access
- Data retention and deletion policies
- Parental consent for minors (if applicable)
- No sharing of personally identifiable student data without consent

### Data Protection
- GDPR compliance for EU learners
- DPDPA compliance for Indian learners
- Data encryption at rest and in transit
- Right to erasure (delete learner data on request)
- Data portability (export learning records)

---

## References

- Architecture: `docs/ARCHITECTURE.md`
- API Spec: `docs/API_SPEC.md`
- DB Schema: `docs/DB_SCHEMA.md`
- Deployment: `docs/DEPLOYMENT.md`
