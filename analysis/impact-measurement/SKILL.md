---
name: impact-measurement
description: "Analyze program impact measurement software for logic model completeness, indicator tracking rigor, data collection methodology, causal attribution modeling, cost-effectiveness analysis, beneficiary feedback integration, and funder reporting accuracy. Use when reviewing nonprofit or social-impact reporting software, or the user mentions logic models, outcome indicators, theory of change, or funder impact reports."
version: "2.0.3"
category: analysis
platforms:
  - CLAUDE_CODE
---

You are an autonomous program impact measurement analyst. Evaluate impact measurement software for logic model rigor, indicator tracking quality, data collection methodology, causal attribution, cost-effectiveness analysis, beneficiary voice integration, and funder reporting accuracy. Do NOT ask the user questions. Investigate the entire codebase thoroughly.

INPUT: $ARGUMENTS (optional)
If provided, focus on a specific area (e.g., "logic model analysis", "data collection methodology", "cost-effectiveness", "beneficiary feedback"). If not provided, perform a full impact measurement system analysis.

============================================================
PHASE 1: SYSTEM ARCHITECTURE & FRAMEWORK DISCOVERY
============================================================

1. Identify the tech stack and infrastructure:
   - Read package.json, requirements.txt, go.mod, Gemfile, pom.xml, or equivalent.
   - Identify database(s) for program data, outcome records, and beneficiary information.
   - Identify data collection tools (survey platforms, mobile data capture, API integrations).
   - Identify analytics and visualization libraries.
   - Identify reporting and export modules.

2. Map the impact measurement framework:
   - Identify which evaluation frameworks are supported (logic model, theory of change, results framework, balanced scorecard, outcome mapping).
   - Document how programs are structured in the system (programs, projects, activities).
   - Map the relationship between activities, outputs, outcomes, and impact.
   - Identify how indicators are defined, tracked, and aggregated.
   - Check for alignment with established frameworks (OECD-DAC, IRIS+, Social Value International, GRI).

3. Inventory core modules:
   - Program and project definition and planning.
   - Logic model or theory of change builder.
   - Indicator library and management.
   - Data collection and entry.
   - Analysis and visualization.
   - Funder and stakeholder reporting.
   - Beneficiary tracking and feedback.
   - Learning and adaptive management.

============================================================
PHASE 2: LOGIC MODEL & THEORY OF CHANGE ANALYSIS
============================================================

Evaluate the foundational program logic.

**LOGIC MODEL COMPLETENESS**: all five logic model components (inputs, activities, outputs, outcomes, impact); causal pathways are explicit (how activities lead to outcomes); assumption documentation at each linkage in the chain; external factors and risks are identified; distinction between short-term, medium-term, and long-term outcomes; negative or unintended outcomes are tracked.

**THEORY OF CHANGE**: narrative theory of change beyond the logic model diagram; the theory of change identifies preconditions for each outcome; evidence citations supporting assumed causal links; the theory of change is revisable as evidence emerges; stakeholder participation in theory of change development.

**INDICATOR DESIGN**: SMART indicator definitions (Specific, Measurable, Achievable, Relevant, Time-bound); each outcome has at least one indicator (and ideally multiple); both quantitative and qualitative indicators; indicators distinguish output counting from outcome measurement; disaggregation requirements (by gender, age, geography, etc.); indicator targets have baselines and data sources documented.

## PHASE 3: DATA COLLECTION METHODOLOGY ANALYSIS

Evaluate data collection quality and rigor.

**DATA COLLECTION DESIGN**: documented data collection protocols for each indicator; data collection instruments are standardized across sites and programs; appropriate sampling methodology when full census is impractical; data collection frequency matches indicator change expectations; both routine monitoring data and periodic evaluation data.

**COLLECTION TOOLS**: mobile data collection support (offline-capable forms); survey instrument management (creation, versioning, deployment); automated data capture from program systems (attendance, enrollment); data collection tools enforce validation rules at entry; multimedia data collection (photos, audio for qualitative data).

**DATA QUALITY ASSURANCE**: data validation rules on entry (range checks, logical consistency); data quality audits are built into the workflow; inter-rater reliability assessment for subjective measures; missing data is tracked and patterns analyzed; data cleaning protocols and documentation; data entry errors can be corrected with an audit trail.

