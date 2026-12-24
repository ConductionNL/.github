---
name: a-manifest-key-the-library-declares-but-does-not-render
description: nc-vue 2.31.1 validated headerActions[] and nav child order in its schema and ignored both at runtime; the schema is not the implementation
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---

`@conduction/nextcloud-vue` **2.31.1** shipped a manifest schema that ACCEPTS two keys its bundle never reads. `npm run check:manifest` passed, gate-22/30 passed, and neither feature existed at runtime:

- **`config.headerActions[]`** on a `type:index` page. `grep -c headerActions node_modules/@conduction/nextcloud-vue/dist/*.js` = **0** on 2.31.1, **28** on 2.36.4. Every "New blast" / "New article" button pipelinq declared was dead. The Blasts e2e hid it by navigating straight to `/blasts/new`; the Articles e2e clicked the button and exposed it.
- **A nav group's children ignored their `order`.** Marketing rendered Segments, Templates, Blasts, Blast performance, Lists, Articles: the `src/manifest.d/` FILENAME order, not the declared 10..50. (Same family as [[a-nav-groups-children-ignored-their-order]], nv#990.)

🔑 **The check that settles it in one line:** `grep -c "<key>" node_modules/@conduction/nextcloud-vue/dist/*.js`. A schema hit is not an implementation hit — `python3 -c "import json; print(json.dumps(json.load(open('.../app-manifest-v2.schema.json'))).count('\"headerActions\"'))"` answers 1 on the version that renders nothing.

🔑 **Where a declared header action actually lands on 2.36.4:** inside the page's own **Actions** menu (beside Refresh and Documentation), NOT as a standalone button. An e2e must open that menu first:
```ts
await page.locator('#content-vue').getByRole('button', { name: /^Actions$/ }).first().click()
await page.getByRole('menuitem', { name: /New article/i }).click()
```
`CnIndexPage.mergedHeaderActions()` drops an entry whose `id` is one of `refresh|import|export|copy|delete` (reserved) with a console warning.

Fixed for pipelinq by taking 2.36.4 (declared range was already `^2.31.1`; only the lockfile pinned it back). Verified: 86-test e2e sweep, and both features now render.
