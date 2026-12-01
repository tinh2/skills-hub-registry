# ux: Nielsen heuristic checklist (4 questions per heuristic)

H1 — Visibility of System Status
- Does the screen show loading state while data is being fetched?
- Is there feedback after user actions (submit, delete, save)?
- Are progress indicators present for long operations?
- Is there visual feedback on tap (ripple, highlight, color change)?

H2 — Match Between System and Real World
- Does the UI use language familiar to the target user?
- Are icons intuitive and universally understood?
- Is the information organized in a natural, logical order?
- Do labels match user expectations (not developer jargon)?

H3 — User Control and Freedom
- Can the user undo or go back from any action?
- Is there a clear way to dismiss modals, bottom sheets, and overlays?
- Can the user cancel in-progress operations?
- Is the back button behavior correct on every screen?

H4 — Consistency and Standards
- Are the same actions and terms used consistently across screens?
- Do similar screens follow the same layout pattern?
- Are button styles consistent (primary actions use the same style everywhere)?
- Does the app follow platform conventions (Material on Android, Cupertino on iOS)?

H5 — Error Prevention
- Are destructive actions confirmed (delete, discard)?
- Are form inputs validated before submission?
- Are constraints communicated before the user makes an error (character limits, required fields)?
- Is the submit button disabled when the form is invalid?

H6 — Recognition Rather Than Recall
- Are options visible rather than hidden behind extra taps?
- Do search/filter controls show current active filters?
- Are recently used items or favorites easily accessible?
- Are form fields pre-populated when editing existing data?

H7 — Flexibility and Efficiency of Use
- Are there shortcuts for power users (swipe actions, long press)?
- Is pull-to-refresh implemented for list screens?
- Can the user get to core actions within 2-3 taps from the home screen?
- Is infinite scroll or pagination implemented for long lists?

H8 — Aesthetic and Minimalist Design
- Is every element on screen necessary? Is there visual clutter?
- Is whitespace used effectively?
- Are decorative elements adding value or just noise?
- Is the information density appropriate for the platform?

H9 — Help Users Recognize, Diagnose, and Recover from Errors
- Do error messages explain what went wrong in plain language?
- Do error messages suggest a corrective action?
- Are form validation errors displayed inline next to the relevant field?
- Is there a retry mechanism for network failures?

H10 — Help and Documentation
- Are empty states helpful (explain what to do, not just "no data")?
- Are complex features explained with tooltips or onboarding?
- Is there contextual help where needed?
