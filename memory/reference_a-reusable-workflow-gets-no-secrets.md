---
name: a-reusable-workflow-gets-no-secrets
description: "A called workflow receives NO secrets by default; and mapping FROM a secret that does not exist yields an empty string silently, so the explicit mapping can look right and deliver nothing."
metadata:
  node_type: memory
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-24T20:13:28.576Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **A REUSABLE WORKFLOW RECEIVES NO SECRETS BY DEFAULT, AND AN EXPLICIT MAPPING ONLY COMPILES FOR *DECLARED* SECRETS.** ConductionNL/.github's `documentation.yml` read `secrets.CF_API_TOKEN` but never declared it under `on.workflow_call.secrets`. Twelve fleet callers therefore published to gh-pages and skipped the Cloudflare Worker — green runs, sites frozen on a May/June build for months. Fixed by declaring them `required: false` (.github#568).

🔴🔥 **THEN THE MAPPING ITSELF POINTED AT A SECRET THAT DOES NOT EXIST, AND THAT IS NOT AN ERROR — IT IS AN EMPTY STRING.** The twelve callers shipped `CF_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}`. The real org secrets are **`CF_API_TOKEN`** and **`CF_ACCOUNT_ID`**; `CLOUDFLARE_API_TOKEN` **is not a secret anywhere** (documented in conduction-website `.github/workflows/deploy.yml@development` lines 11-16, where someone hit the same thing). So the fix merged, every run stayed green, the Worker step stayed SKIPPED, and every site kept serving its old name.

🔑 **I ASSERTED THE SECRET NAMES WITHOUT READING THEM, AND WROTE THE WRONG ONES INTO THIS FILE AS A LESSON.** The earlier version of this memory claimed the org used `CLOUDFLARE_*` while the callee read `CF_*` — that was never measured, and it is false. Because the names match on both sides, `secrets: inherit` *would* have worked; the over-sharing objection to `inherit` still stands on its own, but the "names differ" argument was invented. **Check the secret name in a workflow that demonstrably deploys, before reasoning about delivery.**

🔑 **The asymmetry that hid the first bug:** `secrets: inherit` **compiles and silently under-delivers**; an explicit mapping for an *undeclared* secret is a **hard compile error**. The safer-looking option is the one that lies. But note the third state above — an explicit mapping for a *declared* secret whose SOURCE does not exist is silent too. Loud only in the middle case.

🔑 **Prefer an explicit mapping anyway**, because `inherit` hands over every secret the caller holds (signing cert/key, appstore token, deploy keys) for the sake of two values.

⚠️ **Ordering is a hard gate**: the callee's declaration must merge before any caller's mapping, since callers pin `@main`.

⚠️ **A subagent briefed on the GOAL ("let it see the token") reached for `inherit`** and shipped it to 12 repos. Brief the MECHANISM when the obvious route over-shares.

Related: [[a-check-that-reads-the-source-cannot-see-the-artifact]], [[the-instrument-reported-success-four-times]], [[a-verification-step-that-only-warns-is-not-a-check]].

- Env is not inherited either (about 11 Sep 2026). Gates 46 and 112-115 advertised a per-repo opt-in to blocking, but the shared workflow had no input for the flag, and a called workflow does not inherit the caller's env. Zero repos had opted in, and none could. Fix: declare a `workflow_call` input and merge it before any caller uses it, because an undeclared input is a workflow error.
