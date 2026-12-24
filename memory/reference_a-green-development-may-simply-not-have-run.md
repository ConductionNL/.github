---
name: a-green-development-may-simply-not-have-run
description: "a PR fails a gate its base branch 'passes' — because the base has not run since the gate shipped; update-branch says already-up-to-date and the debt is real"
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-26T23:25:23.092Z
  hub: hub_release-and-branch-protection
  visibility: public
---

A PR fails a gate. `development` shows green. The obvious reading is "stale
branch, rebase it" — and it can be exactly wrong.

**Measured 2026-08-26, zaakafhandelapp#479:** gate-96 failed on 4 em-dash
strings. development's Hydra Gates job said SUCCESS. But:

- the PR's base was `3694d8e9`
- `development`'s head was `3694d8e9` — **the same commit**
- development's last push run was **two days earlier**
- `gh pr update-branch` answered *"already up-to-date"*: there was nothing to
  update TO

Same tree, opposite verdicts, because the gates are fetched from
`ConductionNL/.github` **at run time** and gate-96 arrived in between. The green
was not earned, it was merely old. Re-running development would have failed it
identically, and the next push there would have.

🔑 **A BRANCH'S GREEN DESCRIBES THE GATES AS THEY WERE WHEN IT RAN.** When the
gate suite is fetched at run time, an untouched branch silently drifts from
passing to failing without a commit. Compare the RUN DATES, not just the
verdicts.

🔑 **`update-branch` REPLYING "already up-to-date" IS THE TELL.** If the branch
cannot be made fresher and still fails, the finding is in the tree — fix the
code, not the branch.

**Distinguish three cases before acting**, all seen the same hour:

| symptom | reality | action |
|---|---|---|
| base ≠ dev head, fails | genuinely behind | `update-branch` |
| base == dev head, fails, dev "green" | dev's green is STALE; real debt | fix the code |
| fails on a file the PR never touched | pre-existing debt the PR merely surfaced | fix it, say why it is not yours |

The third is how two unrelated finds surfaced on PRs that changed nothing but
`.github/dependabot.yml`: openregister's only two phpcs ERRORS
(`lib/Notification/Notifier.php`), and zaakafhandelapp's four em-dashes. A PR
touching one YAML file cannot break PHP — so the failure is information about
the tree, not about the change.

Related: [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]],
[[a-conflicted-pr-silently-gets-no-ci]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]]


## 🔑 Get a FRESH verdict on the base: dispatch it

**Measured again 2026-09-02, shillinq#1463.** A one-line dependency bump
(package.json + package-lock.json, 2 files) failed `gate-53`
effective-manifest-crossref with "1 structural violation". development showed
SUCCESS — from **2026-09-01T19:04**, the day before.

Everything said the diff could not be the cause: gate-53 is diff-scoped on
manifest inputs (`src/manifest.json`, `src/manifest.d/**`, `menu-layout.json`,
`lib/Settings/*register*.json`) and the diff had none; the gate uses a
**vendored port** of buildManifest (hydra ships no node_modules) so it never
reads the installed library; both runs reported the same gate inventory (86
declared, so the gate had not changed); and running it locally against the same
tree passed with 13 warnings and 0 errors under every base. **17 sibling apps
took the identical change and went green.**

None of that is proof on its own. The proof is one command:

    gh workflow run "Code Quality" --repo ConductionNL/<app> --ref development

development, run TODAY, failed gate-53 with the identical message. The finding
was development's all along; yesterday's green simply predated it.

**So when a PR fails a gate its base "passes": dispatch the base and compare
today against today.** Do not reason from a green that is hours or days old,
and do not conclude from "my diff cannot touch this" alone — that is an
argument, and the dispatch is a measurement. Merging with the red check is then
defensible, and the reason belongs in a PR comment, not only in your head.