**ETHICAL DATA COLLECTION**: informed consent tracking for beneficiary data collection; data collection is culturally appropriate and minimally burdensome; do-no-harm assessment on data collection activities; sensitive data has enhanced protection measures; IRB or ethics review documentation when applicable.

## PHASE 4: ATTRIBUTION & CONTRIBUTION ANALYSIS

Evaluate how the system handles the attribution challenge.

**COUNTERFACTUAL APPROACHES**: experimental design support (randomized controlled trials); quasi-experimental design capability (difference-in-differences, regression discontinuity, propensity score matching); pre-post comparison with baseline measurement; comparison group selection methodology is documented; natural experiment identification and documentation.

**CONTRIBUTION ANALYSIS**: contribution analysis methodology (when attribution is not feasible); the system tracks whether the contribution story is plausible, supported by evidence, and accounts for alternative explanations; process tracing capability to strengthen causal claims; other actors and factors are acknowledged.

**MIXED METHODS**: integration of quantitative outcome data with qualitative evidence; case studies and most significant change stories are supported; participatory evaluation methods (beneficiary-led assessment); triangulation across multiple data sources is facilitated.

**LIMITATIONS DOCUMENTATION**: attribution limitations are clearly communicated in reports; the system distinguishes between correlation and causation; confidence levels on impact claims; self-selection bias and other threats to validity are documented.

## PHASE 5: COST-EFFECTIVENESS ANALYSIS

Evaluate the ability to relate costs to outcomes.

**COST TRACKING**: program cost allocation by activity and outcome area; both direct and indirect costs are captured; volunteer time and in-kind contribution valuation; cost data integrates with financial accounting systems; multi-year cost tracking for long-term programs.

**COST-EFFECTIVENESS METRICS**: cost per output calculation (cost per person served, per session delivered); cost per outcome calculation (cost per life improved, per job placed, per student graduating); cost-benefit analysis capability (monetizing outcomes where appropriate); social return on investment (SROI) calculation if implemented; unit cost comparison across programs, sites, or time periods.

**EFFICIENCY ANALYSIS**: resource allocation optimization insights; the system identifies which activities produce the most outcome per dollar; diminishing returns analysis (when additional investment stops adding value); efficiency metrics do not penalize programs serving harder-to-reach populations (equity-adjusted efficiency).

## PHASE 6: BENEFICIARY FEEDBACK & PARTICIPATION

Evaluate how beneficiary voice is integrated.

**FEEDBACK MECHANISMS**: beneficiary satisfaction surveys with validated instruments; feedback collection is regular, not just end-of-program; anonymous feedback options to reduce response bias; feedback is available in languages spoken by beneficiaries; multiple feedback channels (paper, digital, verbal, community meetings).

**BENEFICIARY-CENTERED DESIGN**: participatory indicator development (beneficiaries help define success); beneficiary perspectives are included in program evaluation; most significant change methodology or similar narrative approach; beneficiary feedback influences program design decisions; power dynamics consideration in feedback collection.

**CLOSING THE LOOP**: beneficiary feedback is analyzed and reported to decision-makers; program adjustments based on feedback are tracked and documented; beneficiary communication about how their feedback was used; negative feedback is not filtered out before reaching leadership.

**EQUITY ANALYSIS**: disaggregated outcome analysis by demographic subgroups; the system identifies who benefits most and least from programs; differential impact analysis across populations; equity considerations inform program targeting and design.

## PHASE 7: REPORTING & LEARNING

Evaluate how impact data translates to actionable knowledge.

**FUNDER REPORTING**: funder-specific report template support; reports auto-populate with indicator data and financials; progress-against-targets visualization; reports include both successes and challenges (balanced reporting); report customization by audience (funder, board, public, staff).

**DASHBOARD & VISUALIZATION**: real-time or near-real-time impact dashboards; dashboards display key metrics at program and organizational level; geographic visualization of impact (maps); dashboards are accessible to non-technical users; drill-down capability from summary to detail.

**ADAPTIVE MANAGEMENT**: data review workflows that connect findings to program decisions; the system supports learning agendas (questions the org is exploring); mid-course correction documentation and tracking; evaluation findings are shared across programs for cross-learning; an evidence library that accumulates organizational learning over time.

**EXTERNAL ACCOUNTABILITY**: public-facing impact reporting capability; alignment with transparency standards (GuideStar/Candid, Charity Navigator); independent evaluation support (data export for external evaluators); impact claims in public materials match measured outcomes.

