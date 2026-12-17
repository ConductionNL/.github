---
name: a-fuzzy-patch-hides-drift-until-the-patcher-gets-strict
description: composer-patches 1.x applies fuzzily and hides patch drift; 2.x uses git apply (zero fuzz) and the drift surfaces as a total build failure — and a fuzzy re-apply can produce syntactically invalid code that a grep check calls success
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-26T09:29:20.164Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

🔴🔥**A PATCH THAT ONLY APPLIES *WITH FUZZ* IS ALREADY BROKEN — THE FUZZY
PATCHER IS JUST NOT TELLING YOU.** `cweagans/composer-patches` **1.x** shells out
to GNU `patch` (fuzzy, tolerates offset + drifted context). **2.x** replaced it
with strict appliers (`git apply`, zero fuzz). hermiq's two llphant patches had
silently drifted for months; the 2.0 bump surfaced it as:

    No available patcher was able to apply patch ... to theodo-group/llphant

🔑**THE SYMPTOM LOOKS NOTHING LIKE A PATCH PROBLEM: ALL 11 CHECKS RED**, PHPUnit
and E2E and Newman included — because `composer install` aborted, so nothing ran.
A dependency bump that reddens *every* check is a build failure, not API drift.
(Same shape as keepiq's phpseclib 3→4, where `phpseclib4\` is a NEW ROOT
NAMESPACE, so every import vanished — closed as keepiq#444, not merged.)

🔴🔥**I REGENERATED THE PATCHES AGAINST THE WRONG VERSION — AGAIN.** The
dependabot branch locked llphant **0.9.12**; `development` resolves **1.0.1**. I
measured the branch I was standing on instead of the branch I was merging into.
See [[i-measured-the-wrong-version-three-times]].

🔴🔥**AND THE FUZZY RE-APPLY PRODUCED CODE THAT DID NOT PARSE.** At `fuzz 3`,
GNU `patch` inserted the `lastUsage` property **between the constructor
signature and its opening brace**. `grep -c lastUsage` returned 4 — a clean
"success". Only `php -l` caught it.
🔑**A COUNT CHECK CANNOT SEE SYNTACTIC VALIDITY. Lint the artefact.**

**Procedure that worked**: clone the EXACT resolved version, apply in the order
`composer.json` declares, hand-place anything that needs fuzz, then verify with
(1) `git apply --check` on a pristine tree — zero fuzz, zero offset, (2) `php -l`,
(3) a full `composer install`, and (4) grep the **vendored** file against a clean
checkout as a control (clean 1.0.1 has 0 of each marker). Shipped as hermiq#556.

Also commit `patches.lock.json` — the 2.0 reproducibility artefact.
