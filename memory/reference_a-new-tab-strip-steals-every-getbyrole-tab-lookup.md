---
name: a-new-tab-strip-steals-every-getbyrole-tab-lookup
description: Adding a tabs widget to a page body gave six labels a second owner; existing specs using getByRole('tab', …).first() silently switched to driving the new strip instead of the sidebar.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

dossiq's case detail had exactly one tab strip — the CnObjectSidebar — so specs
addressed its tabs unscoped:

```ts
page.getByRole('tab', { name: /Related cases|Gerelateerde zaken/i }).first()
```

Adding a `tabs` widget to the page BODY gave six of those labels a second owner,
earlier in the DOM. `.first()` then resolves to the body strip, so the spec keeps
running, keeps its name ("the Related cases **sidebar** tab"), and silently
drives a different surface.

⚠️ **`.first()` is what makes this silent.** Two matches without it is a
strict-mode violation that fails loudly and points straight at the cause. With
it, the spec passes or fails on the wrong widget — and a PASS is the bad outcome,
because it retires the coverage without telling anyone.

🔑 **Before adding a tab strip (or any labelled surface) to a page, grep the
suite for every label it will claim:**

```bash
grep -rn "Notes\|Files\|Related cases\|Sub-cases\|Appointments" tests/e2e --include=*.ts
```

Then scope the existing lookups to the surface they mean:
`page.locator('aside.app-sidebar, [role="complementary"]').getByRole('tab', …)`.

The same sweep is what catches specs that assert a widget which is now BEHIND a
tab and so no longer visible on load — a different failure with the same cause.
Two specs needed the tab click added; one hit (`deelzaak-case-email`'s
"Sub-cases" heading) was on another page and correctly needed nothing.

Instance of [[fixing-one-instance-of-a-defect-class]]: I fixed the first spec
when CI failed it, and only swept for the rest a round later.
Related: [[a-data-testid-lands-on-the-components-root-not-its-button]] — also a
locator resolving to something other than what its name says.
