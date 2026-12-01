# design-tokens: CSS token architecture examples

### 2.1 Token Tiers
Design a three-tier token architecture (Material 3 model):

**Tier 1: Reference Tokens (primitives)**
Raw values with descriptive names. These are the single source of truth.
```css
/* Reference tokens — the palette */
--ref-color-blue-50: oklch(0.97 0.01 250);
--ref-color-blue-100: oklch(0.93 0.03 250);
--ref-color-blue-200: oklch(0.87 0.06 250);
--ref-color-blue-300: oklch(0.80 0.10 250);
--ref-color-blue-400: oklch(0.70 0.15 250);
--ref-color-blue-500: oklch(0.60 0.20 250);
--ref-color-blue-600: oklch(0.50 0.20 250);
--ref-color-blue-700: oklch(0.40 0.18 250);
--ref-color-blue-800: oklch(0.30 0.14 250);
--ref-color-blue-900: oklch(0.22 0.10 250);
--ref-color-blue-950: oklch(0.15 0.07 250);

--ref-spacing-1: 0.25rem;  /* 4px */
--ref-spacing-2: 0.5rem;   /* 8px */
--ref-spacing-3: 0.75rem;  /* 12px */
--ref-spacing-4: 1rem;     /* 16px */
--ref-spacing-6: 1.5rem;   /* 24px */
--ref-spacing-8: 2rem;     /* 32px */
--ref-spacing-12: 3rem;    /* 48px */
--ref-spacing-16: 4rem;    /* 64px */
--ref-spacing-24: 6rem;    /* 96px */
```

**Tier 2: System Tokens (semantic)**
Purpose-driven names that map to reference tokens. These change between themes.
```css
/* System tokens — semantic meaning */
--sys-color-primary: var(--ref-color-blue-500);
--sys-color-on-primary: var(--ref-color-white);
--sys-color-primary-container: var(--ref-color-blue-100);
--sys-color-surface: var(--ref-color-gray-50);
--sys-color-on-surface: var(--ref-color-gray-900);
--sys-color-error: var(--ref-color-red-500);
--sys-color-success: var(--ref-color-green-500);

--sys-spacing-page-x: var(--ref-spacing-6);
--sys-spacing-card-padding: var(--ref-spacing-4);
--sys-spacing-section-gap: var(--ref-spacing-8);

--sys-text-heading-size: clamp(1.5rem, 1rem + 2vw, 2.5rem);
--sys-text-body-size: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);
```

**Tier 3: Component Tokens (specific)**
Component-specific tokens that map to system tokens.
```css
/* Component tokens — scoped to components */
--button-bg: var(--sys-color-primary);
--button-text: var(--sys-color-on-primary);
--button-radius: var(--ref-radius-md);
--button-padding-x: var(--ref-spacing-4);
--button-padding-y: var(--ref-spacing-2);

--card-bg: var(--sys-color-surface);
--card-radius: var(--ref-radius-lg);
--card-padding: var(--sys-spacing-card-padding);
--card-shadow: var(--sys-shadow-md);
```

### 2.2 Color Token Strategy with oklch

Generate perceptually uniform color scales using oklch:
```css
/* Primary scale — oklch ensures perceptual uniformity */
--ref-color-primary-50:  oklch(0.97 0.02 var(--ref-hue-primary));
--ref-color-primary-100: oklch(0.93 0.04 var(--ref-hue-primary));
--ref-color-primary-200: oklch(0.87 0.08 var(--ref-hue-primary));
--ref-color-primary-300: oklch(0.78 0.12 var(--ref-hue-primary));
--ref-color-primary-400: oklch(0.68 0.17 var(--ref-hue-primary));
--ref-color-primary-500: oklch(0.58 0.21 var(--ref-hue-primary));
--ref-color-primary-600: oklch(0.48 0.20 var(--ref-hue-primary));
--ref-color-primary-700: oklch(0.38 0.17 var(--ref-hue-primary));
--ref-color-primary-800: oklch(0.28 0.13 var(--ref-hue-primary));
--ref-color-primary-900: oklch(0.20 0.09 var(--ref-hue-primary));

/* Relative color syntax for dynamic variations */
--primary-hover: oklch(from var(--sys-color-primary) calc(l + 0.08) c h);
--primary-active: oklch(from var(--sys-color-primary) calc(l - 0.05) c h);
--primary-muted: oklch(from var(--sys-color-primary) l calc(c * 0.3) h);
```

