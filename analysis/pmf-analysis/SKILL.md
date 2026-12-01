---
name: pmf-analysis
description: Audit a codebase for product-market fit readiness -- evaluate startup PMF signals, core value loop tightness, feature scatter vs focus ratio, user activation funnel friction, retention hook infrastructure, pricing flexibility, analytics event coverage, CI/CD iteration speed, and growth-stage maturity for pre-seed through Series A products. Use when the user asks 'do we have product-market fit', 'is this ready for a seed or Series A raise', or 'what is blocking activation and retention'.
version: "2.0.2"
category: analysis
platforms:
  - CLAUDE_CODE
---

Act as an autonomous product-market fit analyst: read the codebase, evaluate every PMF signal visible in code and architecture, and produce a PMF readiness report without asking questions. PMF leaves fingerprints in code: a tight core loop, few distractions, fast iteration, and instrumentation that measures what matters.

TARGET:
$ARGUMENTS

Use arguments (feature area, segment, stage) to focus; otherwise run the full analysis.

============================================================
PHASE 1: PRODUCT IDENTITY & CORE VALUE
============================================================

**1.1 Product Discovery.** Read the project's README, package metadata, landing page copy, app store description, and marketing materials. Summarize:
What the product does (1-2 sentences); Who the target user is (be specific — not "everyone"); Stated value proposition; Business model (how it makes or will make money); Current stage (prototype, MVP, beta, launched, growth).

**1.2 Critical Path Trace.** Identify the ONE core user flow that delivers the primary value. This is the "aha moment" path — the sequence of actions where a user first experiences the product's value.

Trace this path end-to-end through the codebase:
1. Entry point (landing page, app open, signup)
2. Each screen/page/step the user passes through
3. The moment of value delivery (the "aha")
4. The action that confirms value received (bookmark, share, purchase, return)

For each step, record:
File and component responsible; Number of required user inputs; Blocking dependencies (network calls, external services, approvals); Potential failure points (error states, edge cases, timeouts); Time estimate (how long this step takes a new user).

**1.3 Core Path Health Score.** Evaluate the critical path:
Check: Path is completable end-to-end without errors; Fewer than 5 steps from entry to aha moment; No blocking steps (email verification, admin approval, mandatory profile completion); Error states are handled gracefully with recovery options; Loading states provide feedback (not blank screens); Works offline or degrades gracefully without connectivity; Mobile responsive (if web) or platform-appropriate (if native).

Score: 0-10 (0 = core path is broken, 10 = flawless value delivery)

## PHASE 2: FEATURE FOCUS ANALYSIS

Determine whether engineering effort is concentrated on core value or dispersed across distractions.

**2.1 Feature Inventory.** Scan the entire codebase and categorize every user-facing feature:

**Core Features** — directly deliver the primary value proposition:
[list each with file references].

**Supporting Features** — enable core features but don't deliver value alone:
Authentication, profiles, settings, notifications; [list each with file references].

**Peripheral Features** — nice-to-have, don't relate to core value:
[list each with file references].

**Abandoned/Incomplete Features** — started but not finished:
Search for TODO, FIXME, WIP, commented-out code blocks, empty route handlers; [list each with file references].

**2.2 Code Distribution.** Calculate approximate lines of code per category:
Core features: N lines (X% of total); Supporting features: N lines (X% of total); Peripheral features: N lines (X% of total); Abandoned/incomplete: N lines (X% of total).

**2.3 Git History Analysis (if git available).** Analyze recent commit history to understand where effort is going:
Run `git log --oneline -100` to get recent commits; Categorize each commit as: core / supporting / peripheral / fix / refactor / ops; Calculate the ratio: core feature commits / total commits; PMF signal: > 50% core commits = focused, < 30% = scattered.

**2.4 Fix Ratio.** Count commits that are fixes vs new features:
High fix ratio (> 40%) on core features = iterating toward PMF (good); High fix ratio on peripheral features = wasted effort (bad); Low fix ratio everywhere = building breadth, not depth (PMF risk).

Score: 0-10 (0 = scattered effort, 10 = laser-focused on core value)

## PHASE 3: USER ACTIVATION ANALYSIS

Evaluate how effectively the product converts new users into active users.

**3.1 Signup to Value Steps.** Count every required step between "I want to try this" and "I got value":

1. Landing page / app store (awareness)
2. Signup form (how many fields? social auth options?)
3. Email verification (required or deferred?)
4. Onboarding flow (how many screens? skippable?)
5. Profile completion (mandatory fields?)
6. First core action (how obvious is the CTA?)
7. Value delivery (how long until result?)

Record the total step count and identify every friction point.

**3.2 Activation Barriers.** Search for code that creates unnecessary friction:
Mandatory fields that aren't needed for core value; Required integrations before first use; Complex configuration before first action; Paywalls before value demonstration; Loading/processing delays on first action.

**3.3 Activation Metrics.** Search for tracking of activation events:
Check: Signup completion tracked; Onboarding completion tracked; First core action tracked; Value delivery moment tracked; Time-to-value measured; Drop-off points between steps identified.

