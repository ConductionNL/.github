---
name: a-file-level-merge-check-misses-content-loss
description: "After resolving merge conflicts with --theirs, 'no files were lost' is true and INSUFFICIENT — content inside resolved files is lost silently. Compare SYMBOL COUNTS across old-branch / merged / source, not file lists."
metadata:
  node_type: memory
  type: reference
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-20T21:50:45.517Z
  hub: hub_git-safety
  visibility: public
---

After a big `development → beta` sync I checked for damage by comparing FILE
LISTS: 824 files removed, and every one of them also absent from
`development`, therefore "0 files lost". True, and **insufficient** — I
reported the merge as correct and it was not.

No *file* disappeared. **Content inside files I resolved to development's
version did.**

**MEASURED 2026-08-20 (openregister #2636):** `inheritFromPublicDefault`
appeared **18 → 3 → 0** across old-beta / beta-after-merge / development. Old
beta had it in four files — two BACKEND (`ConfigurationSettingsController`,
`ConfigurationSettingsHandler`) and two FRONTEND. `--theirs` took
development's backend files, which never had the flag; the two frontend files
merged cleanly and KEPT beta's content.

Result: a checkbox in the **RBAC settings panel**, defaulted `true`, bound to
a backend that no longer existed. An admin toggling an access-control default,
and nothing persisting. Fixed in #2640 by aligning the frontend with
development.

🔑 **The check that works: pick symbols the branches disagree about and count
them on all three refs.**

    git grep -c SYMBOL <old-branch> -- lib src
    git grep -c SYMBOL <merged>     -- lib src
    git grep -c SYMBOL <source>     -- lib src

A count that lands BETWEEN the two inputs is the tell: neither side's value
survived intact, so the tree is a half-state. Equal-to-source is fine;
equal-to-old is fine; in-between is broken.

⚠️ **A mixed backend/frontend feature is the high-risk shape** — conflict
resolution is per-file, but the feature spans files, and only some of them
conflict. The ones that merge CLEANLY are the dangerous ones, because nothing
asks you about them.

🔑 **Also check the reverse direction:** `git diff --name-only <merged>
<source>` should be a short, explainable list. openregister's was 12 files;
doriath's and opencatalogi's were 118 and 11, which is how I found their syncs
had missed commits entirely and needed a second round.

Related: [[a-verified-fix-that-moves-the-number-by-zero]] (same family: the
metric was necessary but not sufficient), [[parity-not-green-is-the-merge-gate]].

An expression of [[patterns]]' one lesson: **name the LAYER your evidence
covers.** A file-level check is evidence about files, and I reported it as
evidence about content.
