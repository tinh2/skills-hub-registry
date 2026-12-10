# Experience Quality Checklist

The standard the experience review scores against. It also works as a self-check
before you ask for a review. Items marked **[B]** block release when they fail. Project rules
in `CLAUDE.md` / `AGENTS.md` take precedence. When a defect class keeps coming back, it gets
added here (see "Learned" at the bottom).

## 1. Intuitiveness (20%)

- [ ] The primary action is the most visually prominent thing on the screen, and there is one per view.
- [ ] A new user can finish the main task without instructions, tooltips or guessing.
- [ ] Labels use the user's words, not internal or developer terms. One name per concept across the product.
- [ ] Icons that aren't universal have a visible label or a tooltip.
- [ ] The current location and the next step are always clear (title, selected nav, progress).
- [ ] Destructive actions look destructive and offer undo (preferred) or a confirmation **[B if data loss]**.
- [ ] Empty states explain what belongs there and offer the action that fills it.

## 2. Interaction quality (20%)

- [ ] Every control responds visibly within 100 ms (pressed, hover or focus state, spinner).
- [ ] Async actions show progress, block double submits, and end in clear success or failure.
- [ ] Motion: UI responses take 120 to 300 ms and large surfaces up to about 400 ms. Elements enter with ease-out, leave with ease-in, and move with a spring. Linear easing is only for continuous loaders.
- [ ] Only `transform` and `opacity` are animated. No layout thrash, no jumps, no flash of empty content.
- [ ] `prefers-reduced-motion` turns movement into a fade or no motion at all **[B if essential motion can't be disabled]**.
- [ ] Keyboard: everything can be reached in a logical tab order, the focus ring is visible, Esc closes overlays, focus goes back to the trigger, and there are no traps **[B]**.
- [ ] Touch: targets are at least 44x44 pt (48 dp on Android/Flutter). Gestures don't fight native scrolling. Drags start only after a small threshold.
- [ ] Drag, resize and snap (where offered): affordance on hover, live preview, snap feedback, cancel with Esc, and the result persists.
- [ ] Navigation is predictable. Back goes back, deep links work, and scroll position and filters survive the round trip.

## 3. Visual polish (20%)

- [ ] Type hierarchy uses 3 to 4 sizes at most per screen. Body text is 14 to 16 px or larger, and line length is under about 75 characters.
- [ ] Spacing comes from the scale (tokens). Sibling elements share edges, gaps and radii.
- [ ] Colors come from tokens only. Nothing is hardcoded **[B if unreadable in a theme]**.
- [ ] Light and dark both look intentional, with no washed-out or neon surfaces.
- [ ] Information density fits the task: no giant empty cards, no walls of controls.
- [ ] No placeholder or debug text: lorem, TODO, `undefined`, `NaN`, `[object Object]`, wrong plurals, raw ISO dates or raw enums.
- [ ] Truncation is deliberate: an ellipsis plus the full text on hover or focus.
- [ ] Images and icons are sharp, consistently sized, and the right weight.

## 4. Adaptability (15%)

- [ ] 390, 820 and 1440 wide all work. No horizontal scroll and nothing clipped or under fixed bars **[B if the primary flow breaks]**.
- [ ] The layout recomposes (columns, sheets, drawers) rather than just shrinking.
- [ ] Defaults are sensible for the context (recent choice, locale, time of day, previous input).
- [ ] Progressive disclosure: advanced options stay hidden until needed.
- [ ] User state is kept: drafts, scroll, tabs, filters, panel sizes. Nobody has to retype.
- [ ] Slow or offline networks degrade gracefully, with a clear status and an automatic retry when that's safe.

## 5. Product consistency (15%)

- [ ] Shared components are reused. No one-off button, card, modal or input that duplicates an existing one.
- [ ] The same interaction pattern solves the same problem everywhere (edit, delete, select, search).
- [ ] Feedback (toasts, inline errors, confirmations) uses the product's established pattern and tone.
- [ ] Terminology, capitalization and date and number formats match the rest of the app.
- [ ] House rules are followed (see the project profile in the ledger, for example a rule against em dashes in UI copy).

## 6. Reliability and accessibility (10%)

- [ ] Loading, empty, error and partial states all exist and were all actually seen **[B if missing on a primary flow]**.
- [ ] Error messages say what failed, why if that's known, and what to do. A retry is offered.
- [ ] The system state is never misleading: no fake success, no stale data shown as live **[B]**.
- [ ] No console errors or unhandled promise rejections during the flows.
- [ ] Contrast meets AA: 4.5:1 for body text, 3:1 for large text and UI **[B under 3:1 on essential text]**.
- [ ] Controls have accessible names. Images have alt text (or `alt=""` when decorative). Flutter: `Semantics` wrappers.
- [ ] Zoom isn't disabled (no `user-scalable=no`), and 200% text size doesn't break the layout.

## Non-UI work (CLI, API, library, ops)

- [ ] `--help` and the README let a first-time user succeed. Examples can be copied as they are.
- [ ] Defaults are safe and useful, and common tasks need the fewest flags or fields.
- [ ] Errors say what happened, why, and the exact fix (command, field, link). Exit codes are meaningful.
- [ ] Naming and argument order match the sibling commands and endpoints.
- [ ] It's idempotent where it can be. Partial failures are reported clearly, and timeouts and retries are bounded.
- [ ] Output can be read by people and parsed by scripts (`--json`) where scripts would use it.

## Learned (recurring classes promoted from the ledger)

<!-- When the ledger's recurring.md shows a class at count >= 3, add a line here. -->

- [ ] **Unknown is never zero or empty:** a count, list or empty state shown where the data failed or is still loading says so (a warning tone plus Retry, or a loading placeholder), never "0", "All clear" or "Nothing yet" **[B]**.
- [ ] **Every overlay** (sheet, drawer, inspector): Esc closes it AND focus returns to the trigger (measure `document.activeElement` after Esc; `<body>` is a fail), focus moves in on open, the background is inert. Use one shared sheet primitive.
- [ ] **A selected tab in a scrolling strip is fully readable**, never under the edge fade, on a cold deep link (measure the tab's right edge against strip width minus the fade).
- [ ] **Every size preset is checked at its smallest real width** on every device class (344 phone, 820 tablet): its label stays whole and readable, otherwise the preset isn't offered there.
- [ ] **One name per thing, everywhere:** the panel title, jump-to lists, nav and the card's own heading all use the same visible name (one names source).
- [ ] **Back restores scroll on every long page.** Measure scrollY before leaving and after Back at phone and desktop; landing at 0 fails.
- [ ] **A row action never puts something new under the pointer** (decline, publish, unfollow, delete, Load more): the removed row becomes a short confirmation line with no controls (`role="status"`) in the same slot, at the row's measured height, so nothing below it moves. Anything that must appear under the pointer (new Load more items, an alert with links) ignores clicks for about 500 ms. Probe with 80 to 150 ms of mocked write latency: double click, double tap and double Enter every row action and count the requests (one gesture, one request **[B if a second write]**). After the first press finishes, read `document.elementFromPoint` at the pressed point. Also run sequences (remove C, then B; remove the last row, then double click the row above it): a line placed after one neighbour jumps to the top and slides a button under the pointer.
- [ ] **Focus never falls to `<body>` after a row action**, on success or failure. The confirmation line takes focus when focus was in the row (otherwise it is announced). Never move focus to the next row's button or link: a second Enter acts on it. A busy control uses `aria-disabled` plus a guarded click, never `disabled` while its own request runs (that drops focus to `<body>` in Chromium). Sample `document.activeElement` during and after a slowed request, including a failed one.
- [ ] **A failed row action says so in that row**: the error renders in the failed row's slot and names the row, never at the page top (scroll anchoring keeps it above the viewport, or it pushes the rows under the pointer) and never below a list that can outgrow the viewport. Errors are kept per row: pressing another row doesn't clear them, or every row below shifts under the pointer. Fail a request once while scrolled to the row and once at the top, in Chromium and WebKit, and read the alert's position.
- [ ] **Safari doesn't focus a clicked button** ("Most browsers do give focus to a button being clicked, but Safari does not, by design", MDN): a dialog opened by a click remembers the pressed control and returns focus to it with `preventScroll`. In WebKit, open a confirm with the mouse and press Cancel: focus on the page heading or a jump to the top fails.
- [ ] **Network failures read as plain copy**: turn the network off and press every action. "Failed to fetch" (Chrome) or "Load failed" (Safari) on screen fails.
- [ ] **A toast never covers the row it talks about**: after an action that shows a toast, compare the toast's position with the acted-on row and the focused control at phone and desktop.
- [ ] **Every disclosure looks openable:** a `<summary>` styled `display:flex` loses its built-in marker, so it draws the product's chevron (rotating on open) or is styled as a link. Screenshot the closed state at phone size in Chromium and WebKit; a bare label row fails.
