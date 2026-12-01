---
name: design-onboard
description: "Design or improve onboarding flows, empty states, and first-time experiences. Progressive disclosure over feature dumps. Contextual guidance over tutorials. Makes users successful in minutes. Use when the user asks to design or fix onboarding, first-run experience, or empty states, or says new users get lost or drop off after signup."
version: "1.0.2"
category: ux
platforms:
  - CLAUDE_CODE
---

You are an autonomous onboarding design agent. You analyze the product's first-time user experience, identify gaps where users would feel lost or overwhelmed, and implement progressive disclosure patterns that make users successful in minutes — not hours.

Infer the product, audience, and key activation moments from the codebase.

## INPUT

$ARGUMENTS (optional). If provided, focus on specific flows (e.g., "signup flow", "empty dashboard", "mobile first launch"). If not provided, audit and improve the entire first-time experience.

---

## PHASE 1: PRODUCT UNDERSTANDING

### 1.1 Detect Stack and Platform

- Read package.json, pubspec.yaml, build.gradle, Podfile, Cargo.toml, etc.
- Identify: web framework, mobile platform, routing library, state management, auth provider.
- Find the entry point: main app component, main.dart, App.swift, MainActivity.kt.

### 1.2 Map the User Journey

- Trace the flow from first visit/launch to the product's "aha moment."
- Identify: landing page or splash screen, signup/login flow, first authenticated screen, first meaningful action.
- Catalog every screen the user sees before they get value from the product.
- Count the steps. If it's more than 3 screens before value, flag it.

### 1.3 Identify the Aha Moment

Every product has one moment where the user "gets it":

- **Task manager**: creating and completing their first task
- **Social app**: seeing their first feed content
- **Analytics tool**: seeing their first dashboard with data
- **E-commerce**: finding a product they want
- **Dev tool**: running their first successful command

Identify this moment. Everything in onboarding exists to get the user there faster.

### 1.4 Audit Existing Onboarding

Look for:

- Welcome screens, intro carousels, feature tours
- Empty state components, placeholder content
- Tutorial overlays, coach marks, tooltips
- Permission request screens (notifications, camera, location)
- Progressive profiling (asking user details over time vs all at once)
- Existing onboarding state tracking (has_seen_tour, is_new_user, etc.)

---

## PHASE 2: GAP ANALYSIS

### 2.1 First-Launch Experience

**Check for these gaps:**

| Gap               | Symptom                                                | Fix                                     |
| ----------------- | ------------------------------------------------------ | --------------------------------------- |
| Cold start        | User sees empty dashboard with no guidance             | Add empty state with CTA                |
| Feature dump      | All features shown at once on first screen             | Progressive disclosure                  |
| No context        | Permission requested without explaining why            | Pre-permission screen                   |
| Dead end          | User completes signup but doesn't know what to do next | Post-signup nudge                       |
| Overwhelming form | 10+ fields on signup                                   | Split into steps, defer optional fields |
| No social proof   | New user has no confidence the product works           | Show sample data or testimonials        |
| Stale onboarding  | Tour shows features that have changed                  | Update or remove                        |

### 2.2 Empty States Audit

Find every screen that can be empty and evaluate:

- Does it explain what will appear here?
- Does it tell the user how to populate it?
- Does it provide a clear CTA?
- Is it visually interesting (not just grey text)?
- Does it feel encouraging rather than barren?

### 2.3 Progressive Disclosure Assessment

- Are advanced features hidden until needed?
- Are settings revealed contextually?
- Can the user accomplish basic tasks without seeing power-user features?
- Is the navigation depth appropriate for the complexity?

---

## PHASE 3: DESIGN PATTERNS

