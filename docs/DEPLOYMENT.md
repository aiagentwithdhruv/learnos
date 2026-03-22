# Deployment: LearnOS — AI-Powered Personalized Learning OS

## Overview

Deployment targets **AWS** for compute, storage, networking, and CDN. The application uses **Supabase** (hosted PostgreSQL + Auth) and **OpenAI** as external services; credentials and configuration are provided via environment variables and secret managers. This document describes the deployment architecture and expectations.

---

## Tech Stack Recap

| Component | Choice |
|-----------|--------|
| **Web app** | Next.js (Node.js); Student + Instructor + Admin UI; server-rendered on AWS |
| **Backend** | Python FastAPI; containerized |
| **Database** | Supabase (PostgreSQL + pgvector) — external; connection string via env |
| **Cache / Queue** | Redis — ElastiCache or self-managed on ECS |
| **AI** | OpenAI API — key via env/secrets |
| **Object storage** | AWS S3 (video, PDF, images, certificates) |
| **CDN** | AWS CloudFront (video streaming, static assets) |
| **Secrets** | AWS Secrets Manager or Parameter Store |
| **Observability** | CloudWatch Logs/Metrics; optional Sentry |

---

## AWS Architecture (Logical)

### Compute

- **Web app (Next.js):** ECS Fargate (Node.js container) behind ALB. Serves Student, Instructor, and Admin interfaces (same app, role-based routing).
- **Backend (FastAPI):** ECS Fargate (Python container) behind same ALB. REST + WebSocket endpoints. Scale by task count.
- **Workers:** Separate ECS tasks for async jobs (content ingestion, recommendation batch, analytics aggregation, notifications). Consume from SQS or Redis queues.

### Networking

- **VPC:** Private subnets for backend, workers, Redis. Public subnets for ALB.
- **ALB:** Terminate TLS; route by path:
  - `/api/*` → FastAPI backend
  - `/ws/*` → FastAPI backend (WebSocket)
  - `/*` → Next.js frontend
- **WebSocket:** ALB supports WebSocket natively; ensure idle timeout ≥ 300s for AI tutor sessions.
- **Outbound:** Backend needs access to OpenAI, Supabase, S3, CloudFront.

### Storage and CDN

- **S3 Buckets:**
  - `learnos-content-{env}` — Video files, PDFs, images (lifecycle: archive after 1 year)
  - `learnos-certificates-{env}` — Generated certificate PDFs
  - `learnos-uploads-{env}` — Temporary upload bucket (lifecycle: delete after 7 days)
- **CloudFront Distribution:**
  - Origin: `learnos-content-{env}` S3 bucket
  - Behavior: HLS streaming (`*.m3u8`, `*.ts` files) + static assets
  - Access: Signed URLs (time-limited, per-enrollment validation)
  - Cache: 24h for video segments, 1h for manifests
  - Geographic: All edge locations (global learner base)

### Data and Caching

- **Supabase:** Hosted; connection string (with connection pooler) in secrets.
- **Redis (ElastiCache):** In VPC; used for recommendation cache, session state, feature store, rate limiting, async queues.
- **SQS Queues:**
  - `learnos-ingestion-{env}` — Content processing jobs
  - `learnos-recommendations-{env}` — Batch recommendation compute
  - `learnos-notifications-{env}` — Email and in-app notifications
  - `learnos-analytics-{env}` — Video event and progress aggregation
  - All with dead-letter queues for failed messages.

### Secrets and Config

- **Secrets Manager:** Store Supabase URL/key, OpenAI API key, JWT secret, S3 credentials, CloudFront key pair.
- **Environment:** Per-environment config (dev/staging/prod): API base URL, feature flags, log level, AI model selection.

### DNS and TLS

- **Route 53:** `learnos.aiwithdhruv.com` → ALB.
- **ACM:** TLS certificate for `learnos.aiwithdhruv.com` + `*.learnos.aiwithdhruv.com`.
- **CloudFront:** Separate certificate for CDN domain.

---

## Docker Setup

### Backend Dockerfile

```dockerfile
# Multi-stage build
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . .
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD curl -f http://localhost:8000/api/v1/health || exit 1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine
WORKDIR /app
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/node_modules ./node_modules
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD curl -f http://localhost:3000/ || exit 1
CMD ["npm", "start"]
```

### Docker Compose (Local Development)

```yaml
version: "3.8"
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    env_file: ./backend/.env
    depends_on:
      - redis
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    env_file: ./frontend/.env
    depends_on:
      - backend
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: npm run dev

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  worker:
    build: ./backend
    env_file: ./backend/.env
    depends_on:
      - redis
    command: python -m app.workers.main

volumes:
  redis_data:
```

---

## CI/CD (GitHub Actions)

### Pipeline Steps

1. **On push/PR to `main`:**
   - Lint (ruff for Python, eslint for TypeScript)
   - Unit tests (pytest, jest)
   - Integration tests (API tests with test DB)
   - Build Docker images
   - Push to ECR (on merge to `main` only)

2. **On merge to `main`:**
   - Deploy to staging (automatic)
   - Run smoke tests against staging
   - Deploy to production (manual approval)

3. **Migrations:**
   - Run `supabase db push` as deployment step
   - Ensure backward compatibility during rolling updates

### Example Workflow

