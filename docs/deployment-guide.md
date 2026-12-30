> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# Deployment Guide

## Overview

EduFinance AI is deployed as a modular monolith with separate frontend and backend services sharing a PostgreSQL database.

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Vercel    │     │  Render/    │     │  Managed    │
│  (Frontend) │────▶│  Railway    │────▶│  PostgreSQL │
│  Next.js    │     │  FastAPI    │     │  Database   │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  S3/MinIO   │
                    │  (Reports)  │
                    └─────────────┘
```

---

## Prerequisites

### Accounts Required
- **GitHub** - Source control
- **Vercel** - Frontend hosting
- **Render** or **Railway** - Backend hosting
- **Neon/Supabase/PlanetScale/RDS** - Managed PostgreSQL
- **AWS S3/Cloudflare R2/MinIO** - Report storage (optional for MVP)

### Local Tools
- Docker & Docker Compose
- Node.js 20+
- Python 3.12+
- Git

---

## Environment Variables

### Backend (.env)
```bash
# Application
APP_ENV=production
APP_NAME="EduFinance AI"
DEBUG=false

# Database (provided by managed service)
DATABASE_URL=postgresql+psycopg://user:pass@host:5432/dbname

# URLs
FRONTEND_URL=https://edufinance.ai
BACKEND_URL=https://api.edufinance.ai

# External APIs (optional)
FX_API_KEY=your_fx_api_key
FX_API_BASE_URL=https://api.exchangerate.host

# Report Storage
REPORT_STORAGE_DIR=/app/storage/reports
# For S3:
# AWS_ACCESS_KEY_ID=xxx
# AWS_SECRET_ACCESS_KEY=xxx
# AWS_S3_BUCKET=edufinance-reports
# AWS_REGION=us-east-1

# Logging
LOG_LEVEL=INFO
```

### Frontend (Vercel Environment Variables)
```bash
NEXT_PUBLIC_API_URL=https://api.edufinance.ai/api/v1
```

---

## Database Setup

### Managed PostgreSQL Providers

| Provider | Free Tier | Notes |
|----------|-----------|-------|
| Neon | Yes | Serverless, branching |
| Supabase | Yes | Includes auth, storage |
| PlanetScale | Yes | MySQL-compatible |
| Railway | Yes | Simple PostgreSQL |
| Render | Yes | Managed PostgreSQL |
| AWS RDS | No | Production-grade |

### Initial Setup
```bash
# 1. Create database
# 2. Run migrations
alembic upgrade head

# 3. Seed initial data
python scripts/seed_all.py

# 4. Verify
alembic current
```

### Connection Pooling (Production)
```python
# In database.py
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600,
)
```

---

## Backend Deployment (Render/Railway)

### Render Blueprint (render.yaml)
```yaml
services:
  - type: web
    name: edufinance-backend
    runtime: python
    buildCommand: "pip install -r requirements.txt"
    startCommand: "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
    envVars:
      - key: APP_ENV
        value: production
      - key: DATABASE_URL
        fromDatabase:
          name: edufinance-db
          property: connectionString
      - key: FRONTEND_URL
        value: https://edufinance.ai
      - key: BACKEND_URL
        value: https://api.edufinance.ai
    healthCheckPath: /api/v1/health
    autoDeploy: true

databases:
  - name: edufinance-db
    databaseName: edufinance
    user: edufinance
    plan: starter
```

### Railway (railway.toml)
```toml
[build]
builder = "NIXPACKS"
buildCommand = "pip install -r requirements.txt"

[deploy]
startCommand = "uvicorn app.main:app --host 0.0.0.0 --port $PORT"
healthcheckPath = "/api/v1/health"
healthcheckTimeout = 30

[environments.production]
variables = { APP_ENV = "production", DEBUG = "false" }
```

### Deploy Steps
```bash
# Render
1. Connect GitHub repo
2. Select "Web Service"
3. Add render.yaml or configure manually
4. Add PostgreSQL database
5. Set environment variables
6. Deploy

