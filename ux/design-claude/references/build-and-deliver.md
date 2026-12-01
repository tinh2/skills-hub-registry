# Full Pass Build Rules and Delivery

Moved from design-claude SKILL.md. Read when SKILL.md points here.

## App / iOS Prototype Rules

**Architecture (decide first)**:

- Default: single-file inline React — all JSX/data/styles inside `<script type="text/babel">` in the main HTML
- Local images must be base64-encoded data URLs — never assume a server
- Split into multiple files only when: (a) single file >1000 lines → `components.jsx` + `data.js` + explicit serve instructions; (b) multiple agents building different screens in parallel → `index.html` + per-screen HTML files, each self-contained

| Scenario                               | Architecture           | Delivery                                                    |
| -------------------------------------- | ---------------------- | ----------------------------------------------------------- |
| Single person, 4–6 screens (typical)   | Single-file inline     | One `.html`, double-click to open                           |
| Single person, large app (>10 screens) | Multiple jsx + server  | Include launch command                                      |
| Multi-agent parallel                   | Multiple HTML + iframe | `index.html` aggregator, each screen independently openable |

**Use real images first, not placeholders**:

| Context                         | Preferred Source                                                                        |
| ------------------------------- | --------------------------------------------------------------------------------------- |
| Art / museum / history content  | Wikimedia Commons (public domain), Met Museum Open Access, Art Institute of Chicago API |
| General lifestyle / photography | Unsplash, Pexels (royalty-free)                                                         |
| User has local assets           | `~/Downloads`, project `_archive/`, or configured asset library                         |

Wikimedia download note (curl may fail with proxy TLS, Python urllib works directly):

```python
UA = 'ProjectName/0.1 (https://github.com/you; you@example.com)'
# Use MediaWiki API to get real URLs
# action=query&prop=imageinfo+iiurlwidth for thumbnail URLs
```

**Real-image honesty test**: Before adding an image, ask — "if this image were removed, would information be lost?"

| Scenario                                                                                    | Judgment                                      | Action                                                             |
| ------------------------------------------------------------------------------------------- | --------------------------------------------- | ------------------------------------------------------------------ |
| Article/essay list covers, profile page landscape headers, settings page decorative banners | Decorative, no intrinsic content relationship | **Don't add.** Adding it = AI slop, equivalent to purple gradients |
| Museum/person content portrait, product physical detail, map card location                  | It IS the content — intrinsic relationship    | **Must add**                                                       |
| Infographic/visualization background faint texture                                          | Atmosphere, content-supporting not competing  | Add, but opacity ≤ 0.08                                            |

**Delivery format (ask user first)**:

| Format                                      | When to Use                                                                |
| ------------------------------------------- | -------------------------------------------------------------------------- |
| **Overview layout** (design review default) | User wants to see the whole picture / compare layouts / review consistency |
| **Flow demo single-device**                 | User wants to demo a specific user flow (onboarding, purchase)             |

**iOS frame: build one reusable `IosFrame` component once, then wrap every screen in it.** Don't redraw device chrome per screen. Use these iPhone 15/16 proportions (points): screen 393×852, corner radius 55, status bar 54 tall (time left, signal/wifi/battery right), Dynamic Island pill 126×37 centred 11 from the top, home indicator 134×5 bar centred 8 from the bottom. Content starts at y=54 and ends 34 above the bottom.

```jsx
// One component, scoped style name (see hard limit #1), reused for every screen
<IosFrame time="9:41" battery={85}>
  <YourScreen />
</IosFrame>
```

**Before delivery: run real click testing** — Playwright, 3 minimum tests: enter detail / key annotation / tab switch. `pageerror` must be 0.

**Slide deck architecture (decide before writing)**:

- **Multi-file** (default, ≥10 pages / academic / multi-agent parallel) → one HTML file per slide + an `index.html` aggregator that loads each slide in a 16:9 iframe, with ←/→ and number-key navigation and a slide counter
- **Single-file** (≤10 pages / pitch deck / needs cross-slide shared state) → one HTML file, each slide a 1920×1080 `<section>` scaled to fit the viewport, with ←/→/Space navigation and `#slide-N` deep links

**Technical hard limits** (React+Babel):

1. **Never** write `const styles = {...}` — naming conflicts across multiple components. Always use unique names: `const terminalStyles = {...}`
2. **Scope is not shared**: between multiple `<script type="text/babel">` tags, must use `Object.assign(window, {...})` to export
3. **Never** use `scrollIntoView` — breaks container scrolling, use other DOM scroll methods

**Animation** (read `references/animation-pitfalls.md` first):

