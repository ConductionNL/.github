---
name: a-sweep-over-empty-directories-reports-clean
description: "A fleet sweep said \"none\" for all 14 apps because the clones held zero test files; GitHub code search said 0 hits because it indexes default branches, not development."
metadata:
  node_type: memory
  type: reference
  originSessionId: 6d0fe027-52f8-4c66-9774-c7e3909eb1f5
  modified: 2026-08-28T09:09:53.176Z
  hub: hub_ci-probe-design
  visibility: public
---

**A SWEEP THAT FINDS NOTHING HAS TWO EXPLANATIONS, AND "CLEAN" IS THE LESS LIKELY ONE.**
Twice in one hour, on the same question, both instruments answered "nothing found" over nothing searched.

**1. `git clone --filter=blob:none --sparse` + `sparse-checkout set tests` materialised ZERO files.**
`grep -rl` over `$app/tests` then printed `none` for all 14 apps — a clean bill of health over empty
directories. The tell was an app I *knew* matched from an earlier probe still coming back `none`.
Fix: count what you are about to search, and print the count next to the verdict.

```
printf "%-14s %5s  %s\n" "$a" "$(find $a/tests -type f -name '*.ts' | wc -l)" "${hits:-none}"
```

With real counts (14–217 files/app) the same sweep found six apps vendoring their own manifest schema.

**2. `gh search code --owner ConductionNL "<string>"` returned 0 for a string I could see in the file.**
GitHub code search indexes the **default branch**. This fleet develops on `development`, so any file
that exists only there — or any line changed only there — is invisible. A 0-hit result says nothing
about the fleet. Verify the instrument by searching for something you know is present *on the
indexed branch* before trusting a negative.

**Why it matters here:** the sweep was deciding whether 13 open PRs would fail on an assertion. A
false "clean" would have shipped them to CI to find out. Related: [[a-discovery-predicate-narrower-than-what-it-collects]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]], [[a-scratch-dir-probe-omits-the-repo-config-that-decides-the-answer]].
