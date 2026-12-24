---
name: a-gitignore-substring-glob-swallows-real-source-files
description: "A `**/*references*` ignore rule silently swallowed MigrateUserPreferences.php — git add skips ignored files without a word, so the class was missing while info.xml went on registering it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-22T06:41:14.548Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

# A .gitignore substring glob silently swallows real source files

Found 2026-08-22 in planninq during the app-id rename pilot (planninq#336).

**What happened.** `.gitignore` carried a block commented *"Files with unusual extensions or no extensions that could be mistakes"* — someone's guard against junk a shell redirect leaves behind. Among the patterns:

```
**/*Analysis*
**/*references*
**/*encoding*
**/clearCache*
**/update*Settings*
**/setup*
```

`**/*references*` matches `lib/Repair/MigrateUser`**`Preferences`**`.php` — "P-references". Both the new repair-step class **and** its test were silently excluded. `git add -A && git commit` reported success; nothing warned.

**Why it is worse than a lost file.** `appinfo/info.xml` registered `OCA\Planninq\Repair\MigrateUserPreferences` under `<install>`, but the class was not in the repo. That does not fail a gate — it fatals at install time on a real deployment. The only reason it surfaced was the coverage gate noticing 43 added statements with zero added coverage, and a `gh api .../contents/...` returning **404** for a file that existed locally and appeared in no `git status`.

🔑 **`git add` skips an ignored file without a word.** A file that is present locally, passes every local test, and is absent from `git status` is indistinguishable from a committed file unless you ask the remote.

**Detection.** `git check-ignore -v <path>` names the exact rule and line. `git ls-files --others --ignored --exclude-standard` lists everything currently being swallowed — run it after adding files to any repo with a hand-rolled ignore block.

**The fix.** Restrict junk patterns to shapes real source never has: a space in the name (`**/PR *`, `**/adds *`) or an exact extensionless name. Never a bare substring glob — the same block was also waiting to eat any `AnalysisService.php`, `setupWizard.php`, `clearCacheCommand.php`, `EncodingHelper.php` or `updateUserSettings.php`. If junk slips through, ignore it by exact path.

**Generalisation.** Ignore rules are a silent filter between what you wrote and what you shipped, and nothing in the normal build/test loop reads them. Related: [[a-check-that-did-not-run-looks-exactly-like-one-that-passed]] · [[gitignore-then-commit]] (the inverse case: an ignore rule added while files at that path are already tracked).

Addendum (harvest 2026-10-26, session a2e60d1a, OpenRegister #4461, 2026-10-08): OpenRegister's `.gitignore` has a `**/setup*` rule, so a new test file named `setup...` (e.g. `setupDismissAction.spec.js`) is silently not committed. The lane renamed it `wizardDismissAction.spec.js`. Check `git check-ignore -v <file>` when a new test "passes locally" but never shows up in the PR.
