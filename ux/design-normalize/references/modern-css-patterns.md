# design-normalize: modern-css-patterns

### 7.3 Container Query Migration
Where appropriate, replace media queries with container queries for component-level responsiveness:
```css
/* Before — media query in a component */
.card-grid { display: grid; gap: 16px; grid-template-columns: 1fr; }
@media (min-width: 768px) {
  .card-grid { grid-template-columns: repeat(2, 1fr); }
}

/* After — container query (responsive to container, not viewport) */
.card-grid-container { container-type: inline-size; }
.card-grid { display: grid; gap: var(--ref-spacing-4); grid-template-columns: 1fr; }
@container (min-width: 600px) {
  .card-grid { grid-template-columns: repeat(2, 1fr); }
}
@container (min-width: 900px) {
  .card-grid { grid-template-columns: repeat(3, 1fr); }
}
```

### 7.4 :has() for Contextual Styling
Use `:has()` to eliminate JavaScript-based conditional classes:
```css
/* Before — JS toggles a class */
/* document.querySelector('.form-group').classList.toggle('has-error', !!error) */
.form-group.has-error .input { border-color: red; }

/* After — pure CSS */
.form-group:has(.input:invalid) .input {
  border-color: var(--sys-color-error);
}

.form-group:has(.input:focus) .label {
  color: var(--sys-color-primary);
}
```