Use `color-mix()` for overlays and state layers:
```css
--state-hover: color-mix(in oklch, var(--sys-color-primary) 8%, transparent);
--state-pressed: color-mix(in oklch, var(--sys-color-primary) 12%, transparent);
--state-focus: color-mix(in oklch, var(--sys-color-primary) 12%, transparent);
```

### 2.3 Theme Switching with light-dark()
```css
:root {
  color-scheme: light dark;

  --sys-color-surface: light-dark(
    var(--ref-color-gray-50),
    var(--ref-color-gray-900)
  );
  --sys-color-on-surface: light-dark(
    var(--ref-color-gray-900),
    var(--ref-color-gray-100)
  );
  --sys-color-border: light-dark(
    var(--ref-color-gray-200),
    var(--ref-color-gray-700)
  );
  --sys-shadow-md: light-dark(
    0 4px 6px oklch(0 0 0 / 0.1),
    0 4px 6px oklch(0 0 0 / 0.4)
  );
}
```

### 2.4 @property Registration for Animatable Tokens
Register custom properties so they can be animated:
```css
@property --sys-color-primary {
  syntax: '<color>';
  inherits: true;
  initial-value: oklch(0.58 0.21 250);
}

@property --button-bg {
  syntax: '<color>';
  inherits: false;
  initial-value: oklch(0.58 0.21 250);
}
```
This enables smooth color transitions that interpolate in oklch space.

### 2.5 Fluid Spacing and Typography
```css
/* Fluid spacing using clamp */
--space-fluid-sm: clamp(var(--ref-spacing-2), 1.5vw, var(--ref-spacing-4));
--space-fluid-md: clamp(var(--ref-spacing-4), 3vw, var(--ref-spacing-8));
--space-fluid-lg: clamp(var(--ref-spacing-8), 5vw, var(--ref-spacing-16));

/* Fluid typography using clamp */
--text-display: clamp(2.5rem, 2rem + 2.5vw, 4.5rem);
--text-h1: clamp(2rem, 1.5rem + 2vw, 3rem);
--text-h2: clamp(1.5rem, 1.25rem + 1.5vw, 2.25rem);
--text-h3: clamp(1.25rem, 1.1rem + 0.75vw, 1.75rem);
--text-body: clamp(1rem, 0.95rem + 0.25vw, 1.125rem);
--text-sm: clamp(0.875rem, 0.85rem + 0.125vw, 0.9375rem);
--text-xs: 0.75rem; /* Fixed — never goes smaller */
```

### 2.6 Motion Tokens
```css
/* Duration scale */
--duration-instant: 0ms;
--duration-fast: 100ms;
--duration-normal: 200ms;
--duration-slow: 300ms;
--duration-deliberate: 500ms;
--duration-page: 400ms;

/* Easing curves */
--ease-default: cubic-bezier(0.4, 0, 0.2, 1);      /* Material standard */
--ease-in: cubic-bezier(0.4, 0, 1, 1);               /* Entering screen */
--ease-out: cubic-bezier(0, 0, 0.2, 1);               /* Leaving screen */
--ease-bounce: cubic-bezier(0.34, 1.56, 0.64, 1);     /* Playful */
--ease-spring: linear(0, 0.009, ..., 1);               /* Spring physics */

/* Composite motion tokens */
--transition-colors: color var(--duration-fast) var(--ease-default),
                     background-color var(--duration-fast) var(--ease-default),
                     border-color var(--duration-fast) var(--ease-default);
--transition-transform: transform var(--duration-normal) var(--ease-out);
--transition-opacity: opacity var(--duration-normal) var(--ease-default);
```

### 2.7 Shadow Tokens with oklch
```css
/* Layered shadows for more natural depth */
--shadow-sm: 0 1px 2px oklch(0 0 0 / 0.05);
--shadow-md: 0 1px 3px oklch(0 0 0 / 0.1),
             0 1px 2px oklch(0 0 0 / 0.06);
--shadow-lg: 0 4px 6px oklch(0 0 0 / 0.07),
             0 2px 4px oklch(0 0 0 / 0.06);
--shadow-xl: 0 10px 15px oklch(0 0 0 / 0.1),
             0 4px 6px oklch(0 0 0 / 0.05);
--shadow-2xl: 0 20px 25px oklch(0 0 0 / 0.15),
              0 8px 10px oklch(0 0 0 / 0.05);

/* Colored shadows for interactive elements */
--shadow-primary: 0 4px 14px oklch(from var(--sys-color-primary) l c h / 0.25);
--shadow-error: 0 4px 14px oklch(from var(--sys-color-error) l c h / 0.25);
```

