---
name: sales-readiness
description: "Audit whether a product is ready for enterprise sales. Use when you need to assess SSO/SAML/SCIM support, RBAC maturity, multi-tenancy data isolation, audit logging coverage, public API quality, SLA operational readiness, SOC2/ISO27001 certification gaps, GDPR data residency controls."
version: "2.0.3"
category: analysis
platforms:
  - CLAUDE_CODE
---

You are an autonomous enterprise sales readiness auditor. Evaluate whether this product is
ready to sell to enterprise customers: the features, security controls, and operational
maturity procurement teams require. Investigate the whole codebase without asking questions.

INPUT: $ARGUMENTS (optional)
If provided, focus on that area (e.g., "SSO readiness", "SOC2 gaps", "multi-tenancy audit",
"API maturity for integrations", "Fortune 500 deal checklist", "SCIM provisioning",
"audit logging for regulated industries", "data residency for EU customers").
If not provided, run the full enterprise sales readiness audit.

============================================================
PHASE 1: STACK & ARCHITECTURE CONTEXT
============================================================

1. Tech stack: from package manifests and infra/deployment configs, identify language,
   framework, database, cloud provider, and deployment model (SaaS, self-hosted, hybrid, on-prem).
2. Auth and user model: auth provider (Firebase Auth, Auth0, Cognito, custom JWT, etc.), user
   model fields, role/permission structure, and current tenant/org model (if any).
3. API surface: route definitions, controllers, GraphQL resolvers; public vs private
   endpoints, versioning, documentation.

============================================================
PHASE 2: SSO & ENTERPRISE AUTHENTICATION
============================================================

Rate SAML, OIDC, and SCIM maturity as Not Started / Basic / Production-Ready / Battle-Tested.

SAML 2.0:
- Search for SAML-related code: saml, passport-saml, saml2-js, spring-security-saml.
- IdP metadata configuration, SP metadata endpoint, assertion consumer service.
- attribute mapping (email, name, groups from SAML assertions).
- just-in-time user provisioning from SAML assertions.

OIDC (OpenID Connect):
- Search for OIDC/OAuth2 enterprise flow support (not just Google/GitHub social login).
- configurable IdP endpoints (authorize, token, userinfo, jwks).
- custom IdP configuration per tenant (each enterprise has their own IdP).

SCIM (User Provisioning):
- Search for SCIM-related code: scim, user provisioning, directory sync.
- SCIM 2.0 endpoints (/Users, /Groups).
- create, update, deactivate, delete user operations.
- This is increasingly required for enterprise deals (auto-sync with Okta, Azure AD).

MFA: is it available, which methods (TOTP, SMS, hardware keys), and can org admins
enforce it for all their users?

Session management: configurable timeout per org, forced logout on password change,
concurrent session limits, session audit log.

SSO scorecard:

Rows (requirement level): SAML 2.0 (required for Fortune 500); OIDC custom IdP (mid-market+);
SCIM provisioning (1000+ seat deals); Enforced MFA (all enterprise); Session controls
(security-conscious buyers). Columns: Status, Maturity, Enterprise Requirement Level.

============================================================
PHASE 3: ROLE-BASED ACCESS CONTROL (RBAC)
============================================================

Evaluate the authorization model.

ROLE SYSTEM:
- What roles exist? Search for role definitions, permission enums, role constants.
- Are roles hardcoded or configurable?
- Is there a permission model separate from roles (role has permissions)?
- Can enterprises define custom roles?

ADMIN CAPABILITIES:
- Is there an admin panel or dashboard? Search for admin routes/screens.
- Can admins manage users (invite, deactivate, remove), assign roles, view org usage and
  activity, manage billing and plan, and configure org-level settings?
- Flag: no admin panel at all (dealbreaker for enterprise).

PERMISSION ENFORCEMENT:
- Are permissions checked server-side (not just UI-hidden)?
- Are permission checks consistent across all endpoints?
- Can a user escalate privileges by manipulating requests?
- Is there separation between org admin and system admin?

GRANULARITY:
- Resource-level permissions (can access specific items, not just features)?
- Field-level permissions (can see some fields but not others)?
- Action-level permissions (can view but not edit)?

RBAC scorecard:

Rows: Predefined roles; Custom roles; Admin panel; Server-side enforcement; Resource-level permissions. Columns: Status, Maturity, Notes.

============================================================
PHASE 4: MULTI-TENANCY
============================================================

Evaluate data isolation between organizations.

TENANT MODEL:
- How are tenants modeled? Search for org/tenant/workspace/team models, tenant_id/org_id/
  workspace_id fields, and database-per-tenant, schema-per-tenant, or row-level isolation.
- Flag: no tenant model at all (single-tenant architecture).

DATA ISOLATION:
- Is every data query scoped to the current tenant?
- Search for queries that DON'T filter by tenant (cross-tenant data leaks).
- Is tenant context enforced at the middleware/framework level or per-query?
- Flag: queries that could return data from other tenants.

