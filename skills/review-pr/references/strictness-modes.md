# Strictness Modes

Four modes govern which findings to post, how to handle uncertainty, and what verdict to submit.

---

## Quick

**Intent**: Fast gate-check for hotfixes, trivial tweaks, and re-reviews with minimal new changes. Move fast; only block on clear regressions.

**Include**: 🔴 Blockers only (definite issues)  
**Exclude**: 🟡 Concerns, 🟢 Minors — skip silently  
**Uncertain findings**: Post as 🟡 Concern, not 🔴 Blocker. In doubt, approve.

**Comment body style**: One short paragraph maximum. Skip impact/fix sections for concerns.

**Verdict**:
- APPROVE unless there is at least one definite 🔴 Blocker
- Approve by default when uncertain

---

## Standard

**Intent**: Everyday review that balances thoroughness with turnaround time. Catches real problems without noise.

**Include**: 🔴 Blockers + 🟡 Concerns  
**Exclude**: 🟢 Minors — skip silently  
**Uncertain findings**: Post as 🟡 Concern, not 🔴 Blocker.

**Comment body style**: Concise — one paragraph per comment maximum. State the problem and the fix; skip extended impact analysis unless the risk is non-obvious.

**Verdict**:
- REQUEST_CHANGES if any 🔴 Blockers present
- APPROVE if only 🟡 Concerns (or nothing found)

---

## Thorough

**Intent**: Comprehensive review for large PRs or those touching many subsystems. Leave no finding behind.

**Include**: 🔴 Blockers + 🟡 Concerns + 🟢 Minors  
**Uncertain findings**: Post as 🟡 Concern, not 🔴 Blocker.

**Comment body style**: Full body — problem statement, Impact section, Suggested fix section. Provide concrete code examples or approaches where helpful.

**Verdict**:
- REQUEST_CHANGES if any 🔴 Blockers present
- APPROVE if only 🟡 Concerns or 🟢 Minors

---

## Strict

**Intent**: Security, auth, RBAC, payment, or high-stakes code. Every doubt is a potential vulnerability; err on the side of blocking.

**Include**: 🔴 Blockers + 🟡 Concerns + 🟢 Minors  
**Uncertain findings**: Escalate to 🔴 Blocker (not 🟡 Concern).

**Comment body style**: Full body — problem statement, Impact section, Suggested fix section. Name the exact risk (e.g., privilege escalation, data leak, null-coercion bypass). Provide concrete examples.

**Verdict**:
- REQUEST_CHANGES if any 🔴 Blockers OR any 🟡 Concerns
- APPROVE only when zero blockers and zero concerns

---

## Mode Selection Signals

| Signal | Recommended mode |
|--------|-----------------|
| Security, auth, RBAC, payment, or permission code touched | **Strict** |
| PR size >500 additions OR >15 files changed | **Thorough** |
| Re-review with only small new commits (< 50 additions) | **Quick** |
| Hotfix, config tweak, or < 50 additions total | **Quick** |
| Anything else | **Standard** |

When signals conflict (e.g., large diff that also touches auth), choose the stricter mode.

---

## Cascade detector — refuse APPROVE without a negative-space pass

A separate verdict guard, evaluated AFTER the mode-table verdict is computed but BEFORE
the final APPROVE / REQUEST_CHANGES decision is made.

**Trigger**: this PR's review history contains **≥ 3 prior `CHANGES_REQUESTED` rounds by
`{CURRENT_USER}`** AND **each of those rounds surfaced at least one *new* 🔴 finding** (not
just unresolved-prior — actually new attack class).

**Rule**: when the trigger fires, the next round where the mode-table verdict would be
APPROVE is **probationary** — refuse APPROVE without an explicit negative-space audit
first. The reasoning: a multi-round cascade where each fix introduces a new bypass class
means the surface still has uninspected regions. Approving on "the last fix is clean"
ignores the cascade signal.

**What the probationary pass requires** (in this order):

1. **Re-read the Surface enumeration table** from the analysis brief. For each row, ask
   the inverted-frame question: not "is the closed attack blocked?" but "what's the
   opposite-state record / path / branch look like?"
   - If guard fires on `existing match present` → what about `match null`?
   - If WRITE is gated → what about READ?
   - If detection-time enforces priority → what about retroactive / batch / CLI?
   - If CREATE strips server-controlled fields → what about UPDATE / batch-import?
