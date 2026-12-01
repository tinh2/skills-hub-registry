# ux: Mode 1 UX audit report template

````markdown
## UX Audit Report

### Project
- Platform: [Flutter mobile / Web / Both]
- Screens audited: N
- Theme file: [path]

### Nielsen's Heuristics Summary

| Heuristic | Violations Found | Critical | Major | Minor | Fixed |
|-----------|-----------------|----------|-------|-------|-------|
| H1: Visibility of System Status | N | N | N | N | N |
| H2: Match System & Real World | N | N | N | N | N |
| H3: User Control & Freedom | N | N | N | N | N |
| H4: Consistency & Standards | N | N | N | N | N |
| H5: Error Prevention | N | N | N | N | N |
| H6: Recognition over Recall | N | N | N | N | N |
| H7: Flexibility & Efficiency | N | N | N | N | N |
| H8: Aesthetic & Minimalist Design | N | N | N | N | N |
| H9: Error Recovery | N | N | N | N | N |
| H10: Help & Documentation | N | N | N | N | N |

### Accessibility Summary (WCAG 2.1 AA)

| Category | Violations Found | Critical | Major | Minor | Fixed |
|----------|-----------------|----------|-------|-------|-------|
| Color & Contrast | N | N | N | N | N |
| Semantic Structure | N | N | N | N | N |
| Touch Targets | N | N | N | N | N |
| Text Scaling | N | N | N | N | N |
| Focus & Navigation | N | N | N | N | N |
| Motion & Animation | N | N | N | N | N |

### Motion & Interaction Quality

| Category | Status |
|----------|--------|
| Page transitions | [Consistent/Inconsistent/Missing] |
| Micro-interactions | [Present/Partial/Missing] |
| List animations | [Present/Partial/Missing] |
| Meaningful motion | [Follows principles/Needs work] |

### Design System Consistency

| Category | Violations | Fixed |
|----------|-----------|-------|
| Hardcoded colors | N | N |
| Hardcoded text styles | N | N |
| Inconsistent spacing | N | N |
| Inconsistent components | N | N |
| Responsive issues | N | N |

### Screen Ratings

| Screen | Route | Heuristics | A11y | Motion | Design System | Overall |
|--------|-------|-----------|------|--------|--------------|---------|
| ... | /... | PASS/FAIL | PASS/FAIL | PASS/FAIL | PASS/FAIL | EXCELLENT/GOOD/NEEDS WORK/POOR |

### Issues Fixed
[List every fix with commit reference, file, and what was changed.]

### Remaining Issues
[Anything that could not be fixed automatically — requires design decisions, needs device
testing, depends on backend changes, or needs user research to resolve.]

### Verdict

UX READY: All screens rated GOOD or above. No critical or major issues remain.
UX NEEDS WORK: List the specific screens and issues that must be addressed.
UX POOR: Significant usability or accessibility problems across multiple screens.
````
