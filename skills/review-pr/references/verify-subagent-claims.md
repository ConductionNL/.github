# Verify Subagent Load-Bearing Claims (Step 20)

Mandatory verification pass after Step 19 delivers subagent findings, before Step 21 presents them. Applies only to findings of severity `blocker` — concerns and minors follow normal flow.

## Why

Subagents are good at semantic analysis but occasionally posit false facts with high confidence. The classic failure mode: a claim like *"file X is not imported anywhere"* that turns out to be wrong because the file loads via a mechanism the subagent's grep didn't cover.

Reference case (2026-07-02): opencatalogi PR #80 round-2 review. The subagent claimed `css/main.css` was orphan — not imported from `src/main.js`, not referenced by any `Util::addStyle` call, no auto-loading convention. Blocker posted as a 🔴 concrete recommendation. Orchestrator caught the false alarm before posting by grepping `templates/*.php` for `Util::addStyle('opencatalogi', 'main')` — the loader was on line 14 of `templates/index.php`. The PR would have received a confidently-wrong blocker without the verify step.

## The check

For each finding in `{PR_MAP}[PR_NUMBER].findings` where `severity === "blocker"`:

1. **Extract the load-bearing factual claim.** The claim is the ONE sentence that must be true for the blocker to hold. Examples:
   - *"css/main.css is not imported anywhere in the codebase"* → verify by grep across `src/`, `templates/`, `lib/`, `webpack.config*`.
   - *"the endpoint returns HTTP 500 on scope-mismatch because DoesNotExistException isn't caught"* → verify by reading NC middleware for auto-translation.
   - *"gate-12 will fail on this NcSelect because the arrow function truncates the regex"* → verify by running the gate's actual regex against the file.

2. **Run the orthogonal verifier.** A different grep / read / gate-execution than the subagent used. If the subagent grepped `src/`, verify by grepping `lib/` and `templates/`. If the subagent read documentation, verify by executing the actual code path.

3. **If verification refutes the claim** → downgrade the finding:
   - **Blocker → dropped**: log a note in `{PR_MAP}[PR_NUMBER].verifyLog` explaining what refuted the claim. Do NOT post the finding.
   - **Blocker → concern**: if verification shows the claim is partially true (e.g. the file IS unusual, just not orphan), downgrade severity and rewrite the body to reflect the verified truth.
   - **Blocker holds**: log the verification result inline in the comment body (`Verified: <specific check>`) so the author sees the orchestrator did the work.

4. **Update `{PR_MAP}[PR_NUMBER].verifyLog`** with `{finding_id, claim, verifier_command, result, action_taken}` for audit.

## When to skip

- Findings on files whose provenance is obvious from the diff itself (e.g. "this new file is empty" — the diff shows it).
- Findings that reference well-established Hydra conventions (SPDX headers, existing gate output) — those are already mechanically verified.
- Concerns and minors — verification is only mandatory for blockers.
- **Subagent already showed its work.** When the finding body includes a `Verification:` (or `Verified:` / `verification:`) line naming the exact command it ran AND that command passes the reusable-verifier test below. Skip the re-verification pass; trust the cited command. Copy the verifier line into the eventual comment body as-is. Verified 2026-08-28 on ConductionNL/hydra#628 — every blocker-adjacent finding cited its verifier inline; re-verification added ~10 min for zero downgrade actions.

Do NOT skip when the finding body claims something *without* a verifier command, or when the cited command fails the test below. Those still need Step 20.

## The reusable-verifier test

A cited command short-circuits re-verification when **all three** hold:

1. **Deterministic** — re-running it now produces the same output, byte for byte.
2. **Read-only** — it mutates no file, no branch, and no forge state.
3. **No third-party network** — local, or the forge API, and nothing else.

This is a property test, not a list of binaries. A closed allowlist went stale
immediately: on the 2026-09-14 batch the subagent verified with `jq`, `sed`, `awk`,
`diff`, `comm` and `node -e` — every one deterministic and read-only — and the
orchestrator re-ran all of them because they were not on the list. Six tool calls
bought nothing.

Qualifying by construction: `grep`, `rg`, `git log|show|diff|cat-file`, `gh api` (GET),
`glab api` (GET), `ls`, `cat`, `head`, `tail`, `wc`, `sed`, `awk`, `jq`, `diff`, `comm`,
`sort`, `xxd`, `php -r`, `node -e`, `python3 -c` — read-only invocations of each.

**Deny-list — never short-circuits, regardless of how deterministic it looks:**

- test suites and builds (`phpunit`, `npm test`, `composer install`) — environment-dependent
- `curl` / `wget` to anything that is not the forge API — the remote can change under you
- spawning another agent — its output is not reproducible
- anything with a write flag: `gh api -X POST|PATCH|PUT|DELETE`, `git commit|push|checkout`,
  `sed -i`, shell redirection into a tracked file

When a command is borderline, re-verify. Step 20 exists because a wrong 🔴 costs the
author more than a redundant grep costs us.

## Failure-mode catalogue

Empirical failure shapes from prior sessions:

| Subagent claim | How to verify |
|---|---|
| "file X is orphan / not imported" | grep across `lib/**/*.php` for `Util::addStyle`, `Util::addScript`; check `templates/**/*.php` for template-level loaders; check `src/main.js` and other webpack entry points |
| "endpoint returns 500 because exception X isn't caught" | grep `lib/private/AppFramework/Middleware/` for `X` — does any NC middleware translate it? Read `Dispatcher.php` catch block. |
| "gate N will fail on this pattern" | Actually run the gate's regex or invoke `run-hydra-gates.sh --scope-to-diff` against the changed file |
| "@spec anchor is broken" | Resolve the path relative to repo root; if fragment present, grep the target file for a matching heading |
| "this response envelope is inconsistent with the app's other endpoints" | grep sibling controllers in `lib/Controller/` for their JSONResponse shapes |
| "the fix commit introduced a new gate failure" | run gates against the fix commit specifically (`git checkout <fix_sha>; run-hydra-gates.sh --scope-to-diff`) and diff against pre-fix state |

## Integration with Step 21 presentation

Step 21's finding-summary table gains an extra column: `Verified` (✅ / ⚠️). ✅ means the blocker survived verification; ⚠️ means verification changed the shape (downgraded or dropped, with a note). Concerns and minors show `—`.
