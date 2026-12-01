# Litigation Prediction System Analysis Report Template

## Litigation Prediction System Analysis

### Stack: {detected stack}
### Scope: {what was reviewed}
### Models Detected: {count}
### Data Sources: {count}

### System Maturity Score: {score}/100

### Module Assessment

| Module | Implementation | Model Quality | Data Quality | Test Coverage | Score |
|---|---|---|---|---|---|
| Case Outcome Model | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| Settlement Analysis | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| Cost Forecasting | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| Judge Profiling | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| Venue Analysis | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| Precedent Matching | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| SOL Tracking | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| Damages Calculator | {status} | {quality} | {quality} | {coverage%} | {score}/100 |
| Data Pipeline | {status} | {quality} | {quality} | {coverage%} | {score}/100 |

### Critical Findings

1. **{LP-001}: {title}** -- Severity: {Critical/High/Medium/Low}
   - Module: {outcome model / settlement / cost / judge / venue / precedent / SOL / damages}
   - Location: `{file:line}`
   - Issue: {description}
   - Impact: {what goes wrong -- inaccurate predictions, missed deadlines, biased analysis}
   - Fix: {specific code change or architectural recommendation}

### Model Performance Summary

| Model | Accuracy | AUC-ROC | Calibration | Drift Detection | Last Retrained |
|---|---|---|---|---|---|
| {model name} | {metric} | {metric} | {yes/no} | {yes/no} | {date or N/A} |

### Data Quality Assessment

- Total data sources: {count}
- Sources with freshness monitoring: {count}
- Sources with quality checks: {count}
- PII handling: {compliant/gaps found}
- Pipeline idempotency: {yes/no}

### Statistical Validity Checklist

- [ ] Temporal train/test split used (no data leakage)
- [ ] Confidence intervals on all predictions
- [ ] Sample size checks before generating statistics
- [ ] Base rate correction applied
- [ ] Survivorship bias addressed
- [ ] Multiple comparison correction applied
- [ ] Model calibration verified

### Recommendations (ranked by impact)
1. {recommendation} -- fixes {issue}, effort {S/M/L}
2. ...
3. ...
