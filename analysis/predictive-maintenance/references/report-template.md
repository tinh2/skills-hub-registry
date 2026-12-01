# predictive-maintenance report template

## Predictive Maintenance Analysis Report

### Stack: {detected stack}
### Architecture: {edge/cloud/hybrid}
### Assets Monitored: {count} types, {count} sensor signals
### Overall PdM Maturity Score: {score}/100

### Maturity Level: {Level 1-5}
- Level 1 (0-20): Reactive -- no predictive capability, run-to-failure.
- Level 2 (21-40): Basic -- time-based preventive maintenance with some monitoring.
- Level 3 (41-60): Developing -- condition monitoring with basic analytics.
- Level 4 (61-80): Advanced -- ML-based prediction with integrated scheduling.
- Level 5 (81-100): Optimized -- closed-loop, adaptive, fully integrated PdM.

### Subsystem Scores

| Subsystem | Score | Status |
|-----------|-------|--------|
| Sensor Data Pipeline | {score}/100 | {status} |
| Data Quality & Validation | {score}/100 | {status} |
| ML Model Lifecycle | {score}/100 | {status} |
| Reliability Metrics (MTBF/MTTF) | {score}/100 | {status} |
| Alert Thresholds & Routing | {score}/100 | {status} |
| Maintenance Scheduling | {score}/100 | {status} |
| Spare Parts Integration | {score}/100 | {status} |
| Security & Safety | {score}/100 | {status} |

### Critical Findings

1. **{PDM-001}: {title}** -- Severity: {Critical/High/Medium/Low}
   - Subsystem: {subsystem}
   - Location: `{file:line}`
   - Issue: {description}
   - Impact: {unplanned downtime, safety risk, data loss, model degradation}
   - Fix: {specific recommendation}

### ML Model Inventory

| Model | Algorithm | Input Features | Target | Evaluation Metric | Versioned | Monitored |
|-------|----------|---------------|--------|-------------------|-----------|-----------|
| {name} | {type} | {count} | {target} | {metric: value} | {yes/no} | {yes/no} |

### Alert Configuration Summary

| Alert Category | Count | Configurable | Adaptive | Has Hysteresis | Escalation Path |
|---------------|-------|-------------|----------|---------------|----------------|
| {category} | {n} | {yes/no} | {yes/no} | {yes/no} | {yes/no} |

### Recommendations (ranked by impact on uptime)
1. {recommendation} -- impact: {description}, effort: {S/M/L}
2. ...
3. ...
