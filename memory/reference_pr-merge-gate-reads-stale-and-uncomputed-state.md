---
name: pr-merge-gate-reads-stale-and-uncomputed-state
description: "Two GitHub API quirks broke my fleet auto-merge gate in OPPOSITE directions: `gh pr list` returns mergeable:UNKNOWN (silently skipping green PRs), and statusCheckRollup keeps STALE entries from superseded runs (blocking on a CANCELLED that no longer exists, and — once deduped naively — merging on stale green)."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-20T09:34:57.555Z
  hub: hub_ci-run-state
  visibility: public
---

Building an auto-merge loop over 209 fleet PRs, the gate was wrong three times,
each time in a way that looked like a correct verdict.

## 1. `gh pr list` never computes mergeability

`gh pr list --json mergeable` returns **`UNKNOWN`** for most PRs — GitHub
computes the merge commit lazily and the list endpoint does not trigger it.
A gate requiring `mergeable == "MERGEABLE"` therefore skips almost everything.

Measured 2026-08-20: the loop plateaued for four cycles at "0 merged" while
**24 green PRs sat unmergeable-by-omission**. `gh pr view` forces the
computation; re-querying 209 PRs turned 161 UNKNOWN into 204 MERGEABLE / 5
CONFLICTING.

✅ List cheaply to enumerate, then `gh pr view <n> --json mergeable` per
candidate before merging. Never trust `mergeable` from the list API.

## 2. `statusCheckRollup` keeps SUPERSEDED runs

The rollup is not one entry per check — it accumulates entries across runs. A
PR that failed at 20:55 and passed at 22:27 carries **both**, same `name`:

```
{"name":"quality / PHP Quality (phpcs)","conclusion":"CANCELLED","completedAt":"…20:55:23Z"}
{"name":"quality / PHP Quality (phpcs)","conclusion":"SUCCESS",  "completedAt":"…22:26:47Z"}
```

Counting any `CANCELLED`/`FAILURE` anywhere in the rollup blocks PRs that are
green now. Four PRs were held on nothing but stale entries.

Also drop names containing `${{` — a cancelled matrix job leaves an
**unexpanded template** (`PHPUnit (PHP ${{ matrix.php-version }}, …)`) that is
not a real job and never resolves.

## 3. 🔴🔥 The dedupe fix introduced the OPPOSITE bug

Deduping "latest per name" with `group_by(.name) | map(sort_by(.t) | last)`
merges on **stale green**: a still-running check has an **empty**
`completedAt`, an empty string sorts FIRST, and `last` therefore picks an
older COMPLETED entry. The gate reports `pending: 0` while CI is still running.

✅ A name is PENDING if **any** of its entries lacks a conclusion — decide that
BEFORE sorting:

```jq
group_by(.name)
| map( if (map(select(.c=="")) | length) > 0
       then {name: .[0].name, c: "PENDING"}
       else (sort_by(.t) | last) end )
```

🔑 **Both controls, every time.** A gate change needs a PR that must PASS and a
PR that must FAIL. Checking only that the fix unblocked something would have
shipped bug 3 — the red control (`bad=4`, named failing jobs) is what proves
the gate still says no.

⚠️ **Merging is a treadmill.** Each merge to `development` makes the release
bot open a fresh `chore(release): <version>` PR, and conflicts every sibling PR
touching `appinfo/info.xml`. 366 PRs merged and the open count fell 264 → 155,
not to zero. Expect to re-run `gh pr update-branch` in waves and to close
superseded release bumps (compare the generated timestamp version against
`development` before closing — some are NEWER).

Related: [[the-merge-gate-had-four-permissive-defects]] ·
[[gh-cli-reports-absence-as-success]] ·
[[a-green-run-list-can-be-all-non-quality-workflows]] ·
[[my-own-ci-waiter-read-3-of-34-checks-as-green]] · [[patterns]]
