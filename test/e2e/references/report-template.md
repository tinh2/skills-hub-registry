# e2e: Phase 8 report template

````markdown
## E2E Test Report

### Environment
- Project type: [FULLSTACK / BACKEND_ONLY / FRONTEND_ONLY / MOBILE_ONLY]
- Backend: [framework] running on [port] / [not applicable]
- Frontend: [framework] running on [port] / [simulator/emulator]
- Database: [type] [connection status]
- Test frameworks: [list all used]

### Stack Detected
- Backend: [language + framework + ORM + database]
- Frontend: [framework + state management + routing]
- Auth: [method]
- Existing test infrastructure: [what was found]
- New test infrastructure: [what was installed/created]

### Application Surface Discovered
- API endpoints: [count]
- Frontend pages/screens: [count]
- Forms: [count]
- User flows identified: [count]
- Interactive elements cataloged: [count]
- Pre-existing tests: [count] ([passing count] passing)

### Test Generation Summary

| Category | Tests Generated | From Existing | Total |
|----------|----------------|---------------|-------|
| Backend API (happy path) | N | N | N |
| Backend API (validation) | N | N | N |
| Backend API (auth) | N | N | N |
| Backend API (edge cases) | N | N | N |
| Frontend (page rendering) | N | N | N |
| Frontend (forms) | N | N | N |
| Frontend (navigation) | N | N | N |
| Frontend (user flows) | N | N | N |
| Integration (vertical slice) | N | N | N |
| Integration (cross-feature) | N | N | N |
| **Total** | **N** | **N** | **N** |

### Test Results Summary

| Category | Tests | Pass | Fail | Error | Iterations to Fix |
|----------|-------|------|------|-------|-------------------|
| Backend API | N | N | N | N | N |
| Frontend UI | N | N | N | N | N |
| Integration | N | N | N | N | N |
| Pre-existing | N | N | N | N | N |
| **Total** | **N** | **N** | **N** | **N** | -- |

### Bugs Found & Fixed

For each bug:
- **What:** [description]
- **Where:** [file:line]
- **Category:** APP BUG / TEST BUG
- **Root cause:** [why it happened]
- **Fix:** [what was changed]
- **Commit:** [hash]
- **Iteration:** [which fix iteration]

### Unresolved Issues

Issues that could not be fixed within 5 iterations:
- **What:** [description]
- **Category:** APP BUG / TEST BUG / INFRASTRUCTURE
- **Why unresolved:** [complexity, architectural issue, external dependency, etc.]
- **Recommended action:** [specific skill or manual step]

### Coverage by Feature Area

| Feature | API Tests | UI Tests | Integration Tests | Pre-existing | Functional Coverage |
|---------|-----------|----------|-------------------|-------------|-------------------|
| Auth | Y/N | Y/N | Y/N | Y/N | X% |
| [Feature 1] | Y/N | Y/N | Y/N | Y/N | X% |
| [Feature 2] | Y/N | Y/N | Y/N | Y/N | X% |

Line coverage (if measurable):
- Backend: X%
- Frontend: X%
- Overall: X%

### Untested Critical Paths

List any critical paths that could not be tested:
- [Path] -- [reason: requires external service, needs manual trigger, etc.]
````
