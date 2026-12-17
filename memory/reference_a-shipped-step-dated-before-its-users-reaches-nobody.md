---
name: a-shipped-step-dated-before-its-users-reaches-nobody
description: A walkthrough step marked sinceVersion equal to the existing tour is never shown to anyone who already onboarded — and the gate that demanded it reports PASS.
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-27T17:23:47.299Z
  hub: hub_ci-local-verdicts
  visibility: public
---

shillinq #1292 added the `see-flows` walkthrough stop that gate-70 demanded, and
marked it `sinceVersion: "1.3.18"` — the same version as every other step in the
tour. The manifest schema says exactly what that field does:

    "sinceVersion": Semver the step was introduced in; drives the
                    "what's new" composition.

So a step claiming to have existed since 1.3.18 is **not new** to anyone who
already completed the 1.3.18 tour. The stop shipped and would never have been
shown to the users it was written for.

🔑 **The gate reported PASS the whole time**, because the step genuinely IS in
the manifest. gate-70 asks "does a step target the flows surface"; it cannot ask
"will anyone be shown it". Satisfying the check and reaching the user are
different questions, and only the first one is automated.

🔑 A parallel session (#1291) built the same stop independently and got this half
right — it bumped the manifest to 1.4.0 and dated the step accordingly. Its copy
could not land (em-dashes, refused by gate-96 against voice.md §8), so the two
PRs were each half correct. Fixed in #1296. See
[[check-for-a-parallel-fix-before-building-one]] — the delta to salvage
was not a missing straggler this time but a field I had filled in wrongly.

**How to apply:** when a gate asks you to ADD a user-facing thing, ask separately
who will be shown it and when. For a versioned surface, the new entry must
declare the version it was ACTUALLY introduced in, and the container version has
to move with it. Leave the pre-existing entries on their real versions:
back-dating re-shows a finished tour, forward-dating erases real history.

Related: [[a-diff-scoped-gate-passes-by-not-looking]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
