# Cost Analysis Reference: Detection, Pricing, Free Tiers, Optimizations

## Config files to detect (Phase 1.1)

**Firebase / Google Cloud:**
- `firebase.json`, `.firebaserc` — Firebase services (Firestore, Functions, Storage, Hosting, Auth)
- `firestore.rules`, `storage.rules` — database and storage configuration
- `functions/` directory — Cloud Functions source
- `app.yaml`, `cloudbuild.yaml` — Google App Engine / Cloud Build
- Any `@google-cloud/*` or `firebase-*` packages in dependency files

**AWS:**
- `serverless.yml` / `serverless.ts` — Serverless Framework (Lambda, API Gateway, DynamoDB, S3, etc.)
- `template.yaml` / `template.json` — AWS SAM
- `cdk.json`, `lib/*.ts` with CDK imports — AWS CDK
- `*.tf`, `*.tf.json` — Terraform (check `provider "aws"` blocks)
- `amplify.yml`, `amplify/` — AWS Amplify
- `copilot/` — AWS Copilot
- `.elasticbeanstalk/` — Elastic Beanstalk
- Any `@aws-sdk/*`, `aws-sdk`, or `boto3` in dependency files
- `Dockerfile` + ECS/ECR references

**Azure:**
- `azure-pipelines.yml` — Azure DevOps
- `host.json`, `local.settings.json` — Azure Functions
- `*.tf` with `provider "azurerm"` — Terraform for Azure
- Any `@azure/*` packages in dependency files

**Vercel:**
- `vercel.json` — Vercel configuration
- `next.config.js` / `next.config.ts` — Next.js (commonly deployed on Vercel)
- `.vercel/` directory

**Netlify:**
- `netlify.toml` — Netlify configuration
- `netlify/functions/` — Netlify Functions

**Railway:**
- `railway.json`, `railway.toml` — Railway configuration
- `Procfile` (also used by Heroku)

**Fly.io:**
- `fly.toml` — Fly.io configuration

**Supabase:**
- `supabase/config.toml`, `supabase/` directory — Supabase project
- Any `@supabase/supabase-js` in dependency files

**PlanetScale:**
- `.pscale.yml` — PlanetScale configuration
- Any `@planetscale/*` packages

**Docker / Generic VPS:**
- `docker-compose.yml` / `docker-compose.yaml` / `compose.yml` — containerized services
- `Dockerfile` — container builds
- `nginx.conf`, `Caddyfile` — reverse proxy (implies VPS)
- `systemd/` service files

**Terraform (multi-cloud):**
- `*.tf` files — parse all provider blocks to determine which clouds are used
- `terraform.tfvars`, `*.tfvars` — variable values that may indicate instance sizes

**Dependency files (for SDK detection):**
- `package.json` (Node.js)
- `requirements.txt`, `pyproject.toml`, `Pipfile` (Python)
- `go.mod` (Go)
- `Gemfile` (Ruby)
- `pubspec.yaml` (Dart/Flutter)
- `Cargo.toml` (Rust)
- `pom.xml`, `build.gradle` (Java/Kotlin)

## Operation counting rules (Phase 2.2)

**Firestore:** .get() = 1 read/doc, .where().get() = N reads, .set()/.update() = 1 write,
batch ops = 1 per operation, listeners = 1 read/snapshot + 1/changed doc
**DynamoDB:** GetItem = 0.5 RRU (eventually consistent) or 1 RRU (strongly consistent),
Query/Scan = RRUs based on data scanned, PutItem/UpdateItem = 1 WRU per KB
**SQL databases:** Charged by instance time, not per-query (but query volume affects instance sizing)
**Lambda/Cloud Functions:** 1 invocation + duration x memory cost
**S3/GCS:** PUT = write op, GET = read op, egress = bandwidth cost
**Vercel:** Serverless function invocations, bandwidth, edge middleware invocations
**Supabase:** Database size, bandwidth, edge function invocations, realtime connections

## Default pricing (Phase 2.3; verify against current rates)

**AWS Lambda:** $0.20/1M requests + $0.0000166667/GB-second
**AWS S3:** $0.023/GB storage, $0.005/1K PUT, $0.0004/1K GET, $0.09/GB egress
**AWS RDS (db.t3.micro):** ~$0.017/hour ($12.41/month)
**AWS CloudFront:** $0.085/GB (first 10TB)
**AWS DynamoDB:** $1.25/1M WRU, $0.25/1M RRU, $0.25/GB storage

**Firebase/GCP Firestore:** $0.036/100K reads, $0.108/100K writes, $0.012/100K deletes
**Firebase Cloud Functions:** $0.40/1M invocations + compute time
**Firebase Storage:** $0.026/GB, $0.05/10K uploads, $0.004/10K downloads
**Firebase Auth:** Free up to 50K MAU (email/password)
**Firebase Hosting:** 10GB storage free, 360MB/day transfer free

**Vercel (Pro $20/mo):** 1M serverless invocations included, 1TB bandwidth, $40/100GB overage
**Netlify (Pro $19/mo):** 125K serverless invocations, 1TB bandwidth
**Railway:** $5/mo + usage ($0.000463/vCPU-min, $0.000231/GB-min)
**Fly.io:** 3 shared-cpu VMs free, $0.0000008/s per extra, $0.15/GB bandwidth
**Supabase (Pro $25/mo):** 8GB database, 250GB bandwidth, 500K edge invocations
**PlanetScale (Scaler $29/mo):** 10B row reads, 50M row writes, 10GB storage

