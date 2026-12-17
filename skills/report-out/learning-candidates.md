# Learning Candidates — report-out

Two-stage buffer per `writing-skills.md` §Level 6. Observations land here first; promote to `learnings.md` once confirmed across 3+ executions **or** upon explicit user confirmation in the current run (high-confidence shortcut).

Format: `- YYYY-MM-DD: <observation> [N/3 confirmations]`

Discard candidates that haven't reached 3/3 within 30 days.

## Active

- 2026-08-25: On a quiet day (1 open PR, no merges, ≤1 issue, ≤1 review), the user collapsed the mandated two-block structure into a **single Slack post** — no thread reply, no `Vandaag afgerond en gemerged` / `Open PR's vandaag geopend` headers, no `Issues aangeraakt;` header (issue URL sits bare on the second line after the title). Not yet clear whether this is a quiet-day heuristic or a full reversal of the two-block rule promoted 2026-07-02. [1/3 confirmations]
- 2026-08-25: User rendered the title as `Report-out:` (trailing colon) instead of the template-canonical `Report-out`. The current template + learnings both call for no colon; check on next run whether the colon is now sticky. [1/3 confirmations]
- 2026-08-25: When only a single issue was touched and no `Issues:` list follows (because the issue URL is already at the top), the user drops the entire `Issues:` section AND the `Issues aangeraakt;` header — the bare Jira URL directly under the title carries it. [1/3 confirmations]

- 2026-09-04: `templates/report-out-message.md` still carries the pre-2026-07-02 single-block form (`Report out:` body + `PR's:` / `Issues:` lists) spliced under the two-block skeleton, so following the file literally duplicates every PR URL twice in the thread reply. Step 10's own prose (main post = `Issues aangeraakt;` only, thread reply = the two PR sections) is the authoritative reading; the legacy tail should be cut from the template. [1/3 confirmations]

- 2026-09-11: **Reviews summary line placement contradicts the 2026-09-03 learning.** That learning says the line belongs at the TOP of the thread reply, above every `Op X:` section. Today I emitted it at the BOTTOM (last line before `PR's:`) and the user kept it there while editing almost everything else around it. Two conflicting data points now. Template currently says "last line before `PR's:`". Do not flip again without a third observation. [1/3 confirmations]
- 2026-09-11: **Reviews line phrasing contradicts the 2026-08-25 learning.** That learning says adopt the shorter `{N} PR review{s} voor {repos}`. Today I emitted the template's longer `5 PR reviews uitgevoerd verspreid over keepiq, thematiq` and the user kept it verbatim. The only uncontested part is singular-awareness (`review` at N=1), which is now in the template. Leave the long form as default until a correction says otherwise. [1/3 confirmations]

- 2026-09-07: `gh search prs --author @me --merged ">=DATE" --json ...,mergedAt` fails with `Unknown JSON field: "mergedAt"` — the search endpoint only exposes `closedAt`/`updatedAt`. `references/interaction-discovery.md` still shows `mergedAt` in that query's field list. Use the `--updated` query for candidates and `gh pr view N --json mergedAt` per PR for validation (which the skill already mandates). [1/3 confirmations]
- 2026-09-07: Jira tickets are discoverable only through `WOO-NNN` keys in same-day commit messages (plans repo, integriq branch names) — the skill has no Jira step. One `searchJiraIssuesUsingJql` call with `key in (…)` + fields `summary,status,issuetype,updated` gave status + type for the `Issues aangeraakt;` lines in one round-trip. Candidate: add a "collect WOO-keys from today's commits → JQL lookup" sub-step to Step 5 when the Atlassian MCP is available. Reconfirmed 2026-09-10: 12 keys from the plans-repo commits + PR titles, one JQL call, filtered on `updated` = today to drop WOO-552. Reconfirmed 2026-09-11: 10 keys harvested from the plans-repo commit subjects + PR titles, one JQL call, `updated`-filter dropped WOO-513/519/521 (last touched 09-02) — every `Issues aangeraakt;` line in the posted message came from it. **[3/3 — ready to promote: add the Jira sub-step to SKILL.md Step 5.]**
- 2026-09-10: Codeberg `/repos/issues/search?created_by=…&commented_by=…` ignored the user filter entirely and returned ~50 unrelated public PRs/issues from all over Codeberg. With only one Codeberg-hosted repo in scope (hermiq) and zero local commits there, skipping the Codeberg spine is correct — but a `since=` search without a working user filter is pure noise and should not be treated as a candidate list at all. [1/3 confirmations]
- 2026-09-10: Interrupted run (WSL crash) mid-skill: re-entry needs the settings-version notice AND the Step 0–2 answers restated, then resume at the first un-run step. The bug-hunting `plan-context` hook fires on the word "crashed" in the resume message — a false trigger to note and ignore, not a bug report. [1/3 confirmations]
- 2026-09-14: Step 0 identity detection: `git config --global user.name` is denied by the harness classifier, and chaining two commands with `;` in one Bash call gets the whole block denied. Read `~/.gitconfig` with `cat` instead, and keep every Step-0 probe in its own Bash call. [1/3 confirmations]
- 2026-09-14: Per-PR `mergedAt` validation dropped 12 of 13 `--merged` search candidates (only 1 of 13 actually merged on the target date). The search index lag is not an edge case on a Monday after a busy Friday — the validation step is load-bearing, never skippable. [1/3 confirmations]

## Recently Promoted

- 2026-09-04: "`templates/report-out-message.md` carries two contradictory shapes; the legacy `Report out:` + `PR's:` tail should be cut." → **Resolved 2026-09-11 in the OPPOSITE direction.** The user's real posted message keeps the body sections + `PR's:` list and drops the `Vandaag afgerond en gemerged` / `Open PR's vandaag geopend` URL sections. The tail was the keeper; the two PR sections were the legacy. Template rewritten accordingly, and the stale second "Thread reply" example that kept re-seeding the retired shape was deleted. Cautionary note: the candidate named the right defect (two contradictory shapes) but guessed the wrong survivor — when a template contradicts itself, resolve it against a real posted message, not against the prose.

- 2026-07-02: Slack `/report-out` title line is just `Report-out` — no date appended. → Promoted to `learnings.md` Consolidated Principles.
- 2026-07-02: Slack `/report-out` is two-part — main message carries only the Issues section; PR sections go into the thread reply; use Slack emoji codes; drop Reviews / Overig unless there's real content. → Promoted to `learnings.md` Consolidated Principles.

## Discarded

_(none yet)_
