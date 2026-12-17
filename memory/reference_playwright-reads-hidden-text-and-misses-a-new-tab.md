---
name: playwright-reads-hidden-text-and-misses-a-new-tab
description: "Three e2e traps measured live: toContainText reads hidden nodes (vue-select's spinner), target=_blank means the page never navigates, and a panel can contain another role=tabpanel."
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-e2e-playwright
  visibility: public
---

Three dossiq e2e failures, none of them a product defect, all settled by opening
the page rather than by reading the code, 2026-09-08.

🔴 **`toContainText` READS `textContent`, WHICH INCLUDES HIDDEN NODES.**
vue-select renders `<div class="vs__spinner">Loading...</div>` into EVERY
`NcSelect` and hides it with `display: none`. So
`await expect(select).not.toContainText(/Loading/)` fails on a filter that has
rendered its options and is waiting on nothing. Measured: `display: none`,
height 0, text " Loading... ". 🔑 assert on the spinner's VISIBILITY
(`toBeHidden`), never on the container's text.

🔴 **`expect(page).toHaveURL(...)` AFTER CLICKING A `target="_blank"` LINK WAITS
OUT THE WHOLE BUDGET.** The link works; the page under test simply never
navigates. dossiq's Integrations settings link is one. 🔑
`const [popup] = await Promise.all([page.waitForEvent('popup'), link.click()])`,
then assert on `popup`.

🔴 **A TAB PANEL CAN CONTAIN ANOTHER `role="tabpanel"`.** The related-objects
widget renders its own `<section role="tabpanel">` inside the strip's panel, so
`strip.locator('[role="tabpanel"]:not([hidden])')` resolves to TWO elements and
every assertion on it fails as a strict mode violation. 🔑 take
`.cn-tabs__content`'s DIRECT children:
`.cn-tabs__content > [role="tabpanel"]:not([hidden])`. Six dossiq specs still
carry the descendant query and pass only because their tabs hold no nested panel.

Related: [[four-nc-vue-locator-traps-in-e2e]], [[a-widget-inside-a-tab-has-no-aria-label]].