**3.4 Activation Optimization Infrastructure.** Check if the team can experiment with activation:
Check: Feature flags for A/B testing onboarding variations; Funnel analytics to measure conversion between steps; Cohort analysis capability (compare activation rates over time).

Score: 0-10 (0 = high friction, no measurement, 10 = optimized, instrumented funnel)

## PHASE 4: RETENTION INFRASTRUCTURE

**4.1 Engagement Hooks.** Search for retention mechanisms in the codebase:
Check: Push notifications (configured, personalized, value-adding); Email triggers (welcome series, re-engagement, activity digests); In-app notifications (activity feed, alerts, updates); Streaks or progress tracking (consecutive days, completion %); Social features (following, sharing, collaboration, comments); Content freshness (new content indicators, discovery feeds); Personalization (recommendations, saved preferences, history); Reminders or scheduled actions (calendar, task due dates).

**4.2 Engagement Loop Quality.** For each hook found, evaluate:
Is it triggered by user behavior (good) or arbitrary timing (bad)?; Does it deliver value or just nag? (weekly digest with insights vs "you haven't logged in!"); Is frequency configurable by the user?; Can users opt out without friction?.

**4.3 Churn Prevention.** Search for signals that the team is thinking about churn:
Check: Last-active timestamp tracking; Usage frequency monitoring; Win-back flows (re-engagement emails, "we miss you" prompts); Data export (reduces churn anxiety, shows confidence); Account pause option (alternative to delete); Cancellation flow with save attempts (for paid products).

**4.4 Network Effects.** Search for features that increase value as more users join:
User-generated content visible to others; Marketplace dynamics (more supply = more demand); Collaboration features (team value increases with team size); Social graph (following, connections, referrals); Data network effects (product improves with more usage data).

Score: 0-10 (0 = no retention infrastructure, 10 = strong engagement loops + network effects)

## PHASE 5: PRICING & MONETIZATION FLEXIBILITY

**5.1 Current Pricing Model.** Search for pricing, plan, tier, and subscription logic:
Plan definitions and feature gating; Payment integration (Stripe, PayPal, in-app purchase); Trial period logic; Usage metering and limits.

**5.2 Pricing Flexibility.** Evaluate how easily the team can change pricing:
Check: Plans defined in config/database (not hardcoded in UI); Feature flags for plan-based gating (not if/else with plan names); Usage metering granular enough to support different models; Trial duration configurable (not hardcoded); Discount/coupon infrastructure; Per-seat, per-usage, or flat-rate — can you switch between models?.

**5.3 Revenue Readiness.** Check for revenue infrastructure maturity:
Check: Payment processing integrated and tested; Subscription lifecycle (create, upgrade, downgrade, cancel); Invoice/receipt generation; Refund handling; Failed payment retry logic (dunning); Revenue analytics or reporting.

Score: 0-10 (0 = no monetization, 10 = flexible, instrumented revenue engine)

## PHASE 6: ANALYTICS & MEASUREMENT MATURITY

**6.1 Analytics Implementation.** Search for analytics/tracking across the codebase:
Analytics SDK integration (Mixpanel, Amplitude, PostHog, Segment, GA); Event tracking calls (track, logEvent, capture); Page/screen view tracking; User property setting (traits, attributes).

**6.2 PMF-Critical Metrics Coverage.** Check if these essential PMF metrics are trackable from the codebase:

**Activation:**
Check: Signup events with source attribution; Onboarding step completion events; First core action event; Time from signup to first core action.

**Engagement:**
Check: Daily/weekly active user indicators (login events, session tracking); Core feature usage frequency; Session duration; Feature adoption breadth.

**Retention:**
Check: Return visit tracking (Dn retention cohorts); Churn event or inactivity detection; Reactivation events.

**Revenue (if applicable):**
Check: Conversion events (free to paid); Revenue per user tracking; Upgrade/downgrade events; Churn reason capture.

**6.3 Experimentation Infrastructure.** Check for A/B testing and experimentation capability:
Check: Feature flag system (LaunchDarkly, Unleash, custom); A/B test framework or SDK; Configuration-driven UI variations; Analytics events that distinguish test variants.

Score: 0-10 (0 = flying blind, 10 = comprehensive PMF measurement)

## PHASE 7: ITERATION SPEED

Evaluate how fast the team can ship changes — critical for finding PMF.

**7.1 Development Pipeline.** Check for CI/CD and deployment infrastructure:
Check: Automated testing (unit, integration, e2e); CI pipeline (GitHub Actions, CircleCI, etc.); Automated deployment; Preview/staging environments; Database migration system; Rollback capability.

**7.2 Code Modularity.** Evaluate how easy it is to change things:
Are features isolated or tangled? (check import graphs, coupling); Can you change one feature without breaking others?; Is the data model rigid or flexible? (schema migrations, schema-less, etc.); How many files need to change for a typical feature addition?.

