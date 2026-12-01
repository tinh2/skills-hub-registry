# ux: Mode 2 design validation report template

````markdown
## Design Validation Report

### Design Input
- Mockups provided: N
- Screens covered: [list]
- Design system source: [Figma / Screenshots / Specification doc]

### Extracted Design Spec Summary

#### Color Palette
| Name | Hex | Usage |
|------|-----|-------|

#### Typography Scale
| Style | Font | Size | Weight | Usage |
|-------|------|------|--------|-------|

#### Spacing System
- Base unit: Xdp
- Page padding: Xdp
- Section gap: Xdp
- Card padding: Xdp

### Gap Analysis Results

#### Theme Token Comparison
| Category | Tokens Checked | Matching | Updated |
|----------|---------------|----------|---------|
| Colors | N | N | N |
| Typography | N | N | N |
| Components | N | N | N |

#### Screen Comparison
| Screen | Before | After | Mockup Provided |
|--------|--------|-------|----------------|
| ... | MATCH/CLOSE/DIVERGENT/MISSING | MATCH/CLOSE | Yes/No |

### Changes Made
[List every file modified with description of changes and commit reference.]

### Remaining Gaps
[Anything that could not be resolved: ambiguous mockup details, missing mockups for
certain screens, animations not determinable from static mockups, etc.]

### Accessibility Impact
- Contrast check: [All passing / N issues found and fixed]
- Touch targets: [All passing / N issues found and fixed]

### Verdict

DESIGN ALIGNED: All screens with mockups now rate MATCH or CLOSE.
PARTIALLY ALIGNED: Some screens still divergent — list them with remaining gaps.
SIGNIFICANT GAPS: Major sections of the design are unimplemented or divergent.
````