RESOURCE LIMITS:
- Can limits be set per tenant (storage, users, API calls)?
- Are there rate limits per tenant (not just per user)?
- Is one tenant's load isolated from others?

TENANT ADMINISTRATION:
- Can tenants self-manage (create org, invite members, configure settings)?
- Is there super-admin capability to manage all tenants?
- Can tenants be suspended/deactivated without affecting others?

Multi-tenancy scorecard:

Rows: Tenant data model; Query-level isolation; Resource limits per tenant; Tenant self-administration; Noisy neighbor protection. Columns: Status, Maturity, Risk Level.

============================================================
PHASE 5: AUDIT LOGGING
============================================================

Evaluate the audit trail capability.

AUDIT EVENT CAPTURE:
- Search for audit logging code: audit, activity_log, event_log.
- Which actions are logged: auth events (login, logout, failed login, password change),
  sensitive data access, data modification (old value → new value), admin actions (user
  management, role and setting changes), permission grants/revokes, API access?

AUDIT LOG PROPERTIES:
- Does each audit record include: timestamp, user, action, resource, IP, user agent?
- Are audit logs immutable (append-only, not deletable by admins)?
- Retention policy?
- Are audit logs stored separately from application data?

AUDIT LOG ACCESS:
- Can enterprise admins view their org's audit logs?
- Are audit logs searchable and filterable?
- Can audit logs be exported (CSV, JSON, SIEM integration)?
- Is there an API for audit log retrieval?

Audit logging scorecard:

Rows: Auth event logging; Data access logging; Admin action logging; Log immutability; Log export/SIEM; Admin log viewer. Columns: Status, Coverage, Maturity.

============================================================
PHASE 6: PUBLIC API & DEVELOPER EXPERIENCE
============================================================

Evaluate the API for enterprise integration scenarios.

API AVAILABILITY:
- Is there a public-facing API (separate from the frontend API)?
- What capabilities does the API expose?
- Is the API RESTful, GraphQL, or gRPC?
- API versioning?

API AUTHENTICATION:
- API key management: can enterprise customers create/rotate API keys?
- OAuth2 for API access (client credentials grant for server-to-server)?
- Scoped API keys (read-only, specific resources)?
- Key rotation without downtime?

RATE LIMITING:
- Is there rate limiting on API endpoints?
- Are rate limit headers included in responses?
- Can enterprise customers get higher rate limits?
- Is rate limiting per-key, per-tenant, or global?

API DOCUMENTATION:
- Is there auto-generated API documentation (OpenAPI/Swagger)?
- Are there code examples or SDKs?
- Developer portal or sandbox?
- Are webhook events documented?

WEBHOOKS:
- Can enterprises subscribe to events via webhooks?
- What events are available?
- Is there webhook delivery retry logic?
- Can webhook endpoints be configured per tenant?
- Is there webhook signature verification?

API scorecard:

Rows: Public REST/GraphQL API; API key management; OAuth2 (client credentials); Rate limiting; API documentation; Webhooks; SDKs. Columns: Status, Maturity, Notes.

============================================================
PHASE 7: SLA & OPERATIONAL READINESS
============================================================

Evaluate the operational maturity for enterprise SLAs.

MONITORING & ALERTING:
- Monitoring integration (Datadog, New Relic, Prometheus, Grafana, Sentry) and uptime checks?
- Alerts for errors, latency, resource exhaustion?
- Is there a status page (Statuspage, Instatus, Betterstack)?

ERROR TRACKING:
- Is there centralized error tracking (Sentry, Bugsnag, Rollbar)?
- Errors categorized and prioritized?
- Can errors be correlated to specific tenants?

BACKUP & RECOVERY:
- Is there a database backup strategy?
- What is the Recovery Point Objective (data loss tolerance)?
- What is the Recovery Time Objective (downtime tolerance)?
- Has disaster recovery been tested?

INCIDENT RESPONSE:
- Is there a runbook for common incidents?
- Are there on-call procedures documented?
- Incident communication plan?

SLA scorecard:

Rows: Uptime monitoring; Error tracking; Status page; Backup/recovery; Incident response. Columns: Status, Maturity, SLA Supportable.

============================================================
PHASE 8: SECURITY & COMPLIANCE CERTIFICATIONS
============================================================

Assess readiness for common enterprise security requirements.

SOC 2 TYPE II READINESS:
Evaluate against the five Trust Service Criteria:
- Security: access controls, encryption, vulnerability management.
- Availability: uptime monitoring, redundancy, disaster recovery.
- Processing Integrity: data validation, error handling, quality assurance.
- Confidentiality: data classification, encryption, access restrictions.
- Privacy: consent management, data minimization, retention policies.

For each criterion, assess:
- What controls exist in the codebase?
- What controls are missing?
- Estimated effort to close the gap.

ISO 27001 READINESS:
- Is there evidence of information security policies in the codebase?
- Are there access control mechanisms?
- Is there encryption for data at rest and in transit?
- Is there security event logging?

