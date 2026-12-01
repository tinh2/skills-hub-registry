# Legal Discovery Report Template

Fill this in after the audit phases. Score each pipeline stage 0-100.

## E-Discovery System Analysis

### Stack: {detected stack}
### Scope: {what was reviewed}
### Pipeline Stages Analyzed: {count}
### File Types Supported: {count}

### System Defensibility Score: {score}/100

### Pipeline Assessment

| Stage | Implementation | Accuracy | Defensibility | Performance | Score |
|---|---|---|---|---|---|
| Collection | {status} | {quality} | {quality} | {throughput} | {score}/100 |
| Processing | {status} | {quality} | {quality} | {throughput} | {score}/100 |
| OCR | {status} | {quality} | {quality} | {throughput} | {score}/100 |
| TAR/Review | {status} | {quality} | {quality} | {throughput} | {score}/100 |
| Privilege Detection | {status} | {quality} | {quality} | {throughput} | {score}/100 |
| PII Redaction | {status} | {quality} | {quality} | {throughput} | {score}/100 |
| Production | {status} | {quality} | {quality} | {throughput} | {score}/100 |
| Audit Trail | {status} | {quality} | {quality} | {N/A} | {score}/100 |

### Critical Findings

1. **{ED-001}: {title}** -- Severity: {Critical/High/Medium/Low}
   - Stage: {collection / processing / TAR / privilege / redaction / production / audit}
   - Location: `{file:line}`
   - Issue: {description}
   - Impact: {what goes wrong -- missed documents, failed redaction, broken chain of custody}
   - Fix: {specific code change or architectural recommendation}

### TAR Quality Metrics

- Model type: {algorithm}
- Protocol: {TAR 1.0 / 2.0 / 3.0}
- Estimated recall: {percentage or "not tracked"}
- Control set size: {count or "none"}
- Stopping criterion: {described or "not defined"}
- Defensibility report available: {yes/no}

### PII Redaction Coverage

| PII Type | Detected | Method | Validated | Irreversible |
|---|---|---|---|---|
| SSN | {yes/no} | {method} | {yes/no} | {yes/no} |
| Credit Card | {yes/no} | {method} | {yes/no} | {yes/no} |
| Phone | {yes/no} | {method} | {yes/no} | {yes/no} |
| ... | ... | ... | ... | ... |

### Chain of Custody Status
- Collection hashing: {yes/no}
- Processing hash verification: {yes/no}
- Exception documentation: {complete/partial/missing}
- Audit trail tamper-evidence: {yes/no}

### Recommendations (ranked by impact)
1. {recommendation} -- fixes {issue}, effort {S/M/L}
2. ...
3. ...
