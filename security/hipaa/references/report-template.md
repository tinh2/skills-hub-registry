# Report template

## HIPAA Security Rule Technical Audit

**Project:** [name]
**Stack:** [detected technologies]
**PHI-Containing Components:** [count] models, [count] services, [count] endpoints
**Date:** [date]

### Safeguard Summary

| Safeguard Category | Section | Status | Critical | High | Medium | Low |
|---|---|---|---|---|---|---|
| Administrative — Security Management | 164.308(a)(1) | [PASS/WARN/FAIL] | N | N | N | N |
| Administrative — Workforce Security | 164.308(a)(3) | [PASS/WARN/FAIL] | N | N | N | N |
| Administrative — Info Access Mgmt | 164.308(a)(4) | [PASS/WARN/FAIL] | N | N | N | N |
| Administrative — Security Awareness | 164.308(a)(5) | [PASS/WARN/FAIL] | N | N | N | N |
| Administrative — Incident Procedures | 164.308(a)(6) | [PASS/WARN/FAIL] | N | N | N | N |
| Administrative — Contingency Plan | 164.308(a)(7) | [PASS/WARN/FAIL] | N | N | N | N |
| Physical — Facility Access | 164.310(a)(1) | [PASS/WARN/FAIL] | N | N | N | N |
| Physical — Workstation Security | 164.310(b)/(c) | [PASS/WARN/FAIL] | N | N | N | N |
| Physical — Device/Media Controls | 164.310(d)(1) | [PASS/WARN/FAIL] | N | N | N | N |
| Technical — Access Control | 164.312(a)(1) | [PASS/WARN/FAIL] | N | N | N | N |
| Technical — Audit Controls | 164.312(b) | [PASS/WARN/FAIL] | N | N | N | N |
| Technical — Integrity | 164.312(c)(1) | [PASS/WARN/FAIL] | N | N | N | N |
| Technical — Authentication | 164.312(d) | [PASS/WARN/FAIL] | N | N | N | N |
| Technical — Transmission Security | 164.312(e)(1) | [PASS/WARN/FAIL] | N | N | N | N |

### PHI Data Flow Map

**Ingestion:** [sources] -> **Processing:** [services] -> **Storage:** [databases/caches] -> **Transmission:** [destinations]
**Disposal:** [retention policy and mechanism]

### Detailed Findings

For each safeguard with WARN or FAIL:

#### [Safeguard — CFR Section]

| # | Severity | File | Line | Requirement | Gap | Remediation |
|---|----------|------|------|-------------|-----|-------------|
| 1 | Critical | path/to/file.ts | 42 | 164.312(a)(2)(iv) | PHI stored unencrypted | Implement AES-256 field-level encryption |

### Encryption Assessment
| Layer | Method | Algorithm | Key Management | Status |
|---|---|---|---|---|
| Database at rest | [TDE/column/app-level/none] | [AES-256/etc.] | [KMS/env/hardcoded] | [OK/FAIL] |
| File storage | [SSE/client-side/none] | [AES-256/etc.] | [KMS/etc.] | [OK/FAIL] |
| In transit | [TLS version] | [cipher suite] | [cert source] | [OK/FAIL] |
| Backups | [encrypted/unencrypted] | [algorithm] | [key source] | [OK/FAIL] |

### Access Control Matrix
| Role | PHI Read | PHI Write | PHI Delete | Admin | Audit View |
|---|---|---|---|---|---|
| [role] | [yes/no] | [yes/no] | [yes/no] | [yes/no] | [yes/no] |

### Risk Summary
- **Critical findings:** N (direct HIPAA violation, breach risk)
- **High findings:** N (significant gap, likely violation under audit)
- **Medium findings:** N (addressable implementation specification gap)
- **Low findings:** N (best practice, defense-in-depth improvement)

### Remediation Roadmap
[Ordered by severity and implementation dependency, with effort estimates]
