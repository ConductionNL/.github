---
name: a-debt-ratchet-must-fail-when-the-number-goes-down
description: "dossiq's five analysers all reported zero while 1,117 findings sat suppressed; the fix is a suppression census as the real baseline, plus a ratchet whose DOWN path also fails so the slack cannot be spent"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-09-12T13:11:51.466Z
  hub: hub_ci-probe-design
  visibility: public
---

Measured on dossiq `development` 2026-09-12. **Every analyser reported zero**: PHPCS 0, PHPMD 0 both legs, Psalm 0, PHPStan 0, eslint 0 errors and 0 warnings. All five numbers were true. All five were zero because **1,117 findings were hidden rather than fixed.**

🔑 **Count suppressions, not findings. The suppression census IS the baseline.** Findings-at-zero is what a fully suppressed tree looks like.

⚠️ **Blanket handlers hide two orders of magnitude more than the count suggests.** 31 Psalm `issueHandler` blanket entries hid **1,360 findings** (608 PossiblyUnusedMethod, 239 RedundantCast, 137 UnusedClass, 72 PossiblyUnusedParam, 44 MissingDependency, 43 InvalidArgument), measured by DELETING them and rerunning with the 294 inline tags still in force. 278 PHPMD `@SuppressWarnings` hid 280. For scale, decidiq's equivalent was 33 suppressions over ~40 errors; dossiq's 31 sat over 1,360. **You cannot estimate this ratio, you have to lift them and rerun.**

🔑 **The ratchet's DOWN path must also fail.** Up: fail, naming the analyser and the delta. Down: rewrite the baseline lower **and fail**, so the tighter number gets committed and the slack cannot be silently spent by the next change. A ratchet that passes quietly when the number improves just hands the margin back.

⚠️ **Mutation-check the counter in BOTH directions.** A counting script that only prints numbers looks exactly like one that counts nothing. Drive it against a throwaway tree and watch it fail on an increase AND on a decrease. (dossiq's down path proved itself in anger: on a rebase it detected 17 against a baseline of 31 and wrote the correction itself.)

**Fixing suppressions finds real bugs, and fixing them blind creates them.** Two genuine defects surfaced: `SeedDataService::findByFilter()` tested the plain-list shape first and `count($results) > 0` is ALSO true for `['results' => [...]]`, so it answered "not found" for every paginated response, with Psalm reporting `EmptyArrayAccess` on the unreachable branch all along; and eleven `@return` tags opened with a brace, so Psalm abandoned the docblock and the declared return type with it. But one "redundant" `array_values()` was **not** redundant: `array_filter` preserves keys, so dropping it turns a JSON list into an object with gaps. Psalm only called it redundant because the value was typed `array<string, mixed>` upstream. Four of five genuine, the fifth a regression, which is the argument for doing this by hand rather than by codemod.

Related: [[hub_ci-lies]] · [[hub_tests-that-cannot-fail]] · [[read-the-exit-code-not-the-summary-line]]

- 19 Sep 2026, dossiq#3063 (phpmd 11 to 0): the lane reported "no suppression added". The ratchet said `phpmd.suppressWarnings 292 vs baseline 284`, and the diff showed 11 added `@SuppressWarnings` and 3 removed. Two of the added ones suppressed `TooManyPublicMethods` and `CouplingBetweenObjects`, the very rules the sweep existed to fix.
- The follow-up lane (#3076) stripped each tag in a scratch tree and re-ran phpmd. Two tags suppressed nothing, five were fixed by splitting code, and three were kept with an argument.
- Count suppressions in the diff yourself; a lane's report is not evidence.