- Every hand-written Stage/Sprite must implement: (a) first tick synchronously sets `window.__ready = true`; (b) detects `window.__recording === true` → force `loop=false`

## Video Export (Default for Animations, Must Include Audio)

Animation HTML's **default deliverable format is MP4 with audio** — silent video is a half-finished product. Pipeline:

- `scripts/render-video.js` records 25fps raw MP4 (intermediate product only — **not the final deliverable**)
- `scripts/convert-formats.sh` derives 60fps MP4 + palette-optimized GIF (as needed by platform)
- `scripts/add-music.sh <video> --music=<track>` adds BGM. No music library is bundled: ask the user for a track they have rights to, or use a royalty-free track and name its licence
- SFX: design cue list per `references/audio-design-rules.md` (timestamp + effect type), source effects the user has rights to (no SFX pack is bundled), choose density per Recipe A/B/C/D (launch hero ≈ 6/10s, tool demo ≈ 0–2/10s)
- **BGM + SFX dual-track is mandatory** — BGM only = ⅓ done; SFX occupies high frequencies, BGM low frequencies
- Before delivery: `ffprobe -select_streams a` confirms audio stream — no audio stream = not the final deliverable
- **Skip audio only if**: user explicitly says "no audio", "video only", or "I want to add my own voiceover"

**Expert Critique (Optional)**:
If user mentions "review", "does this look good", "critique", "rate this", or you want to self-QA after delivery, run the 5-dimension review per `references/critique-guide.md`:

- Philosophy consistency / Visual hierarchy / Detail execution / Functionality / Innovation — each 0–10
- Output: overall score + Keep (what worked) + Fix (severity: ⚠️ critical / ⚡ important / 💡 optimization) + Quick Wins (top 3 things fixable in 5 minutes)

## Starter Components

| File                                | When to Use                                                               | Provides                                                                                              |
| ----------------------------------- | ------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `deck_index.html`                   | **Default slide deliverable** (always make HTML aggregated version first) | iframe stitching + keyboard navigation + scale + page counter + print merge                           |
| `deck_stage.js`                     | Single-file slide deck (≤10 pages)                                        | web component: auto-scale + keyboard nav + slide counter + localStorage + speaker notes               |
| `scripts/export_deck_pdf.mjs`       | HTML→PDF export (multi-file architecture)                                 | Per-page Playwright `page.pdf()` → pdf-lib merge. Preserves vector text                               |
| `scripts/export_deck_stage_pdf.mjs` | HTML→PDF export (single-file deck-stage)                                  | Handles shadow DOM slot → "only 1 page" issue and absolute child overflow                             |
| `scripts/export_deck_pptx.mjs`      | HTML→editable PPTX                                                        | Exports native editable text boxes (double-click to edit in PPT). Requires 4 hard constraints in HTML |
| `design_canvas.jsx`                 | Show ≥2 static variations side by side                                    | Labeled grid layout                                                                                   |
| `animations.jsx`                    | Any animation HTML                                                        | Stage + Sprite + useTime + Easing + interpolate                                                       |
| `ios_frame.jsx`                     | iOS app mockup                                                            | iPhone bezel + status bar + rounded corners                                                           |
| `android_frame.jsx`                 | Android app mockup                                                        | Device bezel                                                                                          |
| `macos_window.jsx`                  | Desktop app mockup                                                        | Window chrome + traffic lights                                                                        |
| `browser_window.jsx`                | Webpage inside browser                                                    | URL bar + tab bar                                                                                     |

Usage: Read the corresponding assets file → inline into your HTML `<script>` tag → slot in your design.

## Watermark (Animation Deliverables Only)

**Only on animation deliverables** (HTML animation → MP4 / GIF), include "**Created by Huashu-Design**" watermark by default. **Slides / infographics / prototypes / web pages do not get watermarks** — it would interfere with actual use.

- **Required**: HTML animation → exported MP4 / GIF (user shares on social media; watermark travels with it)
- **Not required**: Slides (user presents them), infographics (embedded in articles), app/web prototypes (design review)
- **Third-party brand unofficial tributes**: prepend "Unofficial · " to avoid being mistaken for official brand materials
- **User says "no watermark"**: respect it, remove

```jsx
<div
  style={{
    position: "absolute",
    bottom: 24,
    right: 32,
    fontSize: 11,
    color: "rgba(0,0,0,0.4)" /* dark bg: rgba(255,255,255,0.35) */,
    letterSpacing: "0.15em",
    fontFamily: "monospace",
    pointerEvents: "none",
    zIndex: 100,
  }}
>
  Created by Huashu-Design
</div>
```
