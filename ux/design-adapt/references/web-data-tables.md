# Adaptive Data Tables (Web)

### 3.5 Adaptive Data Tables

```css
/* Table container for horizontal scroll on narrow screens */
.table-container {
  container-name: table;
  container-type: inline-size;
  overflow-x: auto;
}

/* Wide: standard table */
@container table (min-width: 600px) {
  .table {
    display: table;
    width: 100%;
  }
}

/* Narrow: card-style layout */
@container table (max-width: 599px) {
  .table,
  .table thead,
  .table tbody,
  .table tr,
  .table td {
    display: block;
  }

  .table thead { display: none; }

  .table tr {
    padding: 1rem;
    margin-bottom: 1rem;
    border: 1px solid var(--border);
    border-radius: 0.5rem;
  }

  .table td {
    display: flex;
    justify-content: space-between;
    padding: 0.25rem 0;
  }

  .table td::before {
    content: attr(data-label);
    font-weight: 600;
    color: var(--text-2);
  }
}
```
