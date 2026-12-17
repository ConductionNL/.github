---
name: a-query-over-stored-rows-cannot-see-a-generator
description: Measuring blast radius by counting existing rows misses the code that creates them — the measurement was real diligence and still answered the wrong question
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-25T05:27:24.514Z
  hub: hub_blast-radius
  visibility: public
---

🔴🔥 **A QUERY OVER STORED ROWS CANNOT SEE A GENERATOR, BECAUSE THE ROWS IT WOULD PRODUCE DO NOT EXIST YET.**

2026-08-24/25, ADR-099. Before enforcing "a schedule trigger must declare a `runAs`", I measured the blast radius properly: 92 flows, 4045 runs, **3** with a schedule trigger, all Hydra's own, all `admin`-owned. Small enough for hard enforcement — a reasonable read of a real measurement.

It broke **integriq's `JobToFlowGenerator`**, which emits `'config' => ['cron' => $cron]` with no identity. Every flow it generates began failing validation the moment the rule landed (fixed there with a *configured* service account, integriq#1573/#1574 — configured, never derived).

🔑 **The failure was not skipping the check. `SELECT` answers "what exists"; the question was "what will exist".** Nothing about running the query would have revealed the lens was too narrow. So: **count GENERATORS, not just records** — a fleet-wide code search for anything *constructing* the constrained shape must accompany the row counts.

⚠️ **And the search must distinguish "searched and found nothing" from "the search did not answer".** They look identical. A peer's fleet sweep was rate-limited by GitHub's code-search API mid-run and the loop counted error bodies as hits — apps never checked would have been reported clean. Assert a per-repo HTTP status and a non-empty repo list before believing any `0 matches`.

## The same shape, two more instances from that session

**A refusal that concedes in the RECORD is not a refusal.** My `actingUser` refusal worked in control flow (`processMessage` never reached) but the audit trail still wrote `runAsUser: <schedule owner>`, because `lastRunAsUser` is pre-seeded before impersonation resolves. A run that never executed was written down as having run as the owner — *the exact substitution the refusal existed to prevent*. Caught only by the SECOND assertion (the record), not the first (control flow). Fix: blank it before rethrowing — blank, not the unresolvable uid, since naming the ghost reads as "the turn ran as them".

**`git commit -- <paths>` controls WHAT, never WHERE.** In a shared checkout another session can change the branch under you: mine was forked mid-edit, my commit landed on *their* branch and I pushed it there. The index discipline gave false confidence — I verified what was staged and never where it was going. `git branch --show-current` immediately BEFORE the commit is the missing check.
🔑 Remedy: cherry-pick to the right branch, then **revert** on theirs — never force-push a shared branch (the fleet guard blocks it, correctly; a rewrite can destroy work invisible from your checkout). Two cancelling commits beat a hole.
🔑 **Authorship cannot identify a session** — every session commits as `rubenvdlinde`. Timing discriminates; commit metadata does not. **Treat any branch or PR you did not personally create as another session's** — not merely the ones you cannot account for. An **open PR is the durable channel** for telling the owner: it survives their session ending, which a message does not.

See [[would-the-instrument-say-the-same-thing-if-it-were-broken]], [[git-commit-takes-the-whole-index-not-your-paths]].

## ✅ Resolved 2026-08-25 — integriq#1573 merged, all three apps on 2.16.0

Generator emits a **configured** `runAs` (`job_flow_run_as`), never derived, and
refuses generation when unset or naming a non-existent account. Verified live on
`development`.

⚠️**MERGED WITH ONE CELL RED, DELIBERATELY.** `PHP 8.3 / NC stable34` failed
while its sibling `PHP 8.4 / NC stable34` passed — so not an openregister-version
issue. That cell ran **development's** copy of the test: its error cited line 374
(`2 passed`), which is character-for-character development's line, while the
branch's call sits at 418 with three args; its assertion count was 9355 against
9358 in passing cells of the same run. Two `run_attempt`s, identical.

🔑**THE FAILURE DESCRIBED THE STATE THE PR REMOVED.** development carried the
2-arg call and openregister required 3, so development was already broken and
every PR inherited that red. Refusing to merge would have preserved the breakage
the merge fixes. 🔑**a red that names the base, not the head, is not a reason to
withhold the head.**

🔴**Unresolved and worth chasing: one matrix cell serves different source from
the same commit.** Composer cache key was shared with a passing cell, so not
that. Such a cell is untrustworthy for EVERY PR in the repo.
