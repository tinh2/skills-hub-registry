# Regulatory Compliance Review Report Template

## Regulatory Compliance Review Report

### Stack: {detected stack}
### Scope: {what was reviewed}
### Applicable Regulations: {list}

### Overall Compliance Score: {score}/100

### Compliance Matrix

| Regulation | Audit Trail | Retention | Access Control | Reporting | Breach Notify | Score |
|---|---|---|---|---|---|---|
| SOX | {status} | {status} | {status} | {status} | {status} | {score}/100 |
| GDPR | {status} | {status} | {status} | {status} | {status} | {score}/100 |
| HIPAA | {status} | {status} | {status} | {status} | {status} | {score}/100 |
| PCI-DSS | {status} | {status} | {status} | {status} | {status} | {score}/100 |
| {other} | {status} | {status} | {status} | {status} | {status} | {score}/100 |

### Findings Summary

| Severity | Count |
|---|---|
| Critical | {n} |
| High | {n} |
| Medium | {n} |
| Low | {n} |

### Critical Findings

1. **{RC-001}: {title}** -- Severity: {Critical/High/Medium/Low}
   - Regulation: {SOX/GDPR/HIPAA/PCI-DSS/general}
   - Requirement: {specific regulatory requirement reference}
   - Location: `{file:line}`
   - Issue: {description}
   - Impact: {what goes wrong -- regulatory fine, audit failure, breach liability}
   - Fix: {specific code change or architectural recommendation}

### Audit Trail Coverage

| Data Domain | Create | Read | Update | Delete | Admin Actions | Integrity | Score |
|---|---|---|---|---|---|---|---|
| {domain} | {logged?} | {logged?} | {logged?} | {logged?} | {logged?} | {tamper-evident?} | {score} |

### Access Control Assessment

- Model: {RBAC/ABAC/ACL/none}
- Roles defined: {count}
- Enforcement points: {count checked} / {count total}
- Gaps found: {count}
- Separation of duties: {yes/no}
- Privileged access management: {yes/no}
- Access review capability: {yes/no}

### Data Retention Compliance

| Data Category | Required Retention | Actual Retention | Automated Purge | Deletion Verified |
|---|---|---|---|---|
| {category} | {period} | {period or "indefinite"} | {yes/no} | {yes/no} |

### Breach Notification Readiness

- Detection mechanisms: {count}
- Notification templates: {ready/not ready}
- Notification timeline enforcement: {automated/manual/none}
- Forensic preservation: {yes/no}
- Whistleblower channel: {yes/no}

### Recommendations (ranked by regulatory risk)
1. {recommendation} -- regulation: {reg}, risk: {fine/audit failure/breach}, effort {S/M/L}
2. ...
3. ...
