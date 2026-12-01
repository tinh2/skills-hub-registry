# Design harden: code patterns

## 2.1 Error Boundaries (React)

```tsx
  // Granular error boundary with recovery
  <ErrorBoundary
    fallback={({ error, resetErrorBoundary }) => (
      <ErrorFallback
        message="Something went wrong loading this section."
        onRetry={resetErrorBoundary}
      />
    )}
  >
    <FeatureComponent />
  </ErrorBoundary>
```

## 2.2 Async Error Handling

```typescript
  async function fetchWithRetry(fn: () => Promise<T>, maxRetries = 3): Promise<T> {
    for (let i = 0; i < maxRetries; i++) {
      try { return await fn(); }
      catch (e) {
        if (i === maxRetries - 1 || !isTransient(e)) throw e;
        await sleep(Math.pow(2, i) * 1000);
      }
    }
  }
```

## 3.1 Skeleton Screens (Not Spinners)

```tsx
  // Bad: generic spinner
  {isLoading && <Spinner />}

  // Good: content-shaped skeleton
  {isLoading && (
    <div class="card-skeleton">
      <div class="skeleton-image" />
      <div class="skeleton-line w-3/4" />
      <div class="skeleton-line w-1/2" />
    </div>
  )}
```

## 3.1 Skeleton Screens (Not Spinners)

```css
  .skeleton {
    background: linear-gradient(
      90deg,
      oklch(0.92 0 0) 25%,
      oklch(0.96 0 0) 50%,
      oklch(0.92 0 0) 75%
    );
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
  }
  @keyframes shimmer {
    from { background-position: 200% 0; }
    to { background-position: -200% 0; }
  }
```

## 3.4 Optimistic Updates

```typescript
  // Optimistic: update cache immediately, revert on error
  const previousData = queryClient.getQueryData(key);
  queryClient.setQueryData(key, optimisticData);
  try {
    await mutation(data);
  } catch {
    queryClient.setQueryData(key, previousData);
    showToast("Failed to save. Please try again.");
  }
```

## 4.1 Empty State Design

```tsx
  <EmptyState
    icon={<SearchIcon />}
    title="No results found"
    description="Try adjusting your filters or search terms."
    action={<Button onClick={clearFilters}>Clear filters</Button>}
  />
```

## 5.1 Text Overflow Handling

```css
  /* Single line truncation */
  .truncate {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  /* Multi-line clamp */
  .line-clamp-3 {
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
```

## 5.3 Word Break Handling

```css
  .user-content {
    overflow-wrap: break-word;
    word-break: break-word;
    hyphens: auto;
  }
```

## 6.1 String Externalization

```typescript
  // Bad: "Welcome " + userName + "!"
  // Good: t("welcome", { name: userName })
```

## 6.2 RTL Support Readiness

```css
  /* Physical (breaks RTL) */
  margin-left: 16px;
  padding-right: 8px;
  text-align: left;

  /* Logical (RTL-safe) */
  margin-inline-start: 16px;
  padding-inline-end: 8px;
  text-align: start;
```

## 8.4 Touch Target Sizing

```css
  .small-button::before {
    content: '';
    position: absolute;
    inset: -8px;
  }
```
