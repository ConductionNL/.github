# Analysis Subagent Brief

Use this when spawning the analysis subagent in Step 19.

## Hard rules the subagent prompt MUST open with

The first lines of every analysis brief MUST be a "DO NOT" block. Without it the subagent reads the rest of the skill file, sees Steps 23–25, and self-dispatches the posting — bypassing the user confirmation in Step 21.

> ## DO NOT
> - DO NOT post inline comments (no `gh api .../pulls/N/comments -X POST`)
> - DO NOT submit a formal review (no `gh api .../pulls/N/reviews -X POST`)
> - DO NOT mutate any GitHub state on this PR
> - Your sole output is the findings list as text. The orchestrator handles posting after user confirmation.

This block is non-negotiable. Copy it verbatim into every brief.

## Budgets — state them in the brief, per mode

A brief with no budget produces a 6,000-word report. Measured on the 2026-09-14
WOO-556 batch: Quick agents were told "≤ 15 tool calls", ran up to 22, and wrote
500–800-word verification narratives for findings they then chose not to report.
Put the numbers in the prompt as a hard cap, not as guidance.

| Mode | Tool calls | Report length | Sections allowed |
|---|---|---|---|
| Quick | 12 | ≤ 150 words | FINDINGS, VERDICT |
| Standard | 30 | ≤ 400 words | FINDINGS, VERDICT, one-line rationale each |
| Thorough | no cap | no cap | full |
| Strict | no cap | no cap | full |

Copy this into the brief verbatim, then add:

> Approaching the cap, stop and report what you have. A truncated findings list is
> recoverable; an exhausted budget mid-verification is not. Do not spend calls
> narrating work you are not going to report — a finding you decided to drop costs
> nothing to omit and a paragraph to justify.

End every brief with:

> Final line of your report, exactly: `TOOLCALLS: <n>` — the number of tool calls you
> made. It is the only cost signal the orchestrator can see.

## Scale the brief to the mode

The reference stack costs the same on a 24-line delta as on a 4,000-line PR. Compose
per mode:

| Mode | Include |
|---|---|
| Quick | This file's rules + the diff path + the 3-line comment format below. **Not** `review-checklist.md`, `comment-format.md` or `content-type-guides.md`. |
| Standard | The above + [review-checklist.md](review-checklist.md). |
| Thorough / Strict | The full stack, including [content-type-guides.md](content-type-guides.md) and every staged guide. |

The condensed comment format for Quick/Standard, inline — this replaces reading
`comment-format.md` (2.5 KB) for the two modes that do not need its nuances:

> Each finding: `🔴|🟡|🟢 **<title>**` / one sentence on the problem / one sentence on
> the fix / `Verification: <command> → <result>`. No impact essays.

## Orchestrator pre-flags: keep the list short

When you (the orchestrator) hand the subagent a list of "pre-flagged observations to verify," each pre-flag is a mini-task that eats subagent tool calls whether it holds or not. On ConductionNL/hydra#628 (2026-08-28) the orchestrator passed 11 pre-flags; the subagent cleared 6 of them and confirmed 5 — verification of the cleared 6 still cost real turns.

**Rules for pre-flags:**

1. **Cap at ~3–5.** Above that, cost > value; trust the subagent's own passes for the rest.
2. **Only include a pre-flag when the orchestrator has already seen the fact in the diff or in a `gh api` call.** "Verify whether the shell script uses `${LOCAL_REPO_PATH}`" is fine — the orchestrator can grep the diff and confirm. "Verify whether the imported library supports X" is not — that's speculative, better left to the subagent's normal pass.
3. **Frame each pre-flag with a concrete verification recipe.** The subagent should be able to run one deterministic command and either confirm or refute. If you catch yourself writing "check if this is right," rework it or drop it.
4. **Batch related pre-flags into one bullet.** Five sub-points about the same shell script is one pre-flag, not five.

## What to include in the brief

- PR title, body, changed file list, additions/deletions
- `{STRICTNESS_MODE}` and its rules (from [strictness-modes.md](strictness-modes.md))
- Path to the staged diff: `/tmp/pr-{PR_NUMBER}-diff.txt`
- For re-review: path to new-commits diff `/tmp/pr-{PR_NUMBER}-new-diff.txt`,
  list of `{PRIOR_COMMENTS}` (file, line, body), list of `{NEW_COMMITS}` messages,
  list of `{THREAD_REPLIES}`
- The review checklist from [review-checklist.md](review-checklist.md)
- The comment format rules from [comment-format.md](comment-format.md)
- **Pre-flagged mechanical-gate findings** (from Step 16): if `{PR_MAP}[PR_NUMBER].gateFindings`
  is non-empty, list each finding with its gate number, name, reason, and file:line. Each gate
  failure has a corresponding per-gate skill (`hydra-gate-<name>`) documenting the fix; the
  agent must include every gate finding as a 🔴 blocker in its findings list, with the comment
  body pointing the author at the per-gate skill. **Do not re-derive these mechanically** —
  the gate script is authoritative. The agent's job is to confirm the line/range is in the
  diff and write a useful inline comment; no re-scanning needed.