# Railway
1. Connect GitHub repo
2. Add PostgreSQL plugin
3. Set environment variables
4. Deploy
```

### Health Check
```bash
curl https://api.edufinance.ai/api/v1/health
# Expected: {"status": "healthy", "service": "edufinance-api"}
```

---

## Frontend Deployment (Vercel)

### Vercel Configuration (vercel.json)
```json
{
  "buildCommand": "npm run build",
  "devCommand": "npm run dev",
  "installCommand": "npm ci",
  "framework": "nextjs",
  "regions": ["iad1"],
  "functions": {
    "app/**/*.ts": {
      "maxDuration": 30
    }
  },
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        { "key": "X-Content-Type-Options", "value": "nosniff" },
        { "key": "X-Frame-Options", "value": "DENY" },
        { "key": "X-XSS-Protection", "value": "1; mode=block" }
      ]
    }
  ]
}
```

### Deploy Steps
```bash
# 1. Connect GitHub repo to Vercel
# 2. Configure project:
#    - Framework: Next.js
#    - Build Command: npm run build
#    - Output Directory: .next
#    - Install Command: npm ci
# 3. Add environment variable:
#    NEXT_PUBLIC_API_URL = https://api.edufinance.ai/api/v1
# 4. Deploy

# Custom domain:
# 1. Add domain in Vercel dashboard
# 2. Configure DNS (CNAME to cname.vercel-dns.com)
# 3. SSL auto-provisioned
```

### Build Verification
```bash
# Local build test
cd frontend
npm ci
npm run lint
npx tsc --noEmit
npm run build
```

---

## Report Storage

### Option 1: Local Storage (MVP/Development)
```bash
# Backend Docker volume
volumes:
  - ./backend/storage:/app/storage
```

### Option 2: AWS S3 (Production)
```bash
# Environment variables
AWS_ACCESS_KEY_ID=xxx
AWS_SECRET_ACCESS_KEY=xxx
AWS_S3_BUCKET=edufinance-reports
AWS_REGION=us-east-1
AWS_S3_PREFIX=reports/
```

```python
# In reports/storage.py
import boto3
from botocore.config import Config

s3 = boto3.client(
    's3',
    config=Config(signature_version='s3v4'),
    region_name=os.getenv('AWS_REGION')
)

def upload_report(file_path: Path, key: str) -> str:
    s3.upload_file(str(file_path), BUCKET, key)
    return s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': BUCKET, 'Key': key},
        ExpiresIn=3600
    )
```

### Option 3: Cloudflare R2 (Cost-effective)
```bash
# S3-compatible
AWS_S3_ENDPOINT=https://<account>.r2.cloudflarestorage.com
```

---

## SSL/TLS Configuration

### Automatic (Vercel/Render/Railway)
All platforms provide automatic HTTPS with Let's Encrypt.

### Custom Domain Setup
```bash
# 1. Add domain in platform dashboard
# 2. DNS Records:
#    Type: CNAME
#    Name: api (or @ for root)
#    Value: <platform-provided-cname>
# 3. Wait for SSL provisioning (5-30 min)
# 4. Verify HTTPS works
```

### Security Headers
Already configured in:
- `vercel.json` (frontend)
- FastAPI middleware (backend)

---

## Monitoring & Logging

### Health Endpoints
```bash
# Backend
GET /api/v1/health
GET /api/v1/health/db

# Frontend
GET / (200 OK)
```

### Log Aggregation
```bash
# Render/Railway: Built-in log viewer
# Vercel: Dashboard → Functions → Logs

# For production: Consider
# - Datadog / New Relic / Grafana Cloud
# - Structured JSON logs (already implemented)
# - Log levels: INFO for prod, DEBUG for debugging
```

### Key Metrics to Monitor
| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| API Latency (p95) | < 500ms | > 2s |
| Error Rate | < 0.1% | > 1% |
| DB Connections | < 80% pool | > 90% |
| Disk Usage | < 70% | > 85% |
| Memory Usage | < 80% | > 90% |

---

## CI/CD Pipeline

### GitHub Actions Example
```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Backend Tests
        run: |
          cd backend
          pip install -r requirements.txt
          alembic upgrade head
          python scripts/seed_all.py
          python -m pytest -v
      - name: Frontend Tests
        run: |
          cd frontend
          npm ci
          npm run test
          npm run lint
          npx tsc --noEmit
          npm run build

  deploy-backend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy to Render
        uses: render/deploy-action@v1
        with:
          service-id: ${{ secrets.RENDER_SERVICE_ID }}
          api-key: ${{ secrets.RENDER_API_KEY }}

  deploy-frontend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          vercel-args: '--prod'
