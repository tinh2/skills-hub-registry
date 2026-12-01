# e2e: Phase 6 triage categories and fix procedures

1. **TRIAGE** every failure into one of three categories:

   **TEST BUG** (the test is wrong, not the app):
   - Incorrect selector/finder (element exists but test cannot find it)
   - Timing issue (element appears after test timeout)
   - Wrong assertion (testing the wrong thing)
   - Test data collision (data from previous run interferes)
   - Incorrect API URL or request body in test
   FIX: Update the test. Do NOT weaken assertions to make tests pass.

   **APP BUG** (the app is broken):
   - API returns wrong status code
   - API returns wrong response shape
   - Database constraint violation not handled
   - Frontend shows wrong data
   - Navigation goes to wrong page
   - Form validation missing
   - Unhandled error crashes the page
   - Auth check missing on protected endpoint
   FIX: Fix the application code.

   **INFRASTRUCTURE ISSUE:**
   - Backend not running or crashed
   - Database connection lost
   - Port conflict
   - Emulator/simulator crashed
   - Test framework misconfiguration
   FIX: Fix the environment, restart services, re-run.

2. **APPLY FIXES** based on category:

   For TEST BUGS:
   a. Read the failing test and the corresponding app code.
   b. Identify why the test cannot find/verify what it expects.
   c. Update selectors, timing, setup, or assertions.
   d. Do NOT delete tests. Do NOT weaken assertions.

   For APP BUGS:
   a. Read the failing code path end-to-end.
   b. Identify the root cause.
   c. Fix the application code.
   d. If the fix is non-trivial or architectural:
      - For small fixes: fix inline and continue.
      - For complex fixes involving multiple files: note the issue and recommend
        running /iterate after the e2e run completes.
   e. Commit: "fix: [feature] [description of what was broken]"

   For INFRASTRUCTURE ISSUES:
   a. Restart the failed service.
   b. If persistent, check logs for root cause and fix config.
   c. Re-run without changing tests or app code.
