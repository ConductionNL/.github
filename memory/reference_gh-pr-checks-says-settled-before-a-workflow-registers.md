---
name: gh-pr-checks-says-settled-before-a-workflow-registers
description: "gh pr checks reports all-green with no pending while a workflow is still queued and has registered no checks — gate merges on the check COUNT, not the colour."
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-27T19:17:08.526Z
  hub: hub_ci-run-state
  visibility: public
---

`gh pr checks <n>` returned **7 pass, 0 fail, 0 pending** for shillinq#1295. A
merge monitor keyed on "no pending" called that SETTLED. It was not: **Code
Quality was `queued` at that head and had registered no checks at all.**

Sibling apps on the same PR sweep showed 60–75 checks. Seven is the tell.

## The rule

Before merging, check **both**:

1. the **count** is comparable to sibling PRs in the fleet (not 7 where others
   run 60+), and
2. the **workflow** actually concluded at the PR head:

       HEAD=$(gh pr view <n> -R <repo> --json headRefOid --jq .headRefOid)
       gh run list -R <repo> -c "$HEAD" --limit 12 --json name,status,conclusion \
         --jq '.[]|"\(.status)/\(.conclusion // "-")  \(.name)"'

   Want `completed/success  Code Quality`. `pending/` means the green you are
   looking at describes a subset nobody chose.

⚠️ `gh run list --jq` **rejects `--arg`** (same trap as `gh api --jq`). Use
`-c <sha>` to filter by commit, or pipe to real `jq`.
→ [[jq-null-is-truthy-in-shell]]

## Same family

- a **CONFLICTING** PR runs no CI at all — 4 green checks looked like 41; the
  tell is again the COUNT → [[a-conflicted-pr-silently-gets-no-ci]]
- **GREEN + BLOCKED** = a required check that never RAN →
  [[the-release-loop-opens-prs-nobody-merges]]
- a **CANCELLED** check is not a failed one →
  [[a-cancelled-check-is-not-a-failed-check]]

All four are the same mistake: reading the colour of what ran instead of asking
what was supposed to run. → [[hub_ci-lies]]

---

## Confirmed again 2026-08-28, with the guard that actually fixes it

openregister#2979, minutes after a push:

```
$ gh pr checks 2979 --repo ConductionNL/openregister
8 checks | 8 pass          <- "settled, all green"
```

The same PR had shown **36 checks** ten minutes earlier. `Code Quality` — the
workflow carrying the 17k-test suite, phpcs, phpmd, psalm, phpstan AND the
coverage ratchet — was still `pending` at the RUN level, so not one of its ~28
job checks had registered. A naive waiter (`until pending == 0`) declared
`OR SETTLED / 8 pass` and exited.

Merging there would have merged before the only gate that could fail.

✅ **The guard: require a MINIMUM CHECK COUNT before believing any verdict.**

```bash
total=$(gh pr checks "$pr" --repo "$repo" | grep -c .)
[ "$total" -lt 20 ] && echo unreadable && return   # not "green", not "pending"
```

🔑 Three states, not two: **settled / pending / unreadable**. Collapsing
"unreadable" into either of the others is the whole bug — an empty or partial
read makes `grep -c pending` return 0, which reads as success. The same applies
to a transient `gh` failure: no output is not a passing PR.

🔑 Cross-check at the RUN level (`gh api repos/{r}/actions/runs?branch=...`) and
confirm every expected workflow reached `completed` for the CURRENT head sha —
run status is registered before its job checks are.

