---
name: the-flows-page-types-are-deprecated-in-nc-vue
description: nc-vue deprecates the `flows` and `flow-detail` page types; canonical is index+entitySource plus `flow`.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`nextcloud-vue/src/components/CnPageRenderer/pageTypes.js` marks the dedicated
`flows` and `flow-detail` page types **DEPRECATED**, kept only so the fleet can
migrate without a flag day. The canonical flow surface is:

- index: `type: "index"` with `config.entitySource: "flows"`, `config.app`, and
  `config.rowRoute` naming the detail page **by route name**
- detail: `type: "flow"`

Without `rowRoute` the row click and the Edit action fall back to the source's
own `/flows` path rather than the page the manifest declares.

The last deprecated users were humaniq, opencatalogi and decidiq (`flow-detail`
only); hermiq was already canonical but had no `rowRoute`. PRs of 6 Nov:
humaniq#866, hermiq#1312, decidiq#1937, opencatalogi#2389. Copying an older app can
still propagate the deprecated form.

**A grep for the page types misses the live bug.** On 5 Nov a further 11 apps had
the canonical types but no `rowRoute` in their base manifest (keepiq, filinq,
buildiq, integriq, learniq, launchpad, larpinq, portaliq, shillinq, stackiq,
pipelinq). Without it a row click does nothing: proven live on hermiq and decidiq
on :8080. The `flows` type had no such gap, because CnFlowsPage opened rows itself.

To test a branch live without touching :8080, build it and serve `js/` through
Playwright `page.route`; the same run without the route is the control. ADR-110 Decision 4 is
about the components and the `app` scoping, not the spelling, so a gate must
accept both.

ADR-077 names `SitemapOutline` as the canonical glyph for the workflow concept.
Much of the fleet ships `Sitemap` instead.

Related: [[app-chrome-seven-items]].