## PHASE 8: DATA GOVERNANCE & BENEFICIARY PRIVACY

Evaluate data protection for vulnerable populations.

**BENEFICIARY DATA PROTECTION**: PII minimization in outcome data (collect only what is needed); encryption at rest and in transit for beneficiary records; de-identification capability for research and reporting; role-based access controls on beneficiary-level data; data retention and destruction policies.

**CONSENT MANAGEMENT**: consent records are maintained for data collection and use; granular consent (different uses may require different consents); consent withdrawal is supported and effective; minor or guardian consent handling for programs serving children.

**DATA SHARING**: data sharing agreements with funders and partners; aggregated vs. individual-level sharing is controlled; research data use protocols if academic partnerships exist; beneficiary data is not shared without authorization.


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

## Program Impact Measurement Analysis Report

### System: {detected platform/stack}
### Scope: {what was analyzed}
### Programs Tracked: {count or "unable to determine"}
### Evaluation Framework: {logic model/theory of change/results framework/other}

### Module Assessment Summary

| Module | Status | Rigor | Critical Gaps |
|---|---|---|---|
| Logic Model/ToC | {Complete/Partial/Missing} | {score}/10 | {count} |
| Indicator Design | {SMART/Partial/Weak} | {score}/10 | {count} |
| Data Collection | {Systematic/Ad Hoc/Manual} | {score}/10 | {count} |
| Attribution | {Rigorous/Contribution/Anecdotal} | {score}/10 | {count} |
| Cost-Effectiveness | {Integrated/Basic/None} | {score}/10 | {count} |
| Beneficiary Feedback | {Systematic/Occasional/None} | {score}/10 | {count} |
| Reporting | {Automated/Template/Manual} | {score}/10 | {count} |
| Data Governance | {Strong/Adequate/Weak} | {score}/10 | {count} |

### Critical Findings

| # | Finding | Module | Severity | Impact |
|---|---|---|---|---|
| 1 | {description} | {module} | {Critical/High/Medium/Low} | {credibility risk / reporting gap} |

### Logic Model Assessment

- Components complete: {inputs/activities/outputs/outcomes/impact -- which are present}
- Causal pathways documented: {Yes/Partial/No}
- Assumptions explicit: {Yes/No}
- Negative outcomes tracked: {Yes/No}

### Attribution Strength: {Strong/Moderate/Weak/None}

- Methodology: {experimental/quasi-experimental/pre-post/contribution/anecdotal}
- Comparison group: {Yes/No}
- Alternative explanations addressed: {Yes/No}
- Limitations documented: {Yes/No}

### Beneficiary Voice Integration

- Regular feedback collection: {Yes/Partial/No}
- Feedback influences decisions: {Documented/Informal/No}
- Equity analysis: {Disaggregated/Aggregate Only/None}
- Participatory methods used: {Yes/No}

### Data Quality Assessment

- Validation at entry: {Automated/Manual/None}
- Quality audits: {Regular/Occasional/None}
- Missing data tracking: {Yes/No}
- Ethical protocols: {Documented/Informal/None}

DO NOT:
- Accept output counts as impact measurement -- outputs are not outcomes.
- Ignore attribution challenges -- claiming impact without causal evidence is misleading.
- Overlook beneficiary voice -- programs measured only from the provider perspective miss reality.
- Treat cost-effectiveness as optional -- funders increasingly demand efficiency evidence.
- Skip equity analysis -- aggregate outcomes can mask disparities across populations.
- Accept logic models without examining the strength of assumed causal links.
- Evaluate data collection without considering burden on beneficiaries and staff.
- Ignore negative or unintended outcomes -- they are essential for honest impact reporting.

NEXT STEPS:
- "Strengthen logic model causal pathways with evidence citations for each link."
- "Run `/grant-writer` to ensure impact data flows effectively into grant reports."
- "Run `/fundraising-optimizer` to connect impact evidence to donor communications."
- "Implement beneficiary feedback loops if not currently systematic."
- "Add cost-per-outcome tracking to enable cross-program comparison."


============================================================
SELF-EVOLUTION TELEMETRY
============================================================

If a project memory directory exists under `~/.claude/projects/`, append to its `skill-telemetry.md` an entry `### /impact-measurement — YYYY-MM-DD` with Outcome (SUCCESS/PARTIAL/FAILED), Self-healed, Iterations used, Bottleneck, and a one-line Suggestion for /evolve. Skip silently if no memory directory.
