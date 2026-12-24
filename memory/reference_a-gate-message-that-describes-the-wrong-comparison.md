---
name: a-gate-message-that-describes-the-wrong-comparison
description: "gate-103 says \"byte-for-byte copy\" but compares parsed .js translation VALUES; an md5 sweep over l10n/*.json reported clean over a tree the gate was failing."
metadata:
  node_type: memory
  type: reference
  originSessionId: 6d0fe027-52f8-4c66-9774-c7e3909eb1f5
  modified: 2026-08-29T12:58:02.510Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥**A GATE'S PROSE IS NOT ITS PREDICATE. REPRODUCE A GATE BY RUNNING ITS OWN
CHECKER, NEVER BY REIMPLEMENTING WHAT ITS MESSAGE SAYS.**

2026-08-29. gate-103 `locale-duplication` fails with:

> N locale pair(s) are a **byte-for-byte copy** of another language

Taken at its word, I measured `md5sum l10n/*.json`. It reported **clean on a
tree the gate was failing**, twice — once for shillinq, and it only looked
right for buildiq by luck. What the checker actually does
(`hydra-gates/scripts/lib/check_locale_duplication.py`):

1. reads **`l10n/*.js`**, not `*.json` — the runtime bundle, not the source;
2. keeps only values that are non-empty AND **differ from English**;
3. compares two locales over their **shared** keys, and flags the pair when
   *every* shared translated value matches.

So two bundles with different key sets, different headers and different bytes
are still "a copy". The phrase "byte-for-byte" describes the *conclusion* the
author drew about how the file got there, not the comparison performed.

**The check that would have caught it:** the gate names its script. Fetch it
and run it against the tree — 30 seconds, and it prints the offending pairs by
name, which no proxy measurement gives you:

    gh api "repos/ConductionNL/.github/contents/hydra-gates/scripts/lib/<checker>.py?ref=main" \
      --jq .content | base64 -d > /tmp/c.py && (cd "$app" && python3 /tmp/c.py .)

⚠️**A parallel fix can also be incomplete against the real predicate.**
shillinq#1340 dropped nine bundles and the gate still failed on three more
(`ca=es`, `de=lb`, `it=rm`) — dropping what LOOKS duplicated does not
necessarily satisfy a semantic comparison. Re-run the checker after the fix,
not before.

🔑**Deleting a copied locale is the honest fix, but read the checker's own
advice first** — this one warns that blanking *keys* fails a different parity
gate. Dropping the whole bundle (both `.json` and `.js`, or the orphan is still
served) is what the fleet does; English fallback beats serving Czech to a
Croatian speaker. Identify which file of a pair is genuine from its **own
strings**, never from the filename: `es` "Acción/Creado" vs Catalan
"Acció/Creat".

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]], [[counting-declarations-is-not-measuring-the-feature]],
[[check-for-a-parallel-fix-before-building-one]], [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]] — gate-103 landed mid-session and reddened
apps whose last green run was hours old.
