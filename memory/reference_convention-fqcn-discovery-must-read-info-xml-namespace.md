---
name: convention-fqcn-discovery-must-read-info-xml-namespace
description: Cross-app discovery that guesses a namespace as ucfirst(appId) silently drops every app whose namespace is not one lowercase word; class_exists false is not an error.
metadata:
  node_type: memory
  type: reference
  originSessionId: 5498ddf8-6186-49e2-ab8c-9c7ab3dc2cf8
  modified: 2026-09-07T08:39:42.690Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Any cross-app lookup that builds a class name from an app id MUST read
`<namespace>` from that app's `appinfo/info.xml`. `ucfirst($appId)` is only
right when the id is one lowercase word.

**Measured 2026-09-07, portaliq.** `PortalContributionRegistry::resolveProvider()`
built `OCA\{ucfirst(appId)}\Portal\PortalContributionProvider`. Of 13 installed
providers it resolved 11 and silently dropped 2:

| app id | declared `<namespace>` | ucfirst guess |
|---|---|---|
| `zaakafhandelapp` | `ZaakAfhandelApp` | `Zaakafhandelapp` ❌ |
| `petstore` | `PetStore` | `Petstore` ❌ |

Zaakafhandelapp's entire `citizen` contribution, the case-handling surface a
citizen portal exists to show, never reached the portal. Fixed in portaliq#471
by resolving `IAppManager::getAppInfo($appId)['namespace']`, `ucfirst()` as
fallback. Live before/after: `citizen` went `[decidiq, dossiq, portaliq]` →
`[decidiq, dossiq, portaliq, zaakafhandelapp]`.

🔑 **`class_exists()` on an unloadable class returns `false`, it does not
raise.** So the app is skipped with no log line, no exception and no gate. This
is the same silent-no-op family as [[the-fleet-rename-took-cross-app-bindings-dark-everywhere]].

🔑 **PHP class names are case-insensitive, so this looks like it should work,
and that reasoning is wrong.** Insensitivity only helps once the class is
LOADED; the autoloader's path lookup is case-sensitive, so the file is never
found in the first place. Verify in a FRESH process checking ONLY the guessed
FQCN. My second probe said "reachable" purely because an earlier line in the
same script had already loaded the class under its real name.

🔑 **Both test layers can be green while this is broken.** Each app's own
provider test constructs its provider directly and never goes through the
derivation; the registry's own tests all used the app id `portaliq`, the single
id where guess and declared namespace agree. A regression test MUST use an id
whose namespace differs from `ucfirst`.

🔑 **An e2e with a second app does NOT cover this** unless that app's namespace
is non-trivial. `dossiq` declares `Dossiq` = `ucfirst('dossiq')`, so
portaliq#473's cross-app spec would have passed while zaakafhandelapp was dark.
It covers "discovery works at all", not the namespace class. Say so in the spec
header rather than letting a reader assume more coverage than exists.

OpenRegister's MCP discovery already had the right shape (alias → ucfirst FQCN →
info.xml `<namespace>`); see [[or-mcp-provider-fqcn-discovery]]. When
adding a new convention-FQCN seam, copy that ladder.

## The fix for this has a second-order cost: installing that app changes every e2e

Adding a contributing app to CI's `additional-apps` to make such a test real
CHANGES WHAT EVERY EXISTING PORTAL E2E SEES. portaliq#473 did exactly that and
turned `development` red: 3 failed, 96 passed, in `portal-document-download`,
`portal-notifications-dispatch` and `wmebv-submission-receipts`.

Cause: the portal opens on the FIRST content nav entry, built in
`getInstalledApps()` order. Those specs did `goto(PORTAL_PATH)` then filled a
form, which only held while portaliq was the sole contributor. With dossiq
installed the nav starts `dossiq Aanbestedingen …` and portaliq's `Voorbeeld`
is fifth, so they filled a form on a page that was not showing and failed on a
`getByLabel` timeout that READS LIKE A BROKEN FORM, not like navigation.

🔑 **It merged green because portaliq PR checks SKIP E2E; only the development
PUSH run has it.** 40 green checks did not include the job that catches this.
Before merging anything that changes the installed app set, expect the push run
to be the first real verdict.

🔑 Fix the SPEC, not the product: opening on the first contribution is correct
for a multi-app portal. portaliq#484 added `openPortaliqDemoPage()` so a spec
says which page it wants. Same lesson as the bug above, a test that assumes a
fleet of one hides fleet-of-many defects.
