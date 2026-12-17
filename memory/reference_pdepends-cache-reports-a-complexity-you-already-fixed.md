---
name: pdepends-cache-reports-a-complexity-you-already-fixed
description: "PDepend caches parsed ASTs in ~/.pdepend, so phpmd keeps reporting a complexity finding after the method is split; scanning a subdir and its parent then disagree about the same file."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

**2026-09-01, dossiq.** `buildOrganisation()` tripped phpmd's
CyclomaticComplexity and NPathComplexity. I split it, and phpmd kept reporting
the OLD numbers — same line, same counts (10 / 384) — against a method that no
longer had them.

The tell was a contradiction no correct tool would produce:

| scan | verdict |
|---|---|
| `phpmd lib/Service/PartnerMigrationService.php` | exit 0, clean |
| `phpmd lib/Service` | exit 0, clean |
| `phpmd lib` | **exit 2, flags that file** |

Same file, same ruleset, three different answers. `~/.pdepend` held **7.3 GB**
of cached ASTs and was serving a stale parse on the wider scan.

```
rm -rf ~/.pdepend
```
and the `lib` scan went clean.

🔑 **A phpmd finding that survives the fix is a cache, not a defect.** Before
re-editing code to satisfy it, clear `~/.pdepend` and re-run.
🔑 **Disagreement between a narrow and a wide scan of the SAME file is the
signature.** A real finding does not depend on which directory you pointed at.
🔑 `~/.pdepend` grows without bound — 7.3 GB here. Worth clearing on a disk
sweep; see [[dev-environment]].

⚠️ I nearly missed this because I first "verified" the split with
`phpmd … | head -4; echo $?`, which reports **`head`'s** exit, not phpmd's →
[[head-on-a-pipeline-sigpipes-the-command-and-reports-zero]]. Two instruments
lying in the same investigation, in opposite directions: the pipeline said
clean when it was dirty, the cache said dirty when it was clean.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[a-full-tree-phpmd-run-oom-kills-the-host-and-the-session]].

**Recurred 21 Oct (filinq FQ-S0):** whole-lib `composer phpmd` reported `SigningService` at complexity 53-56 and `createRequest()` at 104 lines while the file on disk had 95 lines and a single-file run was clean; it got WORSE after a real reduction. `HOME=<fresh dir>` fixed it. Inside `composer check:strict` the inner `composer` wrapper reads `$HOME/.local/share/composer.phar`, so symlink that into the fresh HOME and set `COMPOSER_HOME=~/.config/composer`, or every sub-check fails with "Could not open input file". 🔑 When phpmd disagrees with the file, rerun with a private HOME BEFORE refactoring.

**Seen again 2026-10-29 (SIG lane L7b, opencatalogi #2030):** full `phpmd lib` reported the old `getDirectory()` (171 lines, CCN 26) at the NEW line number after the split, while a single-file run was clean; ~/.pdepend was 8.7 GB. A lane-private HOME (with `~/.local/share/composer.phar` symlinked into it so the composer wrapper still starts, plus `COMPOSER_HOME=~/.config/composer`) gave exit 0 for the whole `check:strict`.

**The empty-HOME fix is single-use (30 Oct, dq-build-3, dossiq#4876).** `HOME=<empty dir>` only helps on the first run: that run writes `.pdepend` INTO the empty dir, so a second `check:strict` with the same HOME reported the pre-refactor `register()` complexity again, while a targeted phpmd on the same file passed. Fix: `rm -rf <dir>/.pdepend` before every phpmd run, or use a fresh dir per run. Also, the `composer` wrapper reads `$HOME/.local/share/composer.phar`, so an empty HOME needs that symlink, and every `composer phpmd` needs `COMPOSER_PROCESS_TIMEOUT=0` (phpmd on dossiq's lib takes more than 300 s).