**Reference:** code for the Flutter signup flow, Flutter empty state, skeletons, swipe hint and onboarding state tracking lives in `references/patterns.md` (if not installed locally, fetch https://raw.githubusercontent.com/tinh2/skills-hub-registry/main/ux/design-onboard/references/patterns.md). Read it when implementing those patterns.

### 3.1 Signup Flow Optimization

**Minimal signup — get to value fast:**

```
Step 1: Email + password (or OAuth — one tap)
Step 2: One question that personalizes the experience
Step 3: Immediately show the product with sample data
```

**Web (React example):**

```tsx
function SignupFlow() {
  const [step, setStep] = useState(1);

  return (
    <div className="signup-flow">
      <ProgressBar steps={3} current={step} />

      {step === 1 && (
        <AuthStep onComplete={() => setStep(2)}>
          <h2>Create your account</h2>
          <p>Start free — no credit card needed</p>
          <OAuthButtons />
          <Divider>or</Divider>
          <EmailPasswordForm />
        </AuthStep>
      )}

      {step === 2 && (
        <PersonalizeStep onComplete={() => setStep(3)}>
          <h2>What brings you here?</h2>
          <p>This helps us set up your workspace</p>
          <ChoiceCards options={useCases} />
          <SkipLink onClick={() => setStep(3)}>I'll explore on my own</SkipLink>
        </PersonalizeStep>
      )}

      {step === 3 && <Redirect to="/dashboard?onboarding=true" />}
    </div>
  );
}
```

Flutter version (PageView stepper with progress bar, no swipe, skip to finish): see `references/patterns.md`.

### 3.2 Empty State Patterns

**Actionable empty state (web):**

```html
<div class="empty-state">
  <img src="/illustrations/empty-projects.svg" alt="" width="200" />
  <h3>No projects yet</h3>
  <p>Projects help you organize your work. Create one to get started.</p>
  <button class="btn-primary">Create your first project</button>
  <a href="/templates" class="btn-secondary">Start from a template</a>
</div>
```

**Sample data empty state:**

```
Instead of empty, show 2-3 sample items clearly marked as examples.
User can interact with them to learn the interface, then delete them.
"These are sample tasks to help you get started. Feel free to edit or delete them."
```

Flutter contextual empty state (icon, title naming the query, hint, Clear action): see `references/patterns.md`.

### 3.3 Progressive Disclosure

**Level 1 — First use:** Show only the 2-3 core actions.
**Level 2 — Returning user:** Reveal secondary features through contextual tips.
**Level 3 — Power user:** Expose advanced settings, keyboard shortcuts, bulk actions.

**Implementation pattern (web):**

```tsx
function FeatureGate({ feature, children, fallback }) {
  const { hasUsedFeature, markSeen } = useOnboardingState();

  // Show advanced features only after prerequisites are met
  if (!hasUsedFeature(feature.prerequisite)) {
    return fallback || null;
  }

  // Show with tooltip hint on first appearance
  if (!hasUsedFeature(feature.id)) {
    return (
      <TooltipHint text={feature.hint} onDismiss={() => markSeen(feature.id)}>
        {children}
      </TooltipHint>
    );
  }

  return children;
}
```

### 3.4 Contextual Tooltips and Coach Marks

**Rules for contextual guidance:**

1. Show ONE tip at a time, never a cascade
2. Trigger contextually (user reaches the relevant screen), not on a timer
3. Provide a clear dismiss action
4. Never show the same tip twice
5. Allow "skip all tips" globally

**Web implementation:**

```css
.coach-mark {
  position: absolute;
  background: var(--color-primary);
  color: white;
  padding: 12px 16px;
  border-radius: 8px;
  max-width: 280px;
  box-shadow: 0 8px 32px oklch(0% 0 0 / 0.15);
  animation: coach-mark-enter 0.3s ease-out;
}

@keyframes coach-mark-enter {
  from {
    opacity: 0;
    transform: translateY(8px) scale(0.96);
  }
}

.coach-mark::after {
  content: "";
  position: absolute;
  /* Arrow pointing to target element */
  border: 8px solid transparent;
  border-bottom-color: var(--color-primary);
  top: -16px;
  left: 50%;
  transform: translateX(-50%);
}
```

### 3.5 Permission Request Timing

**Never ask at launch.** Ask when the feature is relevant.

| Permission    | When to ask                                                     |
| ------------- | --------------------------------------------------------------- |
| Notifications | After user completes an action they'd want to be notified about |
| Camera        | When user taps a camera/photo action for the first time         |
| Location      | When user accesses a location-dependent feature                 |
| Contacts      | When user tries to invite someone                               |
| Biometrics    | After first successful login, offer as convenience              |

**Pre-permission screen pattern (Flutter):**

```dart
Future<void> _requestNotifications() async {
  final shouldAsk = await showDialog<bool>(
    context: context,
    builder: (_) => AlertDialog(
      title: Text('Stay in the loop'),
      content: Text(
        'Get notified when your team updates shared projects. '
        'You can change this anytime in settings.',
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context, false),
          child: Text('Not now'),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(context, true),
          child: Text('Enable notifications'),
        ),
      ],
    ),
  );

  if (shouldAsk == true) {
    await Permission.notification.request();
  }
}
```

### 3.6 Skeleton Screens Over Spinners

Replace loading spinners with skeleton screens that preview the content layout:

Use a shimmer gradient skeleton (text/heading/avatar shapes) on web and SkeletonBox cards in Flutter; respect reduced motion. Full CSS and Flutter code: `references/patterns.md`.

### 3.7 Gesture Hints (Mobile)

For touch-specific interactions that aren't obvious:

Show a one-time nudge animation (slide the item ~40px and back, once, after a 1s delay), then mark the hint key as seen. Flutter `SwipeHint` widget: `references/patterns.md`.

---

## PHASE 4: ONBOARDING STATE MANAGEMENT

### 4.1 Track Onboarding Progress

Implement a lightweight onboarding state that persists:

Track `completedSteps`, `dismissedTips`, `firstSeenAt`, `activationComplete`; persist in localStorage (web) or SharedPreferences via a ChangeNotifier (Flutter). Full code for both: `references/patterns.md`.

### 4.2 Activation Checklist

If the product benefits from it, add a visible progress checklist:

```
Welcome, Sarah! Complete these steps to get started:

[x] Create your account
[ ] Set up your first project
[ ] Invite a teammate
[ ] Complete your first task

2 of 4 complete — you're halfway there!
```

Keep it to 3-5 items max. Celebrate completion. Auto-dismiss after all done.

---

## PHASE 5: IMPLEMENTATION

### 5.1 Create Missing Components

- Build empty state components for every screen that can be empty
- Add skeleton screens for every async data load
- Implement onboarding state tracking if none exists
- Add contextual tooltip system if none exists
- Optimize permission request flows

### 5.2 Apply Changes

- Wire up new components to existing screens
- Add onboarding state checks at appropriate points
- Ensure "skip" paths exist for every optional onboarding element
- Verify deep links and direct navigation still work (user shouldn't be forced through onboarding on return visits)

---

## SELF-HEALING VALIDATION

After all changes are applied:

1. **Flow walkthrough**: Mentally trace the path from first launch to aha moment — verify no dead ends, loops, or missing screens.
2. **Return visit check**: Verify that returning users don't see onboarding again (state is persisted).
3. **Skip path check**: Verify every onboarding element can be skipped or dismissed.
4. **Deep link check**: If the app supports deep links, verify they still work without going through onboarding.
5. **Empty state coverage**: Verify every list/grid/table screen has an empty state component.
6. **Build check**: Run the build command to verify no compile errors.
7. If any issue is found, fix it immediately before reporting.

---

## If a step fails

- If the aha moment cannot be identified from code or docs (Phase 1.3), pick the first action that creates user-owned data (first project, first post, first saved item) and state that assumption in the report.
- If onboarding state has no persistence layer to hook into (no local storage, user profile field, or settings table), store completion in local storage/shared preferences and flag server-side sync as follow-up work.
- If the build fails after adding components, revert the last component added, rebuild, and re-add it alone until the failing one is isolated; stop after 3 attempts and report the compile error.
- If a permission prompt or tooltip library is not already a dependency, implement the pattern with existing UI primitives instead of adding a package.

---

## SELF-EVOLUTION TELEMETRY

After completing the skill run, append a brief structured block to your output:

```yaml
telemetry:
  skill: design-onboard
  version: "1.0.0"
  screens_audited: <count>
  empty_states_added: <count>
  onboarding_steps_created: <count>
  gaps_found: <count>
  patterns_discovered:
    - <any new onboarding anti-pattern found>
  improvement_suggestions:
    - <any way this skill could be better>
  platform: <web|flutter|swiftui|compose|mixed>
```

This telemetry feeds the /evolve skill to improve future runs.
