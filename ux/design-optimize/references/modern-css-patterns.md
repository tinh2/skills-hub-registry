# design-optimize: modern-css-patterns

### 3.1 Scroll-Driven Animations (Replace IntersectionObserver + rAF)
Replace JavaScript scroll handlers with CSS scroll-driven animations:

```css
/* Before: JS IntersectionObserver + classList toggle for fade-in */
/* After: Pure CSS scroll-driven animation */
.fade-in-on-scroll {
  animation: fade-in linear both;
  animation-timeline: view();
  animation-range: entry 0% entry 100%;
}

@keyframes fade-in {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Parallax headers */
.parallax-hero {
  animation: parallax linear;
  animation-timeline: scroll();
  animation-range: 0% 50%;
}

@keyframes parallax {
  from { transform: translateY(0); }
  to { transform: translateY(-100px); }
}

/* Progress bar tied to scroll */
.reading-progress {
  animation: grow-width linear;
  animation-timeline: scroll();
}

@keyframes grow-width {
  from { transform: scaleX(0); }
  to { transform: scaleX(1); }
}
```

### 3.2 View Transitions (Replace SPA Transition Libraries)
Replace page transition libraries (Framer Motion AnimatePresence, React Transition Group) with the View Transitions API:

```css
/* Opt in to view transitions */
@view-transition {
  navigation: auto;
}

/* Default cross-fade for all transitions */
::view-transition-old(root) {
  animation: fade-out 200ms ease-out;
}
::view-transition-new(root) {
  animation: fade-in 200ms ease-in;
}

/* Named transitions for specific elements */
.card-image {
  view-transition-name: card-hero;
}

/* Custom animation for named elements */
::view-transition-old(card-hero) {
  animation: scale-down 300ms ease-out;
}
::view-transition-new(card-hero) {
  animation: scale-up 300ms ease-out;
}
```

For SPA frameworks:
```typescript
// React / Next.js
function navigateWithTransition(url: string) {
  if (!document.startViewTransition) {
    router.push(url);
    return;
  }
  document.startViewTransition(() => router.push(url));
}
```

### 3.3 Popover API (Replace Modal/Tooltip Libraries)
```html
<!-- Replace custom modal implementations -->
<button popovertarget="my-dialog">Open</button>
<div id="my-dialog" popover>
  <h2>Dialog content</h2>
  <button popovertarget="my-dialog" popovertargetaction="hide">Close</button>
</div>
```

```css
/* Popover animations with @starting-style */
[popover] {
  opacity: 1;
  transform: scale(1);
  transition: opacity 200ms, transform 200ms, display 200ms allow-discrete;

  @starting-style {
    opacity: 0;
    transform: scale(0.95);
  }
}

[popover]:not(:popover-open) {
  opacity: 0;
  transform: scale(0.95);
}
```

### 3.4 CSS Anchor Positioning (Replace Floating UI / Popper)
```css
/* Tooltip with anchor positioning */
.trigger {
  anchor-name: --trigger;
}

.tooltip {
  position: fixed;
  position-anchor: --trigger;
  top: anchor(bottom);
  left: anchor(center);
  translate: -50% 8px;

  /* Auto-flip if near viewport edge */
  position-try-fallbacks: flip-block, flip-inline;
}
```

### 3.5 @starting-style (Replace Entry Animation JS)
```css
/* Animate element on DOM insertion — no JS needed */
dialog[open] {
  opacity: 1;
  transform: translateY(0);
  transition: opacity 300ms, transform 300ms;

  @starting-style {
    opacity: 0;
    transform: translateY(20px);
  }
}
```
