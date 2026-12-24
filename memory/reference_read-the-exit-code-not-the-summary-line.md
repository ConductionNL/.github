---
name: read-the-exit-code-not-the-summary-line
description: "eslint printed \"0 errors\" and exited 2, phpunit printed \"OK\" and exited 1; three CI failures were reported as green because the summary line was read instead of $?"
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T04:47:27.336Z
  hub: hub_ci-local-verdicts
  visibility: public
---

**A tool's printed summary is not its verdict. `$?` is.** Three checks were
reported green to Ruben while failing, all from reading output tails
(dossiq#1791, 2026-09-03).

| Tool | What it printed | Exit |
|---|---|---|
| eslint | `✖ 823 problems (0 errors, 823 warnings)` | **2** |
| phpunit | `OK, but some tests were skipped!` | **1** |
| prettier | never run at all | - |

**eslint exit 2 with zero errors** = a config-level failure, printed to **stderr**
where a piped `| tail` never shows it:

```
There are suppressions left that do not occur anymore.
```

`eslint-suppressions.json` (139 entries here). Deleting the code a suppression
covers makes it unused, which is a hard error. `--prune-suppressions` fixes it.

⚠️ **A suppression for a DELETED file is never reported unused**, because eslint
never lints a file that does not exist and so never visits its entry. Ten of the
eleven pruned here had been dead on `development` for days while it stayed green.
Only the one for a SURVIVING file (`src/customComponents.js`, whose `console.error`
went with the removed handler) flipped the exit code.

**phpunit exit 1 with zero failures**: `phpunit.xml` sets `failOnRisky="true"` and
`beStrictAboutCoverageMetadata="true"`. One RISKY test reddens all six matrix
cells at `Tests: 2922, Failures: 0`. See
[[phpunit-goes-red-on-risky-only-when-coverage-runs]] — risky needs a
coverage driver, so a box with no xdebug/pcov CANNOT reproduce it.

🔑 The habit that works, and the only one that caught all nine:

```
for s in format lint stylelint test:unit; do npm run $s >/dev/null 2>&1; echo "$s: $?"; done
```

Never `| tail` a check you intend to conclude from.

Related: [[hub_ci-lies]], [[gh-secondary-rate-limit-reports-a-full-quota]].

## A BACKGROUND TASK'S "exit code 0" IS THE WRAPPER'S, NOT THE WORK'S (2026-09-12)

A `run_in_background` Bash task reported **"completed (exit code 0)"** for a
`composer check:strict` that had actually **failed**. The wrapper was
`cmd > log 2>&1; echo "STRICT=$?"` and the notification reported the shell's
status, not composer's. The log said `SOME CHECKS FAILED`.

🔑 **Never accept a task notification's exit code for the work.** Read the log
for the tool's own verdict line, and echo the real `$?` INTO the log.

Same shape, same day: `composer install ... -q` printed its USAGE text because
`-q` is not a valid option, did nothing, and `echo $?` after a pipe reported
`tail`'s 0. And `openspec validate --specs 2>&1 | tail -15` printed `EXIT=0`
which was `tail`'s. Use `${PIPESTATUS[0]}`, and prefer no pipe at all.

🔑 **Baseline before blaming your branch.** openregister's `check:strict` exits
1 on `development` too: phpstan reports 1000+ errors repo-wide (capped at 1000)
and phpunit exits 1 on the single runner warning "No code coverage driver
available" with `failOnWarning="false"` and zero failing tests. Proving a
failure is pre-existing takes one checkout of the base ref; claiming it without
that is a guess. Scope phpstan to the touched files for the honest answer:
`phpstan analyse <the five files>` returned `[OK] No errors`.
