# ux: Mode 2 Phases 1-3 (spec extraction, gap analysis, fixes) in full

#### Step 1.1 Analyze Every Mockup

For each provided mockup/screenshot/Figma frame:
- Identify the screen or component it represents.
- Map it to the corresponding route and screen file in the codebase.
- If a mockup does not match any existing screen, note it as a new screen to implement.

#### Step 1.2 Extract Color Palette

From the mockups, extract every distinct color used:
- Primary color (main brand color, used for primary actions and key UI elements).
- Secondary color (supporting brand color).
- Accent/tertiary colors.
- Background colors (page background, card background, surface colors).
- Text colors (primary text, secondary text, hint text, disabled text).
- Semantic colors (error/red, success/green, warning/amber, info/blue).
- Special-purpose colors (badges, tags, status indicators).

Record each as a hex value. Group by usage category.

#### Step 1.3 Extract Typography

From the mockups, extract the typography system:
- Font family/families used.
- For each distinct text style observed:
  - Approximate font size (in sp).
  - Font weight (regular, medium, semibold, bold).
  - Letter spacing if notable.
  - Line height if determinable.
  - Usage context (headline, title, body, caption, label, button).

#### Step 1.4 Extract Spacing & Layout

From the mockups, extract the spacing system:
- Page/content padding (horizontal and vertical).
- Section spacing (gap between major content blocks).
- Card/component internal padding.
- Grid gap (spacing between grid items).
- List item spacing.
- Infer the base spacing unit (likely 4dp or 8dp grid).

#### Step 1.5 Extract Component Specs

For each distinct UI component visible in the mockups:
- Buttons: size, border radius, padding, elevation, color states.
- Cards: border radius, elevation, shadow, padding, background.
- Input fields: height, border radius, border style, padding, placeholder style.
- App bars: height, background, title style, icon style.
- Bottom navigation: height, icon size, label style, active/inactive states.
- List items: height, avatar size, text layout, trailing element.
- Chips/tags: height, padding, border radius, colors.
- Modals/bottom sheets: border radius, padding, background.
- Any custom components specific to the design.

#### Step 1.6 Extract Iconography & Imagery

From the mockups:
- Icon style (outlined, filled, rounded — which Material icon family).
- Icon sizes used.
- Image aspect ratios and corner treatments.
- Avatar sizes and shapes.
- Placeholder/empty state illustrations if visible.

Produce a complete Design Specification Document summarizing all extractions above.

### Phase 2: GAP ANALYSIS

Compare the extracted design spec against the current implementation.

#### Step 2.1 Theme Token Comparison

Compare extracted colors against the app's theme file (e.g., lib/config/theme.dart):
| Token | Design Value | Code Value | Match |
|-------|-------------|-----------|-------|

Compare extracted typography against the app's text theme:
| Style | Design Size/Weight | Code Size/Weight | Match |
|-------|-------------------|-----------------|-------|

Compare component themes (buttons, cards, inputs, etc.):
| Component | Design Spec | Code Spec | Match |
|-----------|------------|----------|-------|

#### Step 2.2 Screen-by-Screen Comparison

For each screen that has a corresponding mockup:
- Compare layout structure (arrangement of elements matches mockup).
- Compare spacing (padding, margins, gaps match extracted values).
- Compare component usage (correct button types, card styles, etc.).
- Compare typography (correct text styles applied to correct elements).
- Compare colors (correct colors applied to correct elements).
- Compare iconography (correct icons, correct sizes).
- Note any elements in the mockup that are missing from the implementation.
- Note any elements in the implementation that are not in the mockup.

Rate each screen:
- MATCH: Implementation matches the design within acceptable tolerance.
- CLOSE: Minor discrepancies (off by 2-4dp spacing, slightly different shade).
- DIVERGENT: Noticeable differences that a user would perceive.
- MISSING: Screen exists in design but not in code, or major sections missing.

### Phase 3: FIX DISCREPANCIES

Address all gaps found in Phase 2 in this order:

#### Step 3.1 Update Theme Tokens

Update the theme file to match the design specification:
- Correct color values.
- Correct typography scale.
- Correct component themes (button styles, card styles, input styles, etc.).
- Add missing color constants or text styles.
Commit: "fix(design): update theme tokens to match design specification"

#### Step 3.2 Fix Screen Layouts

For each screen rated CLOSE, DIVERGENT, or MISSING:
a. Adjust spacing to match the design (padding, margins, gaps).
b. Adjust component usage to match the design (swap button types, card styles).
c. Adjust typography to match the design (use correct text theme styles).
d. Adjust colors to match the design (use correct theme colors, not hardcoded).
e. Add missing elements that exist in the mockup but not the code.
f. Remove extraneous elements that exist in the code but not the mockup.
g. Adjust iconography to match (correct icon family, sizes).
h. Re-evaluate the screen after fixes — it should now rate MATCH or CLOSE.
Commit per screen: "fix(design): [screen-name] align layout with design mockup"

#### Step 3.3 Add Missing Screens

If any mockup represents a screen not yet implemented:
a. Create the screen file following existing project conventions.
b. Add the route to the router configuration.
c. Implement the screen matching the mockup as closely as possible.
d. Wire up to existing providers/services if applicable.
e. Add loading, error, and empty states.
Commit per screen: "feat(design): implement [screen-name] from design mockup"

#### Step 3.4 Verify Accessibility Post-Changes

After all design fixes, run a quick accessibility check on modified screens:
- Contrast ratios still meet WCAG 2.1 AA with the new colors.
- Touch targets still meet 48x48dp minimum.
- Semantic labels are present on new or modified elements.
- Text still scales properly.
Fix any accessibility regressions introduced by the design changes.
Commit: "fix(a11y): resolve accessibility regressions from design update"
