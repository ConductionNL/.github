# Frontend Pattern Adherence + API/Browser Testing

Reference content extracted from per-change Steps 7 (Coherence: frontend gates) and 8 (API + browser testing). The procedural steps live in [SKILL.md](../SKILL.md) — this file holds the long-form commands and templates.

---

## Mechanical gates

Run once per verify, on every change. The runner is the single implementation of every gate (it delegates to the `conduction/hydra-gates` package); this reference used to carry four hand-rolled greps for gates 10 to 13 (initial-state, admin-in-router, NcSelect labels, modal isolation), which was a second implementation that could drift from the one CI runs. Those greps are gone; the runner reports the same gates with their real messages.

`{HYDRA}` is the hydra checkout that holds this skill (`.claude/skills/opsx-verify/../../..`). `{app}` is the app's repo root.

### 1. Read the record first

```bash
source {HYDRA}/scripts/lib/verification-record.sh
if verification_record_green {app} hydra-gates; then
    echo "gates: SKIPPED: unchanged since green (see the line above); citing the record"
fi
```

`verification_record_green` exits 0 only when the newest `hydra-gates` record is exit 0 for the exact tree `{app}` is on (HEAD plus uncommitted diff plus untracked files). When it does, the printed `recorded:hydra-gates@<state_id>` line is the verdict: report it, do not run the gates again. Anything else (no record, red record, another tree) falls through to step 2.

### 2. Run the gates, diff-scoped, and record the result

```bash
bash {HYDRA}/scripts/run-hydra-gates.sh --scope-to-diff --base origin/development {app} | tee /tmp/opsx-verify-gates.log
rc=${PIPESTATUS[0]}
verification_record_write {app} opsx-verify hydra-gates "${rc}" /tmp/opsx-verify-gates.log
```

Or, when the change also touched PHP or frontend files and the build tools are installed, the diff check runs the gates plus phpcs, phpstan, the unit tests of touched classes, eslint and stylelint on changed files only:

```bash
{HYDRA}/scripts/diff-check.sh --json /tmp/opsx-verify-diff-check.json {app}
```

### 3. Turn the output into findings

- Each `[gate-N] <name>: FAIL` line: add CRITICAL "<name> (gate-N): <the runner's message>" with the file:line the runner printed as the recommendation. ADR-004 hard rules (gates 10 to 13) are among these; they need no special handling.
- Each `[gate-N] <name>: WARNING` line: add WARNING with the same shape.
- Exit code 99: add CRITICAL "gate runner could not run"; this is a configuration error, never a pass.
- The `COVERAGE:` line states how many gates were declared and how many reported; if they differ, add WARNING naming the gates that did not report.
- A `[diff-check] RED` summary: one CRITICAL per tool with NEW findings (listed with file:line); INHERITED findings are reported as a single SUGGESTION, not fixed here.

---

## API Testing

### a. Discover endpoints

Read `{app}/appinfo/routes.php` to find endpoints affected by this change. Cross-reference with the specs to identify which endpoints should exist.

### b. Test CRUD operations

For each affected resource endpoint, test with curl:

```bash
# CREATE
curl -s -u admin:admin -X POST -H "Content-Type: application/json" \
  -d '{"name":"Verify Test"}' http://nextcloud.local/index.php/apps/{app}/api/{resource}
# Returns 201 with created object including id

# READ
curl -s -u admin:admin http://nextcloud.local/index.php/apps/{app}/api/{resource}/{id}
# Returns 200 with full object; 404 for non-existent

# LIST
curl -s -u admin:admin http://nextcloud.local/index.php/apps/{app}/api/{resource}
# Returns 200 with array and pagination metadata

# UPDATE
curl -s -u admin:admin -X PUT -H "Content-Type: application/json" \
  -d '{"name":"Updated"}' http://nextcloud.local/index.php/apps/{app}/api/{resource}/{id}

# DELETE
curl -s -u admin:admin -X DELETE http://nextcloud.local/index.php/apps/{app}/api/{resource}/{id}
```

### c. Verify against spec scenarios

For each GIVEN/WHEN/THEN scenario in the specs, craft a curl request that exercises it. Check response codes, payloads, and error messages match expectations.

### d. NLGov compliance spot-check

Verify the basics:
- URLs use lowercase plural nouns with hyphens
- Collections include pagination metadata (`total`, `page`, `pages`)
- Error responses include `message` or `detail` field with proper HTTP status
- `Content-Type: application/json` on all responses

### e. Add findings

CRITICAL (endpoint broken/missing), WARNING (non-compliant), or SUGGESTION (improvement).

---

## Browser Testing

### a. Set up browser session

Use `browser-1` tools (`mcp__browser-1__*`):

```
1. browser_resize → width: 1920, height: 1080
2. browser_navigate → http://nextcloud.local/index.php/apps/{app}
3. If redirected to login:
   - browser_fill_form with username: admin, password: admin
   - Submit the form
4. browser_snapshot → confirm app loaded
```

### b. Test spec scenarios via browser

For each GIVEN/WHEN/THEN scenario from the specs:
- **GIVEN**: Navigate to the correct page, verify precondition state
- **WHEN**: Perform the action using `browser_click`, `browser_type`, `browser_fill_form`
- **THEN**: `browser_snapshot` to verify expected outcome, `browser_take_screenshot` with filename: `test-results/verify/{change-name}-{scenario-slug}.png`

### c. Monitor for errors during testing

- `browser_console_messages` (level: "error") after each action
- `browser_network_requests` to catch failed API calls (4xx/5xx)

### d. Test core flows relevant to the change

- CRUD: Create → verify in list → update → verify change → delete → verify removed
- Navigation: sidebar links, back/forward, deep linking
- Forms: required field validation, success feedback, cancel behavior
- Loading/error states: indicators, empty states, error messages

### e. Add findings

With screenshot evidence. CRITICAL for broken flows, WARNING for degraded UX, SUGGESTION for polish.