- If `{PR_MAP}[PR_NUMBER].gateStatus == "skipped"`, note that mechanical gates could not run
  for this PR (e.g. the user wasn't inside a clone of the repo) and the agent should perform
  the gate-equivalent checks from the review-checklist by hand.
- **Staged content-type guides** (from Step 18): if `{PR_MAP}[PR_NUMBER].stagedGuides`
  is non-empty, list each entry with its trigger pattern and the local paths of the
  guides in `/tmp/pr-{PR_NUMBER}-guides/`. Instruct the agent to:
  1. Read each staged guide before reviewing files that match the trigger pattern.
  2. Compare the new content against the documented convention; flag deviations per strictness mode.
  3. For overlap-prone patterns (notably `frontend-standards.md` ↔ mechanical gates 10–13),
     **defer to the gates' pre-flagged findings**. Do not re-flag what the gates already
     caught — add only new observations the gates cannot detect (style, naming, design
     tokens, broader conventions).
  See the per-pattern brief addenda in [content-type-guides.md](content-type-guides.md).
- **Preflagged content-type findings** (from Step 18): if `{PR_MAP}[PR_NUMBER].preflaggedFindings`
  is non-empty (e.g. hydra skill-overview not regenerated), include each entry verbatim
  in the output — these are deterministic checks the agent should not re-derive.
- **Inline checklists for high-risk patterns** (from Step 18): if
  `{PR_MAP}[PR_NUMBER].inlineChecklists` is non-empty (migrations, workflows,
  Dockerfile, deps, i18n, info.xml), include each checklist in the prompt.
  The agent walks the checklist against the matching files and emits findings
  per strictness mode.
- **Resolved ADRs** (from Step 18 §8): if `{PR_MAP}[PR_NUMBER].resolvedAdrs` is
  non-empty, list each `{ number, url, path }` and instruct the agent to read
  `/tmp/pr-{PR_NUMBER}-guides/adrs/adr-{N}.md`, verify the PR's design is
  consistent with each ADR's Decision section, and populate the verdict-body
  `**ADRs verified:**` line with markdown links. See
  [content-type-guides.md §8](content-type-guides.md).
- **Jira context** (from Step 18 §9): if `{PR_MAP}[PR_NUMBER].jiraContext` is
  non-empty, list each `{ key, summary, status }` and instruct the agent to read
  `/tmp/pr-{PR_NUMBER}-guides/jira/{KEY}.md`, verify the PR's scope matches the
  ticket's acceptance criteria + dependency ordering, and populate the
  verdict-body `**Jira context:**` line. See
  [content-type-guides.md §9](content-type-guides.md).
- **If `{HAS_MERGED_CONTEXT}` is true**: path to `{MERGED_CONTEXT_FILE}` and the
  cross-reference instructions from [merged-pr-context.md](merged-pr-context.md)

## Surface enumeration preamble (mandatory for controller/service/handler PRs)

If the diff touches `Controller|Service|Repository|Handler|Listener|EventDispatcher`
files, the brief MUST require the subagent to produce a structured "Surface
enumeration" table BEFORE hunting for findings — and to use the table to drive
the negative-space sweep.

The point is to force exhaustive coverage of READ paths, fail-modes, and
newly-persisted fields — the three classes that recurrently slip through
multi-round reviews on the same surface (DD #147 Rounds 1→8 cost 4 of 7 final
🔴 to this gap).

Add this verbatim to the brief:

> **Surface enumeration (do this FIRST, output as a table, then use it to drive findings):**
>
> 1. **Endpoint inventory.** For every controller method in the diff, write one row: HTTP verb, path, auth attribute (`@NoAdminRequired` / `@PublicPage` / `@AuthorizedAdminSetting` / etc.), service-level asserter called in the method body (or "none"). Include READ (`index*` / `show*` / `get*`) endpoints, not just WRITE (`create*` / `update*` / `delete*`). A READ endpoint without a service-level read-side asserter exposing PII is a 🔴 in Strict mode and a 🟡 elsewhere; don't skip it because the WRITE side was already locked.
>
>    **CSRF note:** `@NoCSRFRequired` on every endpoint is the deliberate ConductionNL org-wide convention (see [[feedback-no-csrf-required-is-policy]]). Do NOT inventory it as a flag-worthy attribute, do NOT flag its presence as a finding, do NOT suggest removing it. The annotation being present is the desired state across every ConductionNL controller.
>
> 2. **Newly-persisted fields.** For every field added to a save / `array_merge` / persist call in the diff (or where the diff changes a field from "advisory in `$data`, always null on disk" to "persisted with semantic meaning"), grep for that field in every other write path in the same service: `grep -rn "<field>" lib/Service lib/Controller lib/EventListener lib/Db`. For each write path that touches the field, confirm one of: (a) the field is stripped from `$data` at the HTTP boundary; (b) the field is compared against `$existing` and rejected on mismatch; (c) the field appears in an explicit allowlist. A newly-persisted field with an unchecked write path is a 🔴 — this is the canonical "persistence-introduces-a-bypass" pattern.
>
> 3. **Catch-block fail-mode audit.** For every new `try { ... } catch (\Throwable|Exception ...) { ... }` block in the diff, ask: what does the fallback semantically mean? If the catch returns `null` / `[]` / `false` and the caller treats that as "no-op" or "no match", you have a **fail-open** path. Fail-open on a deny-list (prohibitions, blocked-actors, rate-limit deny rules) is a privacy/security regression — log + rethrow, do not swallow. Fail-open on an allow-list (standing consents, cached approvals) may be acceptable. Document the asymmetry in the PHPDoc so future "harmonisation" refactors don't break it.
>
> 4. **Cross-path rule consistency.** Any rule expressed in code as "X wins over Y" or "field A is immutable after creation" must be enforced on every code path that can mutate the relevant state. Detection-time, retroactive, update, create, batch-apply, background-job, and CLI paths each count. List the paths and confirm the rule fires on each — silent inversion on one path (DD #147 retroactive sweep skipping records with `policyMatch !== null`) defeats the rest.
>
> 5. **Test-as-spec audit.** For every new test added in the diff, classify: does it (a) assert a spec requirement (test name references the spec, body asserts a positive outcome the spec demands), or (b) lock-in current behaviour without a spec reference? Pattern (b) is a red flag — tests named `test*AllowsArbitrary*`, `test*BypassReturns*`, `test*WithoutThrowing*`, `test*PassesWhenEmpty*`, or any test whose only assertion is "no exception thrown" without checking output, often document a permissive behaviour as intended. Flag those: either the spec needs the permissive behaviour explicitly (cite the line), or the test is documenting a bug that needs a different fix.

The surface-enumeration table goes in the subagent's report. If the table is
empty for a category (e.g. PR doesn't add new persisted fields), the row reads
"(none in this PR)" — the absence is a positive signal, not an omission.

## What to instruct it to do

1. Read the diff file(s) and any referenced source files needed for context
2. Verify each concern — check actual code, do not summarize
3. Apply `{STRICTNESS_MODE}` rules:
   - Which severity levels to include
   - How to handle uncertain findings (escalate or downgrade per mode)
4. For each finding, identify the exact `file:line` in the **new file** using hunk
   headers (`@@ -old,len +new,len @@`): context lines at hunk start are new-file
   lines `new`…`new+(context-1)`; added lines follow
5. **For re-review**: additionally assess each prior comment:
   - **Addressed**: new commit clearly fixes the issue → mark for reply
   - **Partially addressed**: issue reduced but not fully fixed → keep as open with note
   - **Unresolved**: no relevant new commit → keep open
   - **New issue in new commits**: include as new finding
6. Report — **two outputs, deliberately split**:

   **a. The full bodies go to a file, not into the reply.** Write
   `/tmp/pr-{PR_NUMBER}-findings.json`:

   ```json
   [{"id": "f1", "severity": "blocker|concern|minor", "title": "...",
     "file": "path", "line": 42, "body": "the full inline-comment text",
     "verification": "<command> → <result>",
     "already_discussed_in": [], "status": "new|addressed|still_open"}]
   ```

   **b. Your reply is the index only** — one row per finding, nothing else:

   ```
   f1 | blocker | Title in ≤ 8 words | path/file.php:42 | <verification one-liner>
   ```

   For a re-review, mark each row `addressed` / `still_open` / `new` in place of a
   separate three-list structure.

   The orchestrator reads a body from the JSON only when it is about to post that
   finding. A full report reaches the orchestrator's context whether or not its
   findings survive Step 20 — measured at ~6,000 words for a run that posted 7 of
   11 findings. The file costs nothing to write and nothing to ignore.
7. **Cite a `Verification:` line for every 🔴 blocker** (and encouraged for 🟡 concerns). Format:
   ```
   Verification: <one deterministic command that produced the confirming evidence> → <one-line result>
   ```
   The command must pass the reusable-verifier test — **deterministic, read-only, and
   reaching no network beyond the forge API**. `grep`, `gh api`, `git log/show/diff`,
   `ls`, `wc`, `sed`, `awk`, `jq`, `diff`, `comm`, `xxd`, `php -r`, `node -e` all
   qualify. A command that fails the test (a test suite, a `curl` to a third party,
   spawning another agent) does not short-circuit Step 20 and forces an expensive
   re-verification. Examples:
   - `Verification: gh api "repos/{O}/{R}/contents/{path}?ref=<sha>" --jq .content | base64 -d | sed -n '11p' → confirmed link target is 'adr-076-request-lifecycle-work-placement.md'`
   - `Verification: gh api "repos/ConductionNL/hydra/contents/openspec/architecture?ref=main" --jq '.message // "ok"' → "Not Found" (path does not exist on main)`
   The orchestrator uses this line to short-circuit Step 20 re-verification when the cited command is on the allowlist — see [verify-subagent-claims.md](verify-subagent-claims.md) "When to skip". Without a `Verification:` line, or with a command NOT on the allowlist, the orchestrator MUST re-verify, which is expensive.
