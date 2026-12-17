---
name: retiring-a-menu-entry-breaks-the-e2e-that-asserts-it
description: "gate-53 green on a menu removal says the pages stay reachable; it cannot see the e2e spec that asserts the nav LINK, so development's Playwright run goes red after the merge."
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

**dossiq#1583, 2026-09-01.** ADR-112 retired three report leaves and replaced
them with one Reports page of cards. Every gate passed: gate-53's
removals-invariant was satisfied because `removalsReplacedBy` named a reachable
page, gate-104 passed, gate-22 passed. It merged.

**The development Playwright run then went red.** `navigation.spec.ts` asserts
every nav link it expects:

```
1 failed / 143 passed
> await expect(nav.locator(`a[href$="${href}"]`)).toHaveCount(1)
  - unexpected value "0"      // href was /doorlooptijd
```

It also asserted a visible **"Reports" group toggle**, which had become a footer
link. Both were deliberately gone.

🔑 **gate-53 reads the MANIFEST. An e2e spec is not in the manifest.** A green
removals-invariant means "the replacement page exists and is reachable", never
"nothing else asserted the old entry".

🔑 **Before retiring any menu entry, grep the e2e suite for it** — the href, the
route and the label:
```
grep -rn "<route>\|<label>" tests/e2e/
```
Specs that `goto()` a URL survive (the pages stay routable, which is the point).
Specs that CLICK the nav or assert a link do not.

🔑 **pipelinq is the case that shows the cost of not looking.** Its
`rapportage.spec.ts` carries two tests that click the sidebar for exactly the
entries an ADR-112 rollout retires — added by pipelinq#687 *because those pages
had been orphaned with no way in*. Retiring the entries silently would have
re-broken the thing #687 fixed while the gates stayed green.

🔑 **The fix is not to delete the assertion.** Re-express it through the new
route: navigate via the replacement page and assert the reader still arrives.
Then add the assertion that was missing — that the replacement entry EXISTS —
because without it the spec goes green on a change that lost the surface
entirely. That is the ADR-044 no-functionality-loss guarantee, tested.

Related: [[a-gate-finding-is-a-question-not-an-instruction]],
[[e2e-lies]] in [[patterns]].
