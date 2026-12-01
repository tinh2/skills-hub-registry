# ux: Mode 1 Phase 3 accessibility checks (beyond contrast)

SEMANTIC STRUCTURE:
- Every Icon widget must have a semanticLabel or be wrapped in Semantics.
- Every Image/Image.network must have a semanticLabel.
- Interactive elements must be identifiable by screen readers.
- Decorative images must be excluded from semantics (excludeFromSemantics: true).
- Logical reading order must match visual order.
- MergeSemantics used where a group of widgets represents one concept.

TOUCH TARGETS:
- Every tappable element must be at least 48x48 dp (Material minimum).
- Adjacent touch targets must have at least 8dp spacing.
- Small icons used as buttons must have padding to expand their hit area.
- Check IconButton, GestureDetector, InkWell tap areas.

TEXT SCALING:
- Text must scale with the system font size setting.
- No fixed pixel sizes that prevent scaling (use sp/theme text styles).
- Layout must not break at 200% text scale factor.
- Test that TextOverflow handling works at larger text sizes.

FOCUS & NAVIGATION:
- Tab/focus order for forms must be logical (top to bottom, left to right).
- Focus indicators must be visible.
- Keyboard/switch access navigation must work on all interactive elements.

MOTION & ANIMATION:
- Animations must respect MediaQuery.disableAnimations.
- No content that flashes more than 3 times per second.
- Auto-playing animations must be pausable or respect reduced motion preferences.