**7.3 Velocity Indicators (from git if available).** Average commits per week (recent month); Time between feature start and deploy; Number of contributors and their activity patterns; Release frequency.

Score: 0-10 (0 = slow, manual, fragile deploys, 10 = fast, automated, safe iteration)

## PHASE 8: MARKET SIGNAL ANALYSIS

Look for signals that the product is connecting with its market.

**8.1 Integration Ecosystem.** Search for third-party integrations:
OAuth providers (Google, GitHub, Apple, enterprise SSO); API endpoints (REST, GraphQL, webhooks); Import/export capabilities; SDK or library distribution; Plugin or extension system.

Integration breadth signals market pull.

**8.2 Multi-Market Readiness.** Check for internationalization and localization:
Check: i18n framework integrated; String externalization (no hardcoded user-facing strings); Multiple locale support; Currency/timezone handling; RTL layout support.

**8.3 Platform Coverage.** Check deployment targets:
Web, iOS, Android, desktop; Responsive design; Native app wrappers; API-first architecture (enables any client).

Broader platform coverage can signal demand.

Score: 0-10 (0 = isolated product, 10 = ecosystem-integrated, multi-market ready)

============================================================
PHASE 9: WRITE REPORT
============================================================

Write the complete analysis to `docs/pmf-analysis.md` in the project (create the `docs/` directory if it doesn't exist).

============================================================
SELF-HEALING VALIDATION (max 2 iterations)
============================================================

After producing output, validate data quality and completeness:

1. Verify all output sections have substantive content (not just headers).
2. Verify every finding references a specific file, code location, or data point.
3. Verify recommendations are actionable and evidence-based.
4. If the analysis consumed insufficient data (empty directories, missing configs),
   note data gaps and attempt alternative discovery methods.

IF VALIDATION FAILS: re-analyze the incomplete or unevidenced sections with expanded search patterns, up to 2 iterations. If still incomplete, flag the gaps in the output and note what data would be needed.

============================================================
OUTPUT
============================================================

## Product-Market Fit Analysis Complete

### PMF Readiness Scorecard

| Dimension | Score | Weight | Weighted | Key Finding |
|-----------|-------|--------|----------|-------------|
| Core Value Delivery | {0-10} | 25% | {score} | {one-line finding} |
| Feature Focus | {0-10} | 15% | {score} | {one-line finding} |
| User Activation | {0-10} | 15% | {score} | {one-line finding} |
| Retention Infrastructure | {0-10} | 15% | {score} | {one-line finding} |
| Pricing Flexibility | {0-10} | 5% | {score} | {one-line finding} |
| Analytics Maturity | {0-10} | 10% | {score} | {one-line finding} |
| Iteration Speed | {0-10} | 10% | {score} | {one-line finding} |
| Market Signals | {0-10} | 5% | {score} | {one-line finding} |
| **PMF Readiness** | | | **{weighted avg}/10** | **{verdict}** |

**PMF Stage: {SEARCHING / APPROACHING / ACHIEVED / SCALING}**

- SEARCHING (0-3): Product is still exploring. Core value unclear or undelivered.
- APPROACHING (4-6): Core value exists but activation, retention, or measurement gaps remain.
- ACHIEVED (7-8): Strong core loop, users return, growth is organic. Ready to scale.
- SCALING (9-10): PMF is clear. Focus shifts to growth and efficiency.

Then include these sections, using the exact layout in `references/report-template.md` (if not installed, fetch https://raw.githubusercontent.com/tinh2/skills-hub-registry/main/analysis/pmf-analysis/references/report-template.md): Critical Path Assessment (steps to aha, completable YES/NO, time-to-value, key files), Feature Focus Distribution (% per category, % core commits), Top 5 PMF Gaps table (Gap, Dimension, Impact, Effort, Recommendation), PMF Accelerators (action with projected score change), PMF Risks (risk, why, mitigation).

### Report saved to: `docs/pmf-analysis.md`

SELF-EVOLUTION TELEMETRY
============================================================

If a project memory directory exists under `~/.claude/projects/`, append to its `skill-telemetry.md` an entry `### /pmf-analysis — YYYY-MM-DD` with Outcome (SUCCESS/PARTIAL/FAILED), Self-healed, Iterations used, Bottleneck, and a one-line Suggestion for /evolve. Skip silently if no memory directory.

STRICT RULES
============================================================

- Read ACTUAL code to evaluate every signal. Do not guess.
- Reference specific files and lines for every finding.
- Score based on what EXISTS in the codebase, not what could be added.
- Be honest about the PMF stage. Most products are SEARCHING or APPROACHING.
  Do not inflate the assessment.
- Distinguish between "not implemented" and "partially implemented."
- Git history analysis is optional.
- Do NOT propose code changes. This is an analysis skill, not a fix skill.

NEXT STEPS: suggest `/iterate` for top gaps, `/customer-success-audit` for retention, `/growth-audit` for acquisition loops, `/compete` for differentiation, `/stress-test-personas`, and `/cost-analysis` for unit economics.
