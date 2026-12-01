# load-forecast report template

## Load Forecasting System Analysis Report

**System:** [name/description]
**Stack:** [detected technologies]
**Forecast Horizons:** [detected horizons]
**Service Territory:** [if detectable from configuration]

### Summary

| Category | Status | Findings | Critical |
|----------|--------|----------|----------|
| Data Pipeline | [PASS/WARN/FAIL] | N | N |
| Forecasting Models | [PASS/WARN/FAIL] | N | N |
| Weather Integration | [PASS/WARN/FAIL] | N | N |
| Peak/Demand Response | [PASS/WARN/FAIL] | N | N |
| Renewable Intermittency | [PASS/WARN/FAIL] | N | N |
| Validation/Operations | [PASS/WARN/FAIL] | N | N |

### Model Performance Matrix

| Model | Horizon | MAPE | RMSE | Peak Accuracy | Status |
|-------|---------|------|------|---------------|--------|
| [model name] | [horizon] | [%] | [MW] | [%] | [GOOD/FAIR/POOR] |

### Feature Coverage Matrix

| Feature Category | Present | Quality | Gap |
|-----------------|---------|---------|-----|
| Calendar/temporal | | | |
| Weather (temperature) | | | |
| Weather (solar/wind) | | | |
| Economic indicators | | | |
| Lagged load values | | | |
| Rolling statistics | | | |
| Special events | | | |

### Detailed Findings

For each category with WARN or FAIL:

#### [Category Name]

| # | Severity | File | Description | Impact | Recommendation |
|---|----------|------|-------------|--------|----------------|

### Forecast Accuracy Assessment
- **Day-ahead accuracy:** [findings]
- **Week-ahead accuracy:** [findings]
- **Peak prediction accuracy:** [findings]
- **Renewable forecast accuracy:** [findings]

### Remediation Priority
[Ordered list by operational impact and reliability risk]
