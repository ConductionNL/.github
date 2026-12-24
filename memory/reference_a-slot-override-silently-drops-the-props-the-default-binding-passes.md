---
name: a-slot-override-silently-drops-the-props-the-default-binding-passes
description: "Overriding CnAppRoot's #menu slot dropped isAdmin, so openregister's Admin settings entry rendered for nobody."
metadata:
  node_type: memory
  type: reference
  originSessionId: c63f71ff-7620-4d21-9497-b3d33f5e4d6d
  modified: 2026-09-03T20:04:02.634Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Found 2026-09-03. `openregister`'s Admin settings nav entry rendered for
**nobody**, on the app whose entire admin surface lives behind it. Its own e2e
(`tests/e2e/ci/app-chrome.spec.ts`) had been red on `development` since the
chrome change landed, and nothing else noticed.

**The mechanism.** `CnAppRoot` renders its default nav as

```vue
<slot name="menu">
  <CnAppNav :manifest :permissions :is-owner :is-admin :app-id />
</slot>
```

The slot carried **no scope**. openregister fills `#menu` with its own
`MainMenu`, which could only pass what it could reach itself (`manifest`,
`translate`). So `permissions`, `isOwner`, `appId` and `isAdmin` were all lost.
`isAdmin` defaults to `false` and `showAdminSettingsLink` is gated on it, so the
entry vanished with no error, no warning and no failing unit test.

🔑 **A default slot binding is not a contract, it is a default.** When you fill
a slot, every prop the default passed is yours to re-pass. Grep the library for
the fallback content before overriding a slot, and list what it binds.

🔑 **`OC.isUserAdmin()` being true proves nothing about the component.** The
value has to *arrive*. Probing the real DOM for the testid settled it in one
call where reading the code did not.

**The second defect, behind the first.** The spec asserted the href on the
element carrying the testid:

```js
const admin = nav.locator('[data-testid="cn-nav-admin-settings"]')
await expect(admin).toHaveAttribute('href', /…/)   // ← the <li>, not the <a>
```

`NcAppNavigationItem` puts the testid on the wrapping `<li>` and the `href` on
the anchor inside. So fixing the app alone would have turned "element not found"
into "attribute not found" and stayed red. **Fixing one defect can uncover a
second in its own test** — re-run the test after the fix rather than assuming.

Fixed in openregister#3389 (app computes `isAdmin` itself) and
nextcloud-vue#980 (the slot now carries all five bindings, with a test that
fails on the unfixed component with `Received: []`).

See [[a-page-type-component-must-read-the-spread-props-not-page-config]]
and [[patterns]].
