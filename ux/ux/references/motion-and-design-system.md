# ux: Mode 1 Phase 4 (motion) and Phase 5 (design system) checklists

Evaluate the motion design language across the entire application:

PAGE TRANSITIONS:
- Are page transitions consistent? (All push routes use the same transition.)
- Do transitions match platform conventions? (Slide from right on iOS, fade on Android.)
- Is transition duration appropriate? (200-350ms for page transitions, not instant, not sluggish.)
- Do modal routes use appropriate transitions? (Slide up for bottom sheets, fade for dialogs.)

MICRO-INTERACTIONS:
- Do buttons have press states (ink splash, scale, color change)?
- Do loading indicators use appropriate animations (shimmer for content, spinner for actions)?
- Do success/failure states have feedback animations (checkmark, shake)?
- Are snackbar/toast notifications animated in and out?

LIST ANIMATIONS:
- Do list items animate in on first load (staggered fade/slide)?
- Do list items animate on add/remove (AnimatedList or equivalent)?
- Is hero animation used between list items and detail screens?

MEANINGFUL MOTION PRINCIPLES:
- Every animation must serve a purpose (guide attention, show relationship, provide feedback).
- No gratuitous animation that slows the user down.
- Duration must match the scope of change: small (100-200ms), medium (200-350ms), large (350-500ms).
- Easing curves must feel natural (Curves.easeInOut for most, Curves.easeOut for enter, Curves.easeIn for exit).
- Related elements should animate together as a choreographed sequence, not independently.

Record each finding with screen, file, what is missing or wrong, and suggested fix.

### Phase 5: DESIGN SYSTEM CONSISTENCY CHECK

Audit every screen for design system adherence:

THEME TOKEN USAGE:
- Every color reference must use ColorScheme or the app's named color constants.
  Flag any hardcoded Color(0xFF...) values in screen or widget files.
- Every text style must use TextTheme from the theme or the app's text style constants.
  Flag any hardcoded TextStyle(fontSize: ...) values not from the theme.
- Every spacing value must use the app's spacing constants or consistent multiples of a base unit (4dp or 8dp grid).
  Flag magic number padding/margin values that deviate from the grid.
- Every border radius must use the app's standard radii.
  Flag inconsistent border radius values across similar components.

COMPONENT CONSISTENCY:
- Are the same component patterns used for similar data across screens?
  (e.g., all list items use the same ListTile style, all cards have the same shape and elevation.)
- Are buttons used correctly? (Primary actions use FilledButton, secondary use OutlinedButton, tertiary use TextButton.)
- Are icons from a consistent family? (Do not mix Material Icons, Cupertino Icons, and custom SVGs arbitrarily.)
- Are loading/error/empty states using shared widgets consistently?

LAYOUT PATTERNS:
- Is the spacing system consistent? (Same padding around content areas, same gap between sections.)
- Is the layout grid consistent? (Same number of grid columns, same breakpoints.)
- Are screen structures consistent? (AppBar pattern, body padding, section headers.)

RESPONSIVE DESIGN:
- Does the layout adapt for different screen sizes?
- Are there LayoutBuilder or MediaQuery checks for tablet vs phone?
- Does landscape orientation work or is it locked to portrait?
- Does text handle different screen widths (no overflow, proper wrapping)?

For each inconsistency, record: file, line, what was found, what it should be, severity.
