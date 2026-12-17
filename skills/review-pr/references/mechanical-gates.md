# Mechanical Gates Against PR Diff

Full protocol for Step 16. Runs every hydra-gate against the PR head SHA, scoped to the
PR's diff. Pre-flags deterministic findings so the analysis subagent in Step 19 can focus
on semantic issues.

**Gate inventory (17 as of 2026-06-09)**: see [hydra-gates SKILL.md](https://codeberg.org/Conduction/hydra/src/branch/main/.claude/skills/hydra-gates/SKILL.md) for the canonical list. The skill `Step 16` only cares about the exit code and the per-gate FAIL lines — the gate set itself can grow without breaking this skill.

---

## Why pre-flag mechanically?

The agent is good at semantic analysis but inconsistent on syntactic checks (regex-style
scans for forbidden patterns, attribute presence, label props, file location). The gate
script gets this right deterministically — let it. Brief the agent NOT to re-discover the
same findings (see [analysis-brief.md](analysis-brief.md)).

---

## Command

For each PR in `{PR_LIST}` (run **sequentially**, not parallel — the git worktrees use the
same clone):

```bash
bash scripts/run-gates-on-pr.sh \
    {OWNER} {REPO} {PR_NUMBER} {BASE_REF} \
    > /tmp/pr-{PR_NUMBER}-gates.log 2>&1
GATES_EXIT=$?
```

---

## Outcomes

| Exit | Meaning | Action |
|------|---------|--------|
| `0` | All gates passed | Set `{PR_MAP}[PR_NUMBER].gateFindings = []` and `gateStatus = "passed"` |
| `1`–`N` | That many gates failed (N = current gate count) | Parse `[gate-N] <name>: FAIL — <reason>` lines from the log; per-gate detail is in `/tmp/hydra-gate-<name>.log`. Store as `gateFindings: [{n, name, reason, file_lines, fix_skill}]`, set `gateStatus = "failed"` |
| `97` | Worktree creation failed | `gateStatus = "skipped"`, note in brief; do NOT block |
| `98` | Could not fetch PR head | `gateStatus = "skipped"`, note in brief |
| `99` | CWD is not a clone of `{OWNER}/{REPO}` | `gateStatus = "skipped"`, note in brief; suggest user run review-pr from inside a clone |

---

## Protected gate list — failures force `REQUEST_CHANGES`

These are security / ADR-004 hard-rule violations, non-negotiable in any strictness mode:

- Gate 5 — route-auth (NC middleware reachability)
- Gate 7 — no-admin-IDOR (OWASP A01)
- Gate 8 — unsafe-auth-resolver (CWE-863 fail-open)
- Gate 9 — semantic-auth (annotation/body mismatch)
- Gate 10 — initial-state (CSP-hardened breakage + ADR-004)
- Gate 11 — admin-router (security regression)
- Gate 12 — nc-input-labels (WCAG 2.2 AA SC 1.3.1 / 4.1.2)
- Gate 13 — modal-isolation (ADR-004)
- Gate 30 — public-monitoring (silently 401s for Prometheus / kubelet — production-monitoring regression)
- Gate 31 — img-alt (WCAG 2.2 AA SC 1.1.1 — missing `alt` on `<img>` in Vue templates)
- Gate 32 — semantic-controls (WCAG 2.2 AA SC 2.1.1 / 4.1.2 — `<div @click>` without role/tabindex/keydown handler)

Failures on the unprotected list (1, 2, 3, 4, 6, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 33, 34, 35, 36, 37) still surface as 🔴 blockers
in the analysis brief, but Step 25's strictness rules apply normally — they're hygiene /
inherited-debt class. Gates 28 (license-triangle) and 29 (gitignore-then-commit) are
ship-as-merge-overhead findings: legal artifact + cache-files leakage. Worth flagging
explicitly in the verdict body but not auto-blocking.

---

## Workflow-file `branches:` changes — read the called workflow first

Whenever a PR touches `.github/workflows/*.yml` and modifies `on.pull_request.branches:`
(or `on.push.branches:`), do NOT reflex-flag "scope reduction / broken protection"
without first reading the *called* workflow. `branches:` at the caller describes
**where the workflow fires**, not **what is protected**:

- **Promotion-path gate** (e.g. `branch-protection.yml` enforcing dev → beta → main
  source-branch restrictions) — belongs on `[main, beta]` only. Running it on PRs
  targeting `development` is nonsensical (that's where feature branches land, no
  source restriction applies).
- **Quality-check workflow** (tests, lint, coverage) — belongs on every branch that
  ships. Removing `development` from that list IS a scope regression.

Both live under the same field name but mean opposite things. Verify:

```bash
gh api "repos/{caller-org}/.github/contents/.github/workflows/{name}?ref=main" \
    --jq '.content' | base64 -d
```

**Signal shortcut for fleet-standardization PRs**: if 19/20 sibling repos in the same
rollout already have the "narrower" list and one outlier is being aligned to it, the
outlier is the drift and the "narrowing" is intentional harmonization. Do not post
the finding without first fetching the called workflow to confirm gate semantics.
Observed 2026-08-03 on openconnector#1113 (misdirected 🟡 on branch-protection.yml
narrowing that was correctly aligned to fleet standard).