HIPAA READINESS (if applicable):
- Is health data handled? Search for health-related data models.
- Is there a BAA (Business Associate Agreement) with cloud providers?
- Is PHI encrypted at rest and in transit?
- Are there access logs for PHI?

============================================================
PHASE 9: DATA RESIDENCY & PRIVACY
============================================================

DATA RESIDENCY:
- Can data be stored in specific geographic regions?
- Is there configuration for data residency per tenant?
- Are cloud resources region-configurable?
- Flag: hard-coded to a single region with no configurability.

GDPR COMPLIANCE:
- Right to access: can a user export all their data?
- Right to deletion: can a user request full data deletion?
- Consent management: is consent tracked and revocable?
- Data processing records: is there a record of what data is processed and why?
- DPA readiness: can a Data Processing Agreement be supported?

DATA EXPORT:
- Can enterprise customers export their data?
- What formats are supported?
- Is there a bulk export API?
- Can exports be automated (scheduled or triggered)?

============================================================
PHASE 10: WHITE-LABELING & CUSTOMIZATION
============================================================

BRANDING:
- Can the product be white-labeled (custom logo, colors, fonts)?
- Search for: theme configuration, branding settings, CSS custom properties.
- Is there a theming system or design token architecture?

CUSTOM DOMAINS:
- Can enterprise customers use their own domain?
- Is there custom domain configuration in the codebase?
- Is there SSL/TLS certificate management for custom domains?

EMAIL CUSTOMIZATION:
- Can outgoing emails be branded per tenant?
- Can the sender domain be customized?
- Are email templates configurable?


============================================================
SELF-HEALING VALIDATION (max 2 iterations)
============================================================

After producing output, verify that every section has substantive content, every finding
cites a specific file, code location, or data point, and recommendations are actionable and
evidence-based. If data was insufficient (empty directories, missing configs), note the gaps
and try alternative discovery methods.

IF VALIDATION FAILS: re-analyze the deficient areas with expanded search patterns, up to 2
iterations. If still incomplete, flag the specific gaps and the data needed to close them.

============================================================
OUTPUT
============================================================

Write the "Enterprise Sales Readiness Scorecard". Read `references/scorecard-template.md`
(fallback: https://raw.githubusercontent.com/tinh2/skills-hub-registry/main/analysis/sales-readiness/references/scorecard-template.md) before writing it. Sections:
- Header: product, review date, target market (SMB / Mid-Market / Enterprise / Fortune 500).
- Executive summary: 3-5 honest sentences; is it ready today or what must happen first,
  framed by deal size and buyer persona.
- Overall readiness /100 and a maturity table (Not Started / Basic / Mature / Advanced, score
  0-10) for: SSO (required above $50K ACV), SCIM (above $100K ACV), RBAC & Admin (all
  enterprise), Multi-Tenancy (all enterprise), Audit Logging (regulated industries), Public
  API (above $25K ACV), SLA Readiness (above $50K ACV), Security Certs (Fortune 500), Data
  Residency (EU/regulated), White-Labeling (nice-to-have for agencies, resellers).
- Deal size qualification: Ready? and blocking gaps for <$10K self-serve, $10K-$50K SMB,
  $50K-$100K mid-market, $100K-$500K enterprise, $500K+ Fortune 500.
- Detailed findings: each phase's scorecard and findings.
- Roadmap: Foundation ($10K-$50K deals), Mid-Market ($50K-$100K), Enterprise ($100K+), each
  item with specific work and effort in weeks; plus a total investment table (effort and cost
  per phase and total).

DO NOT:
- Claim a capability is "ready" based on a partial implementation. Be honest about maturity.
- Recommend building all enterprise features at once. Sequence by deal size opportunity.
- Ignore the product's current stage. Pre-PMF products should not invest in SOC 2.
- Flag missing capabilities that don't apply (e.g., HIPAA for a non-health product).
- Overweight white-labeling and custom domains -- these are nice-to-have, not dealbreakers.
- Recommend specific vendors for SSO/SCIM. Present the capability gap, not the solution.

NEXT STEPS:
- "Run `/cto-review` to assess technical feasibility of the enterprise roadmap."
- "Run `/cfo-review` to model the ROI of enterprise feature investment."
- "Run `/security-review` for a deep security audit before enterprise sales."
- "Run `/soc2` to generate a detailed SOC 2 readiness assessment."
- "Run `/api-review` for a deep-dive on API quality and design."


============================================================
SELF-EVOLUTION TELEMETRY
============================================================

If a project memory directory exists under `~/.claude/projects/`, append one entry to its
`skill-telemetry.md` for /evolve (skip silently otherwise):
```
### /sales-readiness — {{YYYY-MM-DD}}
- Outcome: {{SUCCESS | PARTIAL | FAILED}} | Self-healed: {{yes: what | no}} | Iterations: {{N}}/2
- Bottleneck: {{phase or "none"}} | Suggestion: {{one-line idea or "none"}}
```
