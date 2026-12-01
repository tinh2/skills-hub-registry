# design-normalize: color-replacement-examples

**CSS / SCSS:**
```css
/* Before */
.header { background: #3b82f6; color: #ffffff; }
.card { border: 1px solid #e5e7eb; }

/* After */
.header { background: var(--sys-color-primary); color: var(--sys-color-on-primary); }
.card { border: 1px solid var(--sys-color-border); }
```

**Tailwind:**
```html
<!-- Before -->
<div class="bg-[#3b82f6] text-white">

<!-- After -->
<div class="bg-primary text-on-primary">
```

**Flutter:**
```dart
// Before
Container(color: Color(0xFF3B82F6))
Text('Hello', style: TextStyle(color: Colors.grey[700]))

// After
Container(color: Theme.of(context).colorScheme.primary)
Text('Hello', style: TextStyle(color: Theme.of(context).colorScheme.onSurface))
```

### 3.2 Color with Opacity
Handle opacity variations using modern CSS:
```css
/* Before */
background: rgba(59, 130, 246, 0.1);

/* After (oklch) */
background: oklch(from var(--sys-color-primary) l c h / 0.1);

/* After (color-mix) */
background: color-mix(in oklch, var(--sys-color-primary) 10%, transparent);
```

### 3.3 Modernize Color Space
If the project is migrating to oklch:
```css
/* Before */
--color-primary: #3b82f6;
--color-primary-hover: #2563eb;

/* After */
--color-primary: oklch(0.60 0.20 250);
--color-primary-hover: oklch(from var(--color-primary) calc(l - 0.05) c h);
```

### 3.4 Theme Switching Normalization
If the project has dark mode, normalize to use `light-dark()`:
```css
/* Before — duplicate custom properties */
:root { --bg: #ffffff; --text: #1a1a1a; }
[data-theme="dark"] { --bg: #1a1a1a; --text: #ffffff; }

/* After — light-dark() */
:root {
  color-scheme: light dark;
  --bg: light-dark(oklch(1 0 0), oklch(0.13 0 0));
  --text: light-dark(oklch(0.13 0 0), oklch(0.95 0 0));
}
```
