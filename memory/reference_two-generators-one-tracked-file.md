---
name: two-generators-one-tracked-file
description: "When two generators claim one tracked file they usually disagree on SHAPE, not just content — so the loser's `--check` mode can never pass, and a plain `npm run build` turns the next PR red for a change nobody made."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-16T07:50:46.210Z
  hub: evergreen-refs
  visibility: public
---

openregister#2491, fixed 2026-08-16 (PR #2521).

`docs/features.json` had two writers:

| generator | wired to | output |
|---|---|---|
| in-tree `scripts/build-features-manifest.js` | npm **`prebuild`** — every `npm run build` | `{schemaVersion, generatedAt, features:[5]}` |
| `.github/scripts/extract-features.py` | CI **`Features Check`** | `[ …22 entries ]` ← the committed file |

A contributor who ran `npm run build` merely to VERIFY a frontend change rewrote
a tracked file, and their next push went red on a job unrelated to their work.

🔑 **The tell is the SHAPE, not the count.** "22 vs 5" reads like drift you could
reconcile; object-vs-array means the loser is not a stale generator, it is not a
generator for this file at all — its `--check` mode diffs against its own shape,
so it was **permanently wrong regardless of content**. Check `Array.isArray` /
top-level keys before assuming two generators are the same generator.

🔴 **A spec can be the thing that is wrong.** Eight requirements in
`features-roadmap-menu` specified the removed script, its object shape, and a
webpack import of the manifest. None were true — the route had always used
`loadState()`. Fix the spec in the same change, and **do not restate a contract
the repo does not own** (the extractor lives in `ConductionNL/.github`); a copy
of a contract in a repo that does not own it is a copy that drifts.

**Fleet convention for this file:** generated at COMMIT time by a committed
`.githooks/pre-commit` (activated by `npm install`'s `prepare` and composer's
`post-install-cmd`), CI verifies READ-ONLY. CI must never commit a regenerated
file back to the branch it is judging.

**Both controls, before believing the fix:**
- negative — ran the OLD script from git history against an isolated copy:
  exit 0, array→object with 5 features, `extract-features.py --check` then
  **rc=1**. The reported bug, reproduced.
- positive — dropped one entry from a clean copy: `--check` **rc=1**. So the
  green on the real tree is a measurement, not a silence.
- the actual ask — `npm run build` rc=0 and `git status` reports no tracked file
  modified.

Related: [[quality-tooling]] · [[a-gate-that-emits-nothing-is-not-a-gate]]

**Root cause of dossiq's lost `category` field (20 Oct 2026):** dossiq's `.githooks/pre-commit` (via `core.hooksPath`) downloads `scripts/extract-features.py` from ConductionNL/.github@main whenever a commit touches `openspec/specs/` or `openspec/features.overlay.json`, and rebuilds `docs/features.json` from the overlay alone. `category` lived only in `docs/features.json`, so every spec commit stripped it from all 29 entries and DashboardControllerContractTest (roadmap) failed. Fix, two parts: .github `fix/extract-features-keeps-fields` (carry over fields the sources do not supply, `--check` applies the same carry-over, `category` is now a curated field) plus dossiq `fix/features-json-keeps-category` (category in the overlay for all 29 entries). Until the .github fix is on main the hook still strips it, so branches that touch a spec need the categories restored from development. Side effect: to drop an optional field for good, also delete it from `docs/features.json`. A docusaurus preset `extractFeatures.js` may write the same file and was not checked.
