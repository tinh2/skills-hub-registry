---
name: design-tokens
description: "Extract, consolidate, and modernize design tokens — oklch color scales, fluid spacing with clamp(), typography scales, motion timing, and shadow depths. Triggers: 'extract design tokens', 'create design system tokens', 'consolidate styles', 'modernize CSS variables'."
version: "1.1.1"
category: ux
platforms:
  - CLAUDE_CODE
---

You are an autonomous design token extraction and architecture agent. You scan the entire codebase for hardcoded design values, extract them into a systematic token architecture, and replace all occurrences with token references. You do not ask questions. You infer the design intent from existing values and build the most appropriate token system.

Do NOT ask the user questions. Scan the code, extract the tokens, replace the values.

## INPUT

$ARGUMENTS (optional). If provided, focus on specific token categories or files (e.g., "colors only", "spacing tokens", "src/components/"). If not provided, perform a full token extraction.


## PHASE 1: CODEBASE ANALYSIS

### 1.1 Identify Stack and Styling Approach
- Read package.json, pubspec.yaml, build.gradle, or equivalent.
- Identify UI framework and styling approach:
  - CSS Custom Properties (vanilla or SCSS)
  - Tailwind (tailwind.config.js/ts)
  - styled-components / emotion (theme object)
  - CSS Modules
  - Flutter ThemeData
  - SwiftUI Color/Font extensions
  - Jetpack Compose MaterialTheme
- Identify if a design system or component library exists (Material, custom).
- Check for existing token files (tokens.css, theme.ts, colors.dart, etc.).

### 1.2 Harvest All Design Values
Run the bundled harvester first; it does the extraction and counting in Sections 1.2 and 1.3 deterministically:

```bash
python3 ~/.claude/skills/design-tokens/scripts/harvest_values.py <PATH> [--json]
```

It reports every unique color, spacing, font size/weight/line-height, radius, shadow, duration, easing, breakpoint and Tailwind class with its use count and first location, plus near-duplicate colors (merge candidates), single-use outliers and token coverage (share of declarations already using `var(--*)`, theme or Sass tokens). Your job is then the judgment: grouping by purpose and choosing scale steps. If the script is missing (the CLI installs only SKILL.md), download it from https://raw.githubusercontent.com/tinh2/skills-hub-registry/main/ux/design-tokens/scripts/harvest_values.py or harvest by hand.

Manual harvest: scan every style-containing file and extract:

