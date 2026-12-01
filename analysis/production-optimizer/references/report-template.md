# production-optimizer report template

## Production Optimization Analysis Report

### Stack: {detected stack}
### Production Type: {job shop / flow shop / batch / hybrid}
### Lines/Cells Analyzed: {count}
### Overall Production Optimization Score: {score}/100

### Maturity Level: {Level 1-5}
- Level 1 (0-20): Manual -- paper-based scheduling, no systematic optimization.
- Level 2 (21-40): Basic -- spreadsheet scheduling, manual OEE tracking.
- Level 3 (41-60): Developing -- software scheduling, automated data collection, basic analytics.
- Level 4 (61-80): Advanced -- optimization algorithms, real-time monitoring, integrated planning.
- Level 5 (81-100): Optimized -- adaptive scheduling, predictive analytics, closed-loop optimization.

### Subsystem Scores

| Subsystem | Score | Status |
|-----------|-------|--------|
| OEE Calculations | {score}/100 | {status} |
| Scheduling Algorithm | {score}/100 | {status} |
| Bottleneck Detection | {score}/100 | {status} |
| Changeover Optimization | {score}/100 | {status} |
| Capacity Planning | {score}/100 | {status} |
| Lean/Kanban/JIT | {score}/100 | {status} |
| Data Integrity & Integration | {score}/100 | {status} |

### Critical Findings

1. **{OPT-001}: {title}** -- Severity: {Critical/High/Medium/Low}
   - Subsystem: {subsystem}
   - Location: `{file:line}`
   - Issue: {description}
   - Impact: {throughput loss, excess inventory, missed deliveries, wasted capacity}
   - Fix: {specific recommendation}

### OEE Accuracy Assessment

| Component | Data Source | Calculation | Aggregation | Accuracy Rating |
|-----------|-----------|-------------|-------------|----------------|
| Availability | {auto/manual} | {correct/incorrect} | {weighted/simple} | {High/Medium/Low} |
| Performance | {auto/manual} | {correct/incorrect} | {weighted/simple} | {High/Medium/Low} |
| Quality | {auto/manual} | {correct/incorrect} | {weighted/simple} | {High/Medium/Low} |

### Scheduling Quality Matrix

| Criterion | Implemented | Quality |
|-----------|-----------|---------|
| Feasibility validation | {yes/no} | {description} |
| Constraint completeness | {yes/no} | {N of M constraints modeled} |
| Disruption handling | {yes/no} | {method} |
| Optimality | {yes/no} | {gap or heuristic quality} |
| Performance (solve time) | {yes/no} | {time} |

### Recommendations (ranked by throughput impact)
1. {recommendation} -- impact: {description}, effort: {S/M/L}
2. ...
3. ...
