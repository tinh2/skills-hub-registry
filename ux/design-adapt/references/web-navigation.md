# Adaptive Navigation (Web)

### 3.4 Adaptive Navigation (Web)

```css
/* Mobile: bottom tab bar */
.nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  justify-content: space-around;
  padding: 0.5rem;
  background: var(--surface-1);
  border-top: 1px solid var(--border);
  z-index: 10;
}

.nav__label { display: none; }

/* Tablet: side rail */
@media (min-width: 768px) {
  .nav {
    position: fixed;
    top: 0;
    bottom: 0;
    left: 0;
    right: auto;
    width: 72px;
    flex-direction: column;
    justify-content: flex-start;
    padding: 1rem 0;
    gap: 0.5rem;
    border-top: none;
    border-right: 1px solid var(--border);
  }

  .nav__label { display: none; }

  /* Push content right */
  .page { padding-left: 72px; }
}

/* Desktop: expanded sidebar */
@media (min-width: 1024px) {
  .nav {
    width: 240px;
    padding: 1rem;
    align-items: stretch;
  }

  .nav__label {
    display: inline;
    margin-left: 0.75rem;
  }

  .page { padding-left: 240px; }
}
```
