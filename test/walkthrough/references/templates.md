# Walkthrough templates

## Test helpers (integration_test/helpers/)

**app_launcher.dart** — Starts the app with test configuration:
```dart
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:<app>/main.dart' as app;

Future<void> launchApp(WidgetTester tester) async {
  app.main();
  await tester.pumpAndSettle(const Duration(seconds: 3));
}
```

**interaction_helpers.dart** — Reusable test actions:
- `tapByKey(tester, key)` — Find by Key, tap, pumpAndSettle
- `tapByText(tester, text)` — Find by text, tap, pumpAndSettle
- `tapByIcon(tester, icon)` — Find by icon, tap, pumpAndSettle
- `tapByType(tester, type)` — Find by widget type, tap, pumpAndSettle
- `enterText(tester, key, text)` — Find field, enter text
- `scrollUntilVisible(tester, finder, scrollable)` — Scroll to find widget
- `swipeLeft(tester, finder)` — Swipe dismiss/action
- `pullToRefresh(tester, listFinder)` — Pull down to refresh
- `longPress(tester, finder)` — Long press for context menu
- `waitForWidget(tester, finder, {timeout})` — Poll until widget appears
- `verifySnackbar(tester, text)` — Check snackbar message
- `verifyDialog(tester, titleText)` — Check dialog appeared
- `dismissDialog(tester)` — Tap outside or press back
- `takeScreenshot(binding, name)` — Capture screenshot on failure

**auth_helpers.dart** — If the app has authentication:
- `signUp(tester, {email, password, name})` — Complete sign-up flow
- `signIn(tester, {email, password})` — Complete sign-in flow
- `signOut(tester)` — Complete sign-out flow
- `ensureAuthenticated(tester)` — Sign in if not already

## Report template

# App Walkthrough Report

### Environment
- Device: [simulator/emulator name and OS version]
- Host OS: [macOS / Linux]
- Backend: [running on port X / Firebase emulator / not applicable]
- Flutter: [version]
- App: [name from pubspec.yaml]

### App Surface Discovered

- Screens: [count]
- Routes: [count]
- Tappable elements: [count]
- Forms: [count]
- User flows identified: [count]

### Test Results Summary

| Category | Tests | Pass | Fail | Error | Timeout |
|----------|-------|------|------|-------|---------|
| Widget Tests | N | N | N | N | N |
| Integration Tests | N | N | N | N | N |
| **Total** | **N** | **N** | **N** | **N** | **N** |

### Flow-by-Flow Results

| # | Flow | Status | Iterations to Fix | Root Cause (if failed) |
|---|------|--------|-------------------|----------------------|

### Bugs Found & Fixed

For each bug:
- **What:** [description]
- **Where:** [file:line]
- **Root cause:** [why it happened]
- **Fix:** [what was changed]
- **Commit:** [hash]
- **Fixed by:** [direct fix / `/iterate`]

### Unresolved Issues

Issues that could not be fixed within 5 iterations:
- **What:** [description]
- **Why unresolved:** [complexity, architectural issue, external dependency, etc.]
- **Recommended skill:** `/iterate-review` or `/analyze` with specific target

### Coverage

- Overall: [X%]
- Screens: [X%]
- Services: [X%]
- Models: [X%]
- Untested critical paths: [list]

### Stability Assessment

Rate the app:
- **ROCK SOLID** — All flows pass, no crashes, all edge cases handled.
- **STABLE** — Core flows pass, minor edge case issues remain.
- **FRAGILE** — Core flows have issues. Needs more work.
- **BROKEN** — Multiple core flows fail. Significant rework needed.