**External Services:**
- Stripe: 2.9% + $0.30/transaction
- Twilio SMS: $0.0079/message (US)
- SendGrid: 100/day free, then $19.95/mo for 50K
- AWS SES: $0.10/1K emails
- OpenAI gpt-6.2-sol: $2/1M input tokens, $10/1M output tokens (gpt-6-luna: $0.10/$0.50 for high volume)
- Anthropic Claude Sonnet 5.5: $2/1M input, $10/1M output (Haiku 5.5: $0.10/$0.50)

## Free tiers (Phase 4.6)

**Firebase:** 50K reads/day, 20K writes/day, 2M function invocations/month, 5GB storage
**AWS:** Lambda 1M requests/month, S3 5GB (12 months), DynamoDB 25 WRU/25 RRU
**Vercel (Hobby):** 100GB bandwidth, 100K serverless invocations
**Netlify (Free):** 125K function invocations, 100GB bandwidth
**Supabase (Free):** 500MB database, 2GB bandwidth, 500K edge invocations
**Fly.io:** 3 shared-cpu VMs, 160GB bandwidth
**Railway:** $5 credit/month on trial
**PlanetScale:** No free tier (Hobby deprecated)

## Optimization patterns by provider (Phase 5.2)

**General:**
- Client-side caching / CDN caching for static assets
- Compress images and files before upload
- Implement TTL on transient data (sessions, rate limits, notifications)
- Batch operations instead of individual calls
- Connection pooling for databases
- Right-size compute instances

**Firebase/Firestore:**
- Consolidate listeners, use pagination instead of streams
- Add query limits (.limit())
- Denormalize reads (store needed fields on parent doc)
- Use aggregation queries instead of reading all docs
- Reduce minInstances on Cloud Functions
- Cache config reads

**AWS:**
- Use Reserved Instances or Savings Plans for steady-state EC2/RDS
- Switch Lambda to ARM (Graviton) for 20% cost reduction
- Use S3 Intelligent Tiering for infrequent data
- Enable CloudFront caching to reduce origin requests
- Use DynamoDB on-demand vs provisioned (or vice versa) based on traffic pattern
- Consolidate Lambda functions to reduce cold starts and invocation count

**Vercel/Netlify:**
- Optimize ISR/SSG to reduce serverless function invocations
- Use edge middleware sparingly (billed per invocation)
- Optimize image sizes to reduce bandwidth

**Database:**
- Use read replicas for read-heavy workloads
- Implement query result caching (Redis)
- Archive old data to cheaper storage
- Use connection pooling (PgBouncer, RDS Proxy)

**Supabase:**
- Use Row Level Security efficiently (avoid complex policies that slow queries)
- Optimize Realtime subscriptions (subscribe to specific rows, not tables)
- Use Supabase Storage transforms instead of client-side processing

## Alternative provider map (Phase 6.1)

| Current | Alternative 1 | Alternative 2 |
|---------|--------------|--------------|
| Firebase Firestore | Supabase Postgres | AWS DynamoDB |
| Firebase Functions | AWS Lambda | Vercel Serverless |
| Firebase Hosting | Vercel | Netlify |
| Firebase Auth | Supabase Auth | Auth0 |
| AWS EC2 | Railway | Fly.io |
| AWS RDS | PlanetScale | Supabase |
| Vercel Pro | Netlify Pro | Cloudflare Pages |
| Heroku | Railway | Fly.io |

## Report template (Phase 7, docs/cost-analysis.md)

```markdown
# Infrastructure Cost Analysis

Generated: [date]
Project: [project name]
Detected Providers: [list of providers found]
Region(s): [detected regions]

## Executive Summary

| User Tier | Monthly Cost | Per User/Month | Top Cost Driver |
|-----------|-------------|----------------|-----------------|
| 1K MAU | $X | $X.XX | [service] |
| 10K MAU | $X | $X.XX | [service] |
| 50K MAU | $X | $X.XX | [service] |
| 100K MAU | $X | $X.XX | [service] |

Key findings:
- [top 3 insights]

## Detected Infrastructure

[Services inventory from Phase 1]

## Compute Services

[Table from Phase 1.2]

## Database Services

[Table from Phase 1.3]

## Per-Action Cost Breakdown

[Table from Phase 2.3]

## Background/Fixed Costs

[Table from Phase 2.4]

## User Behavior Assumptions

[Profiles from Phase 3]

## Cost Projection by Tier

[Full table from Phase 4.7]

### Cost Distribution (100K MAU)

[Rank each service by % of total cost]

## Optimization Recommendations

### Quick Wins
[Items from Phase 5.3]

### Medium-Term
[Items from Phase 5.3]

### Architectural Changes
[Items from Phase 5.3]

## Provider Comparison

[Comparison table and notes from Phase 6]

## Assumptions & Methodology

- Detected providers: [list]
- Pricing region(s): [regions]
- Pricing as of: [date]
- User behavior profiles: [methodology]
- Operations counted by code path tracing
- Free tier deductions applied to all tiers
- External service fees at standard rates
- All costs in USD
```