```yaml
name: CI/CD
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      redis:
        image: redis:7-alpine
        ports: [6379:6379]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - name: Backend tests
        run: |
          cd backend
          pip install -r requirements.txt -r requirements-dev.txt
          ruff check .
          pytest --tb=short -q
      - name: Frontend tests
        run: |
          cd frontend
          npm ci
          npm run lint
          npm test

  deploy:
    needs: test
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      - uses: aws-actions/amazon-ecr-login@v2
      - name: Build and push images
        run: |
          docker build -t $ECR_REGISTRY/learnos-backend:$GITHUB_SHA ./backend
          docker build -t $ECR_REGISTRY/learnos-frontend:$GITHUB_SHA ./frontend
          docker push $ECR_REGISTRY/learnos-backend:$GITHUB_SHA
          docker push $ECR_REGISTRY/learnos-frontend:$GITHUB_SHA
      - name: Deploy to ECS
        run: |
          aws ecs update-service --cluster learnos --service backend --force-new-deployment
          aws ecs update-service --cluster learnos --service frontend --force-new-deployment
```

---

## Environments

| Environment | Compute | Database | Redis | S3/CDN | Notes |
|-------------|---------|----------|-------|--------|-------|
| **Dev** | Single ECS task each | Supabase free tier | Single ElastiCache node | Dev S3 bucket, no CDN | Local Docker Compose preferred |
| **Staging** | 2 tasks each | Supabase Pro | Single ElastiCache node | Staging bucket + CDN | Mirrors production topology |
| **Production** | 2-4 tasks (auto-scale) | Supabase Pro (pooler) | Multi-AZ ElastiCache | Production bucket + CDN | Multi-AZ, auto-scaling |

---

## Environment Variables

```env
# Supabase
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=eyJ...
SUPABASE_SERVICE_ROLE_KEY=eyJ...
DATABASE_URL=postgresql://...

# OpenAI
OPENAI_API_KEY=sk-...

# Redis
REDIS_URL=redis://localhost:6379

# AWS S3
AWS_S3_CONTENT_BUCKET=learnos-content-dev
AWS_S3_CERTIFICATES_BUCKET=learnos-certificates-dev
AWS_S3_UPLOAD_BUCKET=learnos-uploads-dev
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=us-east-1

# CloudFront
CLOUDFRONT_DISTRIBUTION_ID=...
CLOUDFRONT_DOMAIN=cdn.learnos.aiwithdhruv.com
CLOUDFRONT_KEY_PAIR_ID=...
CLOUDFRONT_PRIVATE_KEY=...  # via Secrets Manager

# App
APP_ENV=development
API_BASE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000
JWT_SECRET=...

# Feature Flags
ENABLE_GAMIFICATION=false
ENABLE_CERTIFICATES=false
ENABLE_DISCUSSIONS=false
ENABLE_VOICE_TUTOR=false
```

---

## Monitoring and Health Checks

### Health Endpoints

- `GET /api/v1/health` — Basic liveness (200 if running)
- `GET /api/v1/health/detailed` — Component-level: DB, Redis, S3, OpenAI

### CloudWatch Metrics

| Metric | Alarm Threshold | Action |
|--------|----------------|--------|
| API error rate (5xx) | > 5% for 5 min | SNS → Slack/email |
| API latency p95 | > 3000ms for 5 min | SNS alert |
| ECS task unhealthy | Any task failing health check | Auto-replace task |
| Redis memory usage | > 80% | SNS alert, investigate |
| SQS dead-letter depth | > 10 messages | SNS alert |
| AI token spend (daily) | > $50 | SNS alert |
| S3 storage (monthly) | > 80% of plan limit | SNS alert |

### Application Logging

- Structured JSON format
- Fields: `timestamp`, `level`, `request_id`, `user_id`, `organization_id`, `service`, `message`, `error`
- Log groups: `/learnos/backend`, `/learnos/frontend`, `/learnos/workers`
- Retention: 30 days (dev), 90 days (staging), 1 year (production)

### AI-Specific Monitoring

- Token usage per model per day
- AI tutor response latency (p50, p95)
- Recommendation relevance (click-through rate)
- Ingestion pipeline success/failure rate
- Cost per learner per month

---

## Security and Compliance

- **IAM:** Least-privilege roles for ECS tasks; no long-term keys in code.
- **Network:** Security groups restrict access; no public access to Redis or SQS.
- **Secrets:** All credentials via Secrets Manager; rotated per policy.
- **FERPA:** Student data encrypted at rest (S3 SSE, Supabase encryption); access logged in audit_logs; data retention policies enforced.
- **GDPR/DPDPA:** Right to erasure implemented; data export available; consent tracking.
- **Video security:** Signed CloudFront URLs; enrollment validation before URL generation; no public video access.

---

## Scaling Considerations

| Component | Scaling Strategy | Trigger |
|-----------|-----------------|---------|
| FastAPI backend | ECS auto-scaling (CPU/memory) | CPU > 70% |
| Next.js frontend | ECS auto-scaling (request count) | Requests > 1000/min |
| Workers | SQS-based scaling | Queue depth > 100 |
| Redis | Vertical (node size) | Memory > 80% |
| S3 | Unlimited (managed) | N/A |
| CloudFront | Unlimited (managed) | N/A |
| Supabase | Plan upgrade | Connection count, storage |

---

## References

- **PRD:** docs/PRD.md
- **Architecture:** docs/ARCHITECTURE.md
- **API:** docs/API_SPEC.md
- **DB schema:** docs/DB_SCHEMA.md
