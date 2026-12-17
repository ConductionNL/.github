---
name: ncvue-header-actions-ignore-combined-conditions-and-show-while-pending
description: "On a nextcloud-vue detail page the header action bar evaluated visibleWhen differently from the general condition checker: a combined condition was ignored, and an action shows while its server-side visibility check is still pending"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

Seen 2026-10-01 live on dossiq#3234 (Woo "Publish" header action): the action was declared to show only when the case is ready AND to the assignee or an admin. The PR's unit tests passed, because they used the library's general condition checker, which supports the combined form. On the real case page the header action bar still offered "Publish (Woo)" on an already published case, next to "Withdraw publication". Simple single conditions (the "Claim" action) worked.

Second defect in the same component: an action whose visibility depends on a request is drawn while that request is still pending, so for a moment it shows to people who should not see it (and any action listed after it can flicker the same way). dossiq#3234 worked around both by rewriting its conditions into the form the header bar supports; the library fix was reported, not made in that PR.

**How to apply:** test header-action visibility through the header bar itself (mount CnDetailPage or check live), never only through the generic visibleWhen evaluator; keep header conditions simple, and enforce the real rule server-side anyway.

Related: [[openregister-omits-self-archived-until-an-object-is-archived]]