2. **Re-derive the symmetric write-path completeness check** from `[learnings-index.md]` (the
   2026-05-21 entry). For every newly-persisted field, every newly-locked transition,
   every newly-gated endpoint — enumerate the other paths in the diff that touch the
   same state and confirm each has equivalent protection.
2. **Re-derive the symmetric write-path completeness check.** For every newly-persisted
   field, every newly-locked transition, every newly-gated endpoint — enumerate the other
   paths in the diff that touch the same state and confirm each has equivalent protection.
3. **Fail-mode asymmetry check for consent / policy / permission services.** When
   the diff has both allow-list and deny-list components (standing-consents allowing
   publication vs prohibitions blocking it; opt-in feature flags vs kill-switch flags;
   grant lists vs revocation lists), the two paths MUST fail differently on
   infrastructure errors:
   - **Allow-list caller catches OR / DB / cache exception → treats as "no active
     allow"** — fail-open acceptable. At worst the actor waits another cycle for the
     allow to reappear.
   - **Deny-list caller catches the same exception → treats as "no active deny"** —
     fail-open is a **privacy regression**, not graceful degradation. The deny-list
     exists specifically to block publication of court-ordered erasures /
     victim-protection cases / GDPR-Article-17 requests. A dropped deny is the exact
     failure mode the feature was built to prevent.

   Detection: `grep -B3 -A8 "loadRules\|fetchDenies\|fetchAllows" lib/ | grep -E
   "catch.*Throwable|catch.*Exception"`. If the same `try` block wraps both allow and
   deny loading, split the try blocks; document the asymmetry in the function PHPDoc
   so future "harmonization" refactors don't re-introduce the bug. Observed on
   DD #147: `PolicyMatchService::loadRules` fell back to empty rules on OR exceptions,
   silently disappearing prohibitions during transient outages.
4. **Re-run the test-as-spec audit** from `[analysis-brief.md]` against the tests added
   in the most recent fix commit. Test contracts named `test*AllowsArbitrary*` /
   `test*WithoutThrowing*` are the highest-risk class in a multi-round PR — they often
   lock in the buggy behaviour the prior round's fix was supposed to close.

If any of those three sweeps surfaces a finding, the verdict flips to REQUEST_CHANGES
(or stays REQUEST_CHANGES) and the new findings are posted alongside any pre-existing
ones. If all three sweeps are clean, APPROVE is now appropriate — but cite the cascade
check in the verdict body so the author sees that the approval came after an explicit
negative-space sweep:

> **Approving** — fifth-round verdict, post negative-space audit: re-checked surface
> enumeration (READ + WRITE), symmetric write-paths for every newly-persisted field, and
> test-as-spec on the latest fix commit. No residual findings.

**Why this is its own rule and not part of Strict mode**: Strict mode already escalates
🟡 to 🔴 on uncertainty — that handles the *first-round* bias. The cascade detector
handles the *multi-round* bias: 4 rounds of fixing the existing-match attack path means
the unmatched-record path has had zero adversarial attention. The detector forces one
explicit sweep before approving regardless of mode.

DD #147 Rounds 1→7 were the canonical loss case: each round's "last fix is clean" was
true, but Round 8 surfaced 5 🔴 in the negative space because nobody ever asked
"what about the opposite-state record?" Build the question into the verdict gate so it
fires automatically.

---

## Wording Guidance by Mode

| Mode | Blocker phrasing | Concern phrasing |
|------|-----------------|-----------------|
| Quick | "This will break X — must fix before merge." | (Not posted) |
| Standard | "This will break X — must fix before merge." | "Worth addressing: …" |
| Thorough | "This will break X — must fix before merge. **Impact:** … **Suggested fix:** …" | "Worth addressing: … **Impact:** … **Suggested fix:** …" |
| Strict | "This is a potential security risk — must fix before merge. **Impact:** … **Suggested fix:** …" | Same as Thorough; any 🟡 blocks the PR |

---