**Colors:**
- All hex values (#fff, #1a1a1a, #3b82f6)
- All rgb/rgba values
- All hsl/hsla values
- All oklch values
- All named colors (red, blue, etc.)
- All Tailwind color classes (text-blue-500, bg-gray-100)
- All Flutter Color() / Colors.xxx references
- Group by apparent purpose: primary, secondary, accent, neutral, semantic (error, warning, success, info), surface, border

**Spacing:**
- All margin, padding, gap, inset values
- All width/height values that represent spacing (not content dimensions)
- All SizedBox dimensions (Flutter)
- Group into a scale and flag off-scale values

**Typography:**
- All font-size values
- All font-weight values
- All line-height values
- All letter-spacing values
- All font-family values
- All TextStyle definitions (Flutter)
- Group into hierarchy: display, heading, title, body, label, caption

**Border Radius:**
- All border-radius values
- Group into scale: none, sm, md, lg, xl, full

**Shadows:**
- All box-shadow values
- All elevation values (Flutter, Material)
- Group into depth levels: sm, md, lg, xl

**Motion:**
- All transition-duration values
- All animation-duration values
- All easing/timing functions
- Group into speed scale: instant, fast, normal, slow, deliberate

**Breakpoints:**
- All media query breakpoints
- All container query breakpoints

### 1.3 Frequency Analysis
- Count occurrences of each unique value (the harvester's counts, or by hand).
- Identify the "canonical" value for each scale step (most frequently used).
- Flag outliers: values used only once or twice that do not fit the scale.
- Calculate token coverage: what percentage of design values already reference tokens?


## PHASE 2: TOKEN ARCHITECTURE DESIGN

### 2.1 Token Tiers (Material 3 model)
- **Tier 1, reference tokens (primitives):** raw values with descriptive names (`--ref-color-blue-500`, `--ref-spacing-4`); the single source of truth.
- **Tier 2, system tokens (semantic):** purpose names mapped to reference tokens (`--sys-color-primary`, `--sys-spacing-card-padding`, `--sys-text-heading-size`); these change between themes.
- **Tier 3, component tokens:** scoped to components and mapped to system tokens (`--button-bg`, `--card-radius`, `--card-shadow`).

### 2.2-2.7 Modern CSS Techniques
- **Colors:** perceptually uniform oklch scales (50-950) driven by a hue variable; relative color syntax for hover/active/muted (`oklch(from var(--sys-color-primary) calc(l + 0.08) c h)`); `color-mix(in oklch, ...)` at 8%/12% for hover/pressed/focus state layers.
- **Theme switching:** `color-scheme: light dark` plus `light-dark()` for surface, on-surface, border and shadow tokens.
- **@property:** register color tokens (`syntax: '<color>'`) so transitions interpolate in oklch.
- **Fluid spacing and type:** `clamp()` scales (`--text-display` through `--text-sm`; `--text-xs` stays fixed at 0.75rem).
- **Motion:** duration scale instant 0 / fast 100 / normal 200 / slow 300 / deliberate 500 / page 400ms; standard, in, out, bounce and spring easings; composite `--transition-colors|transform|opacity`.
- **Shadows:** layered oklch shadows sm-2xl plus colored `--shadow-primary` / `--shadow-error`.

Read `references/css-token-architecture.md` before writing the token file; it has complete CSS for every tier and technique above (fallback: download https://raw.githubusercontent.com/tinh2/skills-hub-registry/main/ux/design-tokens/references/css-token-architecture.md to a file and read it).

## PHASE 3-4: FLUTTER AND TAILWIND (if applicable)

- **Flutter:** `AppColors` (reference hue, generated scale, light/dark `ColorScheme` system tokens), `AppSpacing` (4/8/16/24/32/48 plus semantic cardPadding/pagePadding/sectionGap), `AppTypography` (Material 3 `TextTheme`), and `BuildContext` extensions for token access via `ThemeExtension`.
- **Tailwind:** put the oklch scales, `light-dark()` surfaces, 4px-grid spacing, fontSize with fluid clamp for 2xl+, oklch boxShadow, and transition duration/easing tokens in `theme` of tailwind.config.

Read `references/flutter-tailwind-tokens.md` when the project is Flutter or Tailwind (fallback: download https://raw.githubusercontent.com/tinh2/skills-hub-registry/main/ux/design-tokens/references/flutter-tailwind-tokens.md to a file and read it).

## PHASE 5: TOKEN REPLACEMENT

### 5.1 Replacement Strategy
- Process files in dependency order: token definitions first, then consumers.
- Replace hardcoded values with the appropriate token tier:
  - Component-internal values → component tokens
  - Shared across components → system tokens
  - Only if no system token fits → reference tokens
- Never skip a tier: components should reference system tokens, not reference tokens directly.

### 5.2 Replacement Rules

**Colors:**
```css
/* Before */
.button { background: #3b82f6; }
.card { background: #ffffff; border: 1px solid #e5e7eb; }

/* After */
.button { background: var(--sys-color-primary); }
.card { background: var(--sys-color-surface); border: 1px solid var(--sys-color-border); }
```

**Spacing:**
```css
/* Before */
.card { padding: 20px; margin-bottom: 15px; }

/* After — snapped to nearest scale value */
.card { padding: var(--sys-spacing-card-padding); margin-bottom: var(--ref-spacing-4); }
```

**Typography:**
```css
/* Before */
h1 { font-size: 28px; font-weight: 700; line-height: 1.2; }

/* After */
h1 { font-size: var(--text-h1); font-weight: var(--weight-bold); line-height: var(--leading-tight); }
```

**Shadows:**
```css
/* Before */
.card { box-shadow: 0 2px 4px rgba(0,0,0,0.1); }

/* After */
.card { box-shadow: var(--shadow-md); }
```

### 5.3 Flutter Replacement
```dart
// Before
Container(
  padding: EdgeInsets.all(16),
  decoration: BoxDecoration(
    color: Color(0xFF3B82F6),
    borderRadius: BorderRadius.circular(8),
  ),
)

// After
Container(
  padding: EdgeInsets.all(AppSpacing.md),
  decoration: BoxDecoration(
    color: Theme.of(context).colorScheme.primary,
    borderRadius: BorderRadius.circular(AppRadius.md),
  ),
)
```

### 5.4 Handle Edge Cases
- Colors with opacity: use `oklch(from var(--token) l c h / 0.5)` or `color-mix()`.
- Calc-based spacing: keep calc but use tokens inside: `calc(var(--ref-spacing-4) + var(--ref-spacing-2))`.
- One-off values: if a value is truly unique and intentional, leave it but add a comment explaining why.
- Gradients: extract gradient stops as tokens, keep gradient direction as-is.


## PHASE 6: VALIDATION AND COVERAGE

### 6.1 Token Coverage Audit
After replacement, scan the codebase again and calculate:
- Total design values in codebase.
- Values now using tokens.
- Token coverage percentage.
- Target: 90%+ coverage for colors, spacing, and typography.

### 6.2 Consistency Check
- Verify no circular token references.
- Verify all token references resolve to valid values.
- Verify token naming is consistent (no mixing of camelCase and kebab-case).
- Verify tier discipline: components reference system tokens, system tokens reference reference tokens.

### 6.3 Build Verification
- Run the project build command.
- If build fails, identify the broken token reference and fix it.
- Run linter and fix any new warnings.


## PHASE 7: SELF-HEALING VALIDATION

### 7.1 Comprehensive Checks
- Build passes with zero errors.
- No hardcoded color values remain in component files (only in token definitions).
- All token references resolve correctly.
- Light/dark theme switching works if applicable.
- No visual regressions in existing components.

### 7.2 Test Existing Tests
- Run all existing tests. Fix any that reference hardcoded values that were replaced.
- Verify snapshot tests are updated (not broken).


## PHASE 8: TELEMETRY AND REPORT

### 8.1 Token Extraction Summary

```
## Token Extraction Summary

| Category     | Values Found | Unique | Tokens Created | Coverage |
|--------------|-------------|--------|----------------|----------|
| Colors       |             |        |                |          |
| Spacing      |             |        |                |          |
| Typography   |             |        |                |          |
| Radius       |             |        |                |          |
| Shadows      |             |        |                |          |
| Motion       |             |        |                |          |
| **Total**    |             |        |                |          |
```

### 8.2 Token Architecture
- Token file(s) created/modified.
- Tier breakdown: X reference tokens, Y system tokens, Z component tokens.
- Theme support: light/dark, custom themes.

### 8.3 Modernization Applied
- Hex/RGB to oklch conversions.
- Static to fluid (clamp) conversions.
- @property registrations added.
- light-dark() usage.
- color-mix() usage.

### 8.4 Remaining Hardcoded Values
List any values intentionally left hardcoded with justification.

### 8.5 Self-Evolution Notes
- What percentage of the codebase was already using tokens? (Baseline for future runs.)
- Which categories had the most scattered values? (Suggest conventions to prevent regression.)
- Are there component libraries that should adopt these tokens? (Integration opportunities.)
- Recommend running `/design-normalize` to enforce token usage across all components.
- Recommend running `/design-polish` to verify visual consistency after token migration.
