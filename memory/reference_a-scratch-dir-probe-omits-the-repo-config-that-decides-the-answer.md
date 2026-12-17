---
name: a-scratch-dir-probe-omits-the-repo-config-that-decides-the-answer
description: "I copied package.json+lock into a scratch dir to test installability, never saw the repo's .npmrc (legacy-peer-deps=true), and reported 10 of 21 fleet apps as broken when none were"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-27T18:27:00.997Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥**A PROBE BUILT FROM A FEW COPIED FILES MEASURES A PROJECT THAT DOES NOT
EXIST.** 2026-08-27 I tested "can this app be installed?" by copying
`package.json` (+ sometimes `package-lock.json`) into a scratch directory and
running `npm install --package-lock-only`. Ten of 21 fleet apps came back
ERESOLVE. I reported it as the day's biggest finding, opened ten PRs, and merged
them.

**Every one of those apps installed fine.** The repos ship a committed
`.npmrc`:

    legacy-peer-deps=true
    min-release-age=2
    min-release-age-exclude[]=@conduction/*

My scratch dir never copied it, so npm ran with different resolution rules than
the project ever uses. Measured afterwards on a FULL CLONE at the commit
*before* my fix: `npm install` rc=0 **and** `npm ci` rc=0.

🔑**Clone the repo and run the command in it. Do not reconstruct a project from
the files you think matter** — the decisive file is the one you did not think of
(`.npmrc`, `.yarnrc`, `.node-version`, `patches/`, a workspaces root).

## The tell was present for hours and I explained it away

CI ran `npm install` successfully on all ten apps the whole time. I read that as
*"CI passes `--legacy-peer-deps`, so it is papering over a real break"* — a
story that fit, and was wrong. The flag was not CI's; it was the repo's.

🔑**When your instrument disagrees with a working system, suspect the
instrument first.** "Everyone else's green is fake" needs far more evidence than
"my probe is missing something".

## The same harness produced a second false finding the same hour

`npm ci` in that scratch dir → EUSAGE on 8 of 10 apps → "I broke the locks".
A full clone of the same commit → **rc=0**. What exposed it was `git commit`
saying **"nothing to commit, working tree clean"**: the fix I was about to ship
was byte-identical to what was already there.

🔑**If a fix produces an empty diff, the bug is in the measurement, not the
code.** Stop and re-measure. I nearly opened 8 PRs describing a defect that did
not exist.

## What was real, so the correction stays honest

- pipelinq#1485 **is** real: `npm ci` EUSAGE in a genuine GitHub Actions job,
  caused by me deleting `package-lock.json` and regenerating it. A from-scratch
  resolve on Linux drops the cross-platform optional entries (12
  `@parcel/watcher-*`), and `npm ci` then rejects the tree.
  🔑**Update a lock in place; never regenerate it.** `git checkout <ref> --
  package-lock.json && npm install` preserves platform entries.
- The peer graph genuinely IS inconsistent; `legacy-peer-deps=true` conceals it.
  Pinning to the toolchain's real peers is worthwhile hygiene — but it is
  cleanup, not a rescue, and must not be described as one.

See [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[npm-peer-resolution-traps]] and
[[a-loop-that-continues-on-error-reports-a-blackout-as-success]].