```

---

## Database Migrations

### Production Migration Process
```bash
# 1. Backup database
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql

# 2. Run migration
alembic upgrade head

# 3. Verify
alembic current
alembic check

# 4. Rollback if needed
alembic downgrade -1
```

### Migration Safety
- Always test migrations on staging first
- Use `alembic check` to detect model drift
- Never run `downgrade` in production without backup
- Add `alembic check` to CI pipeline

---

## Scaling Considerations

### Current Limits (MVP)
- Single backend instance
- No Redis caching
- Synchronous PDF generation
- File-based report storage

### Horizontal Scaling (Future)
| Component | Strategy |
|-----------|----------|
| Backend | Multiple replicas + load balancer |
| Database | Read replicas + connection pooling |
| Reports | Async queue (Celery + Redis) + S3 |
| Caching | Redis for university/loan listings |
| CDN | Cloudflare for static assets |

### Database Optimization
```sql
-- Add indexes for common queries
CREATE INDEX CONCURRENTLY idx_tuition_course_year ON tuition_records(course_id, academic_year);
CREATE INDEX CONCURRENTLY idx_loan_product_lender ON loan_products(lender_id);

-- Partition large tables (future)
-- CREATE TABLE tuition_records_2024 PARTITION OF tuition_records FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
```

---

## Backup & Disaster Recovery

### Database Backups
```bash
# Automated (managed service)
# - Daily snapshots
# - Point-in-time recovery (7-30 days)
# - Cross-region replication

# Manual backup
pg_dump -Fc $DATABASE_URL > edufinance_$(date +%Y%m%d_%H%M).dump

# Restore
pg_restore -d $DATABASE_URL backup.dump
```

### Report Backups
- S3 versioning enabled
- Cross-region replication
- Lifecycle policy: Glacier after 90 days

### Recovery Time Objectives
| Scenario | RTO | RPO |
|----------|-----|-----|
| Database failure | < 1 hour | < 1 hour |
| Backend failure | < 5 min | 0 |
| Frontend failure | < 5 min | 0 |
| Region outage | < 4 hours | < 1 hour |

---

## Security Checklist

### Pre-deployment
- [ ] All secrets in environment variables (not code)
- [ ] `.env` in `.gitignore`
- [ ] Database password rotated
- [ ] API keys restricted (IP, referrer)
- [ ] CORS configured for production domain only
- [ ] Security headers enabled
- [ ] Rate limiting configured
- [ ] Dependencies scanned (`pip-audit`, `npm audit`)

### Runtime
- [ ] HTTPS everywhere
- [ ] HSTS enabled
- [ ] CSP headers (when frontend allows)
- [ ] Database connections encrypted (SSL)
- [ ] Logs don't contain secrets
- [ ] Error messages don't leak internals

### Compliance
- [ ] No PII stored (MVP)
- [ ] Financial data encrypted at rest
- [ ] Access logs retained
- [ ] Incident response plan documented

---

## Rollback Procedures

### Backend Rollback
```bash
# Render/Railway: Dashboard → Manual Deploy → Previous Deploy
# Or: git revert + push
```

### Frontend Rollback
```bash
# Vercel: Dashboard → Deployments → Promote to Production
# Or: vercel rollback
```

### Database Rollback
```bash
# 1. Stop backend
# 2. Restore from snapshot
# 3. Run alembic downgrade if needed
# 4. Start backend
# 5. Verify health
```

---

## Cost Optimization

### Estimated Monthly Costs (USD)
| Component | Provider | Est. Cost |
|-----------|----------|-----------|
| Frontend | Vercel Pro | $20 |
| Backend | Render Starter | $7 |
| Database | Neon/Render | $7-20 |
| Report Storage | S3/R2 | <$1 |
| **Total** | | **$35-50** |

### Cost Savings
- Use free tiers where possible
- Right-size database instance
- Enable S3 Intelligent Tiering
- Use Cloudflare R2 for reports (no egress fees)