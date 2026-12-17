---
name: landing-squash-prs-in-series-needs-the-test-suite-between-merges
description: "learniq 2026-09-27: 31 lane PRs squash-landed in series with a script that re-ran only check:register and the l10n checks between merges; the final tip had 14 PHPUnit failures and a phpmd finding. JSON union resolvers DUPLICATE list entries and keep ONE side of a scalar both sides rewrote; tests that pin an index or an exact count break as soon as a sibling appends."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

**What happened.** Ruben allowed admin merges of the 52 learniq-round PRs. Portaliq, integriq and openregister lanes ran PHPUnit on touched classes per landing and came out clean. The learniq landing (31 PRs, `~/memcap-work/lq-lanes/lq-defects/.verify-logs/land.sh`) resolved register, l10n and manifest conflicts by JSON union and re-ran only `check:register`, `check:schema-l10n`, `check:l10n-js`. Running `composer check:strict` on the final tip found: a Cohort seed present twice under one id (one copy with the location, one with the teacher assignments), a notification with two recipient entries, `DataExchangeJob.target.description` naming only the last of four changes that rewrote it, three tests pinning `seeds[0]` or `assertCount(12)`, and two listener registrars over phpmd's limits. Repair = learniq #1006.

**Why it matters.** Every one of these was green on its own branch. They only exist in the combination, which is exactly what the landing creates and what nothing re-tested. Related: [[a-bug-that-lives-between-two-components-passes-both-unit-tests]], [[a-clean-auto-merge-can-still-collide-on-a-register-version]].

**How to apply.**
- In a landing script, run the FULL PHPUnit suite after every merge from development, before the push. It costs about a minute per PR and would have stopped at the second landing.
- After a JSON union: scan lists of objects for a repeated `id` and for near-duplicate entries; treat every SCALAR conflict as a stop, never as "keep one side". A description that several changes append to needs concatenation.
- In lane briefs: a register test finds its seed BY NAME and asserts a FLOOR, never an index or an exact count.
- A phpmd finding that survives a fix may be the shared `~/.pdepend` cache ([[shared-analyser-caches-lie-under-parallel-lanes]]): rerun with `HOME=$PWD/.tmp/home`.
- The permission classifier refuses, even with the user's approval in the conversation: merging a PR the session itself authored (self-approval), edits that flip access-control tests (security test removal), and a push from a lane clone it refused before. Report them; do not split the command.

Path change and traps (c16bbb9a): the `lq-defects/.verify-logs/land.sh` script was deleted in a disk cleanup about 2026-10-04; replacement `/home/rubenlinde/memcap-work/lq-land/land.sh <pr> <branch>` (merges development, composer install, `npm ci` with heap cap, check:register, check:schema-l10n, check:specs, full PHPUnit, push, admin squash-merge; register/info.xml version conflicts keep the higher version). Fast-forward local development before `npm ci`. Wrapping land.sh in the `heavy.sh` one-heavy-job helper self-deadlocks (both wait for the same lock; 50 min stall with an empty log): run it directly. For a stacked chain, squash-landing each PR re-conflicts the l10n catalogues every step: merge development into the top, land only the top, close the lower PRs as included; resolve catalogues by key union with development's text winning (`~/memcap-work/portal-build/l3/union-l10n.py`), then `npm run l10n:build`, check:l10n-js, check:schema-l10n, check:specs.