---

## Service-layer authorization mutation — cross-caller impact audit

When a PR moves an authorization check FROM the controller boundary INTO a shared
service method — e.g. `if (!$permissionHandler->hasPermission(...)) throw
NotAuthorizedException` inside `AggregationRunner::run()` — the controller path
benefits, but every OTHER caller of that service inherits the new auth requirement
implicitly. Callers that catch `\Throwable` or `RuntimeException` now silently disable
their code path for non-permission-holding actors.

**Detection workflow**:

```bash
# 1. Which service methods gained a new auth check in this PR?
git diff <base>..HEAD -- lib/Service/ \
  | grep -E "^\+" | grep -E "hasPermission|isAdmin|requireAdmin|NotAuthorizedException" \
  | head -20

# 2. For each such method (e.g. AggregationRunner::run), find every caller:
grep -rn "->run(" lib/ | grep -v vendor/

# 3. For each caller, check whether the surrounding context catches exceptions:
grep -B5 -A5 "->run(" <file>.php | grep -E "catch.*\\\\Throwable|catch.*RuntimeException"
```

For each caller with an exception-swallow context, the auth check now silently
disables that code path. Concrete impact patterns:

- **Report/render caller catches `\Throwable`, returns `null`** → viewer sees blank
  widget instead of "access denied" error.
- **Background listener catches everything, logs-and-continues** → notifications
  silently disable for actors without the new permission.
- **CLI command catches broadly** → operator sees "0 records processed" success
  message on a run that never ran.

**Suggested fix shapes** (post in the inline comment):

1. Add a service-mode parameter (`$systemActor = true` for internal callers) so the
   runner skips the user-context check explicitly.
2. Keep the gate in the service, but document the silent-failure behaviour in the
   method PHPDoc AND add a test pinning it as intentional.
3. Move the gate back to the controller boundary; service callers don't inherit it.

Do NOT accept "we'll fix the silent-failure regression in a follow-up" — the regression
is live the moment this PR merges. Post as 🔴 blocker in Standard mode when at least
one call site swallows and the surrounding logic depends on the return value.

Also flag the sibling anti-pattern: `catch (\Throwable) { return null; }` OR `catch
(\Throwable) { return true; }` inside an auth resolver. Hydra gate-8
(`unsafe-auth-resolver`) only catches `return null` — the `return true` shape (silently
preserving legacy default on failure) is functionally identical for security purposes.
Post manually as 🔴 when the gate stays green on this shape; observed on
openregister#1440 `MagicRbacHandler::resolveInheritFromPublic`.
