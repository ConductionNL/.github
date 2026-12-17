---
name: a-stale-dependabot-branch-blames-the-bump
description: "A dependabot branch tests a bump against code that has since been fixed, so the tool gets blamed for findings the codebase already resolved"
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-21T05:54:58.659Z
  hub: hub_ci-stale-world
  visibility: public
---

**A DEPENDABOT BRANCH TESTS THE BUMP AGAINST CODE THAT HAS SINCE BEEN FIXED.**

phpcs 3.13.6 → 4.0.4, three repos at once (pipelinq #1173, decidesk #525, hermiq #364), 2026-08-21. All three failed `PHP Quality (phpcs)` with **exit code 3**. Rebuilding the identical bump on current `development` is clean in all three.

🔑 **I GOT THE CAUSE WRONG FIRST, AND SHIPPED IT IN THREE PR BODIES.** I compared lockfiles, saw `conduction/hydra-gates v1.8.0` on the branches vs `v1.8.2` on development, and wrote that v1.8.0 "predates phpcs 4 and its sniffs cannot load under it" — plausible, and never tested. One command refuted it:

```
hydra-gates v1.8.0 + php_codesniffer 4.0.4, current code  →  exit 0
```

**The version difference was a red herring.** The real cause: phpcs 4 tightened two inline-comment sniffs, and the older branch code tripped them —

```
ERROR | [x] No space found before comment text; expected "// end..."
ERROR | [ ] Inline comments must start with a capital letter
```

at `//end`-style sites (`};//end match.`). 2 errors per file: pipelinq `SmsProviderFactory.php:108` + `ActivityTimelineService.php`, decidesk `Activity/DecideskProvider.php:145`, hermiq `Service/Llm/ProviderFactory.php:416`. Those exact lines were fixed on development in the interim (`};// End match.`), which is why the rebuild is clean.

So exit 3 was **a real verdict about the code**, not broken wiring. Calling it a "processing failure" was also wrong.

⚠️ **THE FIX WAS RIGHT FOR THE WRONG REASON.** "Rebuild on current development" was correct and the measurements held — which is exactly why the bad diagnosis survived: a green result feels like confirmation of whatever story you told about the red.

**Before naming a cause from a version diff, run the old version against the current code.** A lockfile diff shows every field that differs, and only one of them is usually load-bearing.

⚠️ **Do the experiment in a THROWAWAY copy.** My probe tree ended up with a mixed gates/phpcs state and reported `exit 2` for warnings-only, contradicting the clean tree's `exit 0`. I nearly built a second wrong claim on it. See [[my-own-checkout-contaminated-my-measurement]].

Open thread: phpcs 4's exit codes are a bitmask, while the shared CI wrapper is written for phpcs 3's `0 clean / 1 warnings / 2 errors` and maps only exit 1 to pass. Nothing breaks today (warnings-only exits 0 in a clean tree), but the two do not agree about the numbers — worth checking before the rest of the fleet moves to phpcs 4.

Related: [[verify-the-premise-before-hunting-the-cause]], [[hydra-gates-vendored-contract-shadows-the-real-one]]
