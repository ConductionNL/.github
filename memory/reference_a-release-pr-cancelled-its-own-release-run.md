---
name: a-release-pr-cancelled-its-own-release-run
description: "A concurrency group keyed on the branch alone made a push and a PR share one lane, so opening beta→main cancelled the release branch's own quality run — and it surfaced as a red aggregator, because an aggregator whose deps are cancelled reports FAILURE"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6e50700b-8d3d-410f-8fa4-6d28df516b4e
  modified: 2026-08-27T16:41:43.226Z
  hub: hub_ci-run-state
  visibility: public
---

**2026-08-27, nextcloud-vue.** Releasing 2.20.0. PR #805 (`beta → main`)
showed a red `quality / Quality Report`. Nothing was wrong with the code.

```yaml
concurrency:
  group: quality-${{ github.head_ref || github.ref_name }}
  cancel-in-progress: true
```

For a **push**, `head_ref` is empty and `ref_name` is the branch. For a
**pull request**, `head_ref` is the branch. So a push to `beta` and a PR
whose head is `beta` both resolve to `quality-beta`.

🔴 **That is not an edge case — it is the release procedure.**
`development → beta` then `beta → main` guarantees a push to `beta` and a
PR headed by `beta`. Opening the release PR cancelled **all 26 real jobs**
of run 33071272493, the release branch's own run.

## Why it read as a failure and not as a gap

🔴🔥 **An aggregator whose dependencies are CANCELLED reports FAILURE.**
`Quality Report` `needs:` those jobs. So the PR displayed a red gate that
had measured nothing, and the only way to tell was to open the run and
notice every sibling job saying `cancelled`.

Red-that-is-never-real is the most expensive gate shape: it costs a full
runner matrix to produce and it teaches everyone to stop reading the
colour. See [[a-long-red-suite-trains-you-to-dismiss-real-defects]] and
[[a-cancelled-check-is-not-a-failed-check]].

🔑 The tell is the **sibling job conclusions**, not the aggregator's own.
🔑 `total=83, distinct=45` on a PR means two runs are attached — read the
latest entry per check NAME.

## The fix, and the thing I nearly got wrong

Fixed in #807 by putting the event in the key. **The rest of the fleet had
already fixed this** — openregister, opencatalogi, launchpad, shillinq,
portaliq and dossiq all suffix the group by event name. nextcloud-vue was
the **straggler**, which is the usual shape: the cluster gets fixed and one
repo outside it does not.

⚠️ My first sweep reported "no concurrency" for all six — a **false
negative**, because `grep -A2 '^concurrency'` misses a `group:` line that
sits 40 lines below a long comment. I only caught it because six identical
answers is the signature of a broken probe, not a finding. Check the file
SIZE before believing an empty grep — see
[[a-loop-that-continues-on-error-reports-a-blackout-as-success]].

## Adjacent: the beta channel published *below* stable

Same day: `beta` moved to `2.15.0-beta.6` while `latest` was `2.20.0` —
newer code, lower number. Stable tags are only ever created on `main`, and
`main` is never merged back, so semantic-release on `beta` could reach only
`v2.15.0-beta.5` and incremented that. Verify with
`git merge-base --is-ancestor v2.19.0 origin/beta`. A prerelease branch
needs the stable branch merged back after **every** release, or it drifts
permanently.