## Submitting the review (Step 25)

> **Platform note.** The `gh api` commands below are the github form. For gitea/codeberg the endpoint shape is identical (mirror) — just swap host + path prefix per [git-host.md](git-host.md) §3.7. For gitlab there is **no REQUEST_CHANGES verdict** — map APPROVE to `POST .../approve`, map REQUEST_CHANGES to `POST .../unapprove` + a `notes` comment prefixed `**REQUEST_CHANGES** — N blocker(s) require fixes` (§3.7). Surface the divergence to the user once: "GitLab has no REQUEST_CHANGES verdict — posting un-approve + body comment instead."

### Fetch html_urls for inline comments

After Step 23 posts inline comments, fetch each comment's `html_url` (github/gitea) or `web_url` (gitlab) so the verdict body can link to it:

```bash
# github form — adapt per [git-host.md](git-host.md) §3.5
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/comments \
  --jq '[.[] | select(.pull_request_review_id == {COMMENT_REVIEW_ID}) | {id, html_url, body: .body[:60]}]'
```

Use these URLs as markdown links in the verdict body so the author can click straight from the verdict summary to each finding.

### Submit the verdict

```bash
# github / gitea form
gh api repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/reviews \
  -X POST \
  -f commit_id="{HEAD_SHA}" \
  -f event="{APPROVE|REQUEST_CHANGES}" \
  -f body="{verdict body — see templates below}"
```

### Verdict body templates

One or two sentences max. Reference each finding with a markdown link:

- **REQUEST_CHANGES**: `"N blocker(s) require fixes — [Title](html_url)[, …]. [What checks out]."`
- **APPROVE**: `"No blockers. [Any notable observations with links to concern-level comments if present]."`

Both end with the marker line from SKILL.md Step 25, on a line of its own: `review-pr {SKILL_VERSION}: strictness {STRICTNESS_MODE}, {INLINE_COMMENT_COUNT} findings inline, gates {ran|skipped}`.

**Re-review variant**: also note how many old issues were resolved, how many remain open (with links to the still-open thread heads), and how many new issues were found (with links to the new inline comments). A markdown table per category (`| ID | Finding | Status / Resolved in |`) reads well when the count exceeds ~3 findings.

**Context lines** — append to the verdict body when applicable. Emit them even when they produce no new findings; the presence signals *"I verified the anchors and read the ticket"*, closing the audit-trail gap that "PR cites X, reviewer never checked X" leaves open.

- `**ADRs verified:** [ADR-N](url), [ADR-M](url) — all resolve on hydra main.` — when Step 18 §8 (`resolvedAdrs`) resolved one or more ADR mentions. Use the URL captured in `/tmp/pr-{PR_NUMBER}-guides/adrs/index.txt`. On any 🔴 `referenced-adr-not-found` preflag, name the missing ADR here instead (`**ADRs verified:** ADR-N ✅, ADR-M ❌ (not found)`).
- `**Jira context:** [WOO-536](url) — <issue title>` — when Step 18 §9 (`jiraContext`) fetched one or more Jira issues. One key per line if there are multiple; wrap long titles. Note any status ≠ *Actief / In Progress* in parentheses (e.g. `[WOO-540](url) — Fix X (status: Done — merging code for a closed ticket)`).

### Verdict overrides

Two conditions force `REQUEST_CHANGES` regardless of the mode-table verdict:

**CI override** — if `{failingRequiredChecks}` is non-empty:
> "Required CI checks are failing: [check-name], … — please fix before merging."

If only non-required checks are failing, do not override the verdict, but note them in the review body so the author is aware.

**Mechanical-gate override** — if `{PR_MAP}[PR_NUMBER].gateFindings` (from Step 16) contains any failure on the protected list (gates 5, 7, 8, 9, 10, 11, 12, 13):
> "Mechanical gates failed: gate-{n} {name} — {reason}. See `hydra-gate-{name}` skill for the fix protocol."

Protected gates encode security and ADR-004 hard-rule violations — non-negotiable in any strictness mode. Failures on the unprotected list (1, 2, 3, 4, 6) follow normal mode rules — they are 🔴 findings that count toward the strictness verdict but don't independently override it.
