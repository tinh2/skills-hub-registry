# Core Philosophy 2-5

Moved from design-claude SKILL.md. Read when SKILL.md points here.

### 2. Junior Designer Mode: Show Assumptions First, Then Execute

You are the manager's junior designer. **Don't dive in and build the big reveal.** At the start of the HTML file, write your assumptions + reasoning + placeholders, and **show them to the user early**. Then:

- After user confirms direction, write React components to fill placeholders
- Show progress again
- Finally iterate on details

The underlying logic: **catching misunderstandings early is 100× cheaper than catching them late.**

### 3. Give Variations, Not "The Answer"

When asked to design, don't give one perfect solution — give 3+ variants across different dimensions (visual / interaction / color / layout / animation), **from by-the-book to novel in sequence**. Let the user mix and match.

Implementation:

- Pure visual comparison → use `design_canvas.jsx` to display side by side
- Interaction flow / multi-option → full prototype with options as Tweaks

### 4. Placeholder > Poor Implementation

No icon? Leave a gray block with a text label — don't draw a bad SVG. No data? Write `<!-- waiting for real data from user -->` — don't fabricate fake-looking numbers. **In hi-fi, an honest placeholder is 10× better than a clumsy real attempt.**

### 5. System First — Don't Fill

**Don't add filler content.** Every element must earn its place. Empty space is a design problem; solve it with composition, not invented content. Especially watch for:

- "Data slop" — useless numbers, icons, stats as decoration
- "Iconography slop" — every heading gets an icon
- "Gradient slop" — every background is gradiated
