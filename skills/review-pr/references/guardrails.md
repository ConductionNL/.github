# Guardrails — Full rationale, incident refs, and verification recipes

The condensed list lives at the bottom of [SKILL.md](../SKILL.md). This file carries the
"why" and the concrete verification protocols the condensed list points at.

## One comment per finding

Never combine concerns. Authors can only resolve individual review comments, not paragraphs.
A comment that packs three concerns forces the author to either resolve prematurely
(hiding two open concerns from the reviewer sidebar) or leave the whole thread open long
after two of three are fixed.

## Never post outside-diff / duplicate / cross-repo comments

Verify line numbers against the diff's `@@ -old +new @@` hunk headers before posting an
inline comment. GitHub returns HTTP 422 `Path could not be resolved` when an inline
comment lands on a line outside the PR's diff — this doesn't fail loudly in scripting
contexts and can silently drop a finding.

Do not repost prior comments — check `{PRIOR_COMMENTS}` first; if a finding duplicates an
unresolved prior comment, reply to that thread instead of opening a new one. Do not post
to PRs on repos outside the user's control without explicit confirmation.

## Never submit COMMENT and REQUEST_CHANGES/APPROVE in one call

Inline comments go in a COMMENT review; the verdict is a separate call. Mixing them
produces one API 422 (GitHub, Gitea) or a silent-half-persist (older GitLab). Always two
calls: one for `event=COMMENT` with `comments[]`, one for the verdict.

## Never skip isolated analysis for PRs >5 changed files

The Step 19 subagent runs in an isolated context so the orchestrator's context isn't
polluted with 5–100K lines of diff. Skipping it (running the review from the orchestrator
directly) reliably produces worse findings above ~5 files — attention narrows to the first
few files and later ones get shallow reads.

## Never fabricate findings

If nothing is wrong, APPROVE with an empty comment list. A "for completeness" 🟢 that
invents a nitpick to fill the review is worse than empty — it teaches the author to skim
future reviews.

## Verify author deferrals and group completeness

**Deferrals**: when an author writes "pre-existing" or "out of scope", grep the diff to
confirm the change site is genuinely not in the PR. Authors often mis-attribute a live
change to prior work.

**Group completeness**: when patching a set of similar methods or fixing a bug class,
check every other occurrence in the diff. The same PR that fixes one mapper can silently
repeat the bug in a migration file. Ask: *"where else in this PR's diff does the same
pattern appear?"*

**Subagent inferences**: when a subagent escalates a finding based on inferred semantics
(e.g. GitHub Actions `if:` logic, CSP header semantics), trace the expression manually
before accepting it as a blocker.

## Constructor / precondition-guard changes → grep tests/

Nextcloud DI auto-wires production, so runtime stays green while every test that
instantiates the class positionally is silently broken. Detection is one grep pass:

```bash
grep -rnE "new <ClassName>\(" tests/
grep -rnE "->method\('<check>'\)->willReturn\(" tests/
```

Also flag missing `->method('<check>')->willReturn(true)` stubs when a fix adds a new
precondition guard inside a service method — PHPUnit defaults `bool` to `false`,
silently dropping every happy-path assertion. Post a 🔴 with the specific `setUp()` fix.

Full recipe: [constructor-safety-checks.md](constructor-safety-checks.md).

## Grep-verify negative-existence and trailing-newline claims

Any finding of the form *"no sanitization"* / *"no teardown"* / *"the referenced line
range is wrong"* / *"the anchor doesn't resolve"* / *"ends without a trailing newline"*
MUST be verified against the checked-out head file before posting. Skipping this is the
single biggest source of false-positive 🔴 blockers.

Verified across:
- opencatalogi #80 (`css/main.css` "orphan" claim — loader was in `templates/index.php:14`)
- nextcloud-vue #510 CnMapWidget DOMPurify case
- multiple github-slugger anchor cases
- 2026-08-03 CI batch where 4 PRs (hermiq#129 / portaliq#24 / scholiq#257 / shillinq#418) got a wrong 🟢 "no trailing newline" note that had to be PUT-retracted.

### Trailing-newline protocol

```bash
gh api "repos/{O}/{R}/contents/{path}?ref=<head_sha>" --jq .content \
    | base64 -d | xxd | tail -1
```

A file that ends `...0a` has a trailing newline. The unified-diff `\ No newline at end of
file` marker refers **only to the side it follows**:
- Under a `-` line → OLD file lacks newline.
- Under a `+` line → NEW file lacks newline.

The other side's newline status is not determined by the marker alone. Under 5 seconds.

When observed reality contradicts the subagent's claim, downgrade the finding or drop it
entirely; do not paper over with hedging language.

## Strictness under uncertainty

- **Quick mode**: when uncertain, post as 🟡 Concern, not 🔴 Blocker; in doubt, approve.
- **Strict mode**: when uncertain, post as 🔴 Blocker; request changes for any 🟡 Concern.
