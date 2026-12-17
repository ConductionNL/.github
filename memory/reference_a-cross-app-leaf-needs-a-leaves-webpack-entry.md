---
name: a-cross-app-leaf-needs-a-leaves-webpack-entry
description: "An OpenRegister leaf renders nowhere unless its app builds a `leaves` webpack entry, and the parity gate cannot see that neither half is on the page"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6dd7d729-c1e7-4fb0-9e2e-ca278a033932
  modified: 2026-09-11T07:21:08.923Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**An OpenRegister integration leaf renders on NO consuming page unless its
providing app builds a `leaves` webpack entry emitting `js/<app>-leaves.js`.**

OpenRegister's `LeafScriptListener` enqueues that file on the pages of apps that
consume OpenRegister, and SKIPS an app that ships no such file, silently,
because enqueuing a missing script would be a 404 in someone else's page. It
also only enqueues on apps that themselves ship a `lib/Settings/*register*.json`.

humaniq registered both halves of `humaniq-hours`, gate-24 compared them to each
other and passed, and the surface was dark on every dossiq case page for as long
as it shipped. **The gate compares the two halves; it never asks whether either
reached a page.**

🔑 The entry name is load-bearing. Rename it and the leaf turns off fleet-wide
with nothing reported.

🔑 Keep the entry THIN: it lands on every page of every consuming app. Import the
leaf registrations and nothing else, no router, no store, no app shell, no
`manifest.json`, no component library. humaniq's is 219 KB against an 11 MB
`main`. planninq's `src/leaves.js` is the reference.

🔑 The leaf mount gets `{surface, register, schema, objectId, integrationContext}`
from `CnDetailWidgetHost.integrationMountProps` and **no `title`**, so a
mount-mode leaf must render its own heading or it is a bare number on a card.

**How to check it live, in one line:** load a consuming app's page and look for
`custom_apps/<app>/js/<app>-leaves.js` in the network log, then read
`window.OCA.OpenRegister.integrations.list()` for the id.

Fixed in humaniq#412.

⚠️ **THERE ARE THREE CONVENTIONS FOR THIS JOB, AND A 404 ON `<app>-leaves.js`
DOES NOT MEAN AN APP IS DARK.** Measured live 2026-09-11: `hermiq-leaves.js` and
`decidiq-leaves.js` both 404, and I nearly reported both apps as broken. They are
fine. They load their client halves their own way, predating `LeafScriptListener`:

- humaniq, planninq: `leaves` entry, enqueued by OpenRegister's `LeafScriptListener`
- hermiq: its own `agent-leaf` webpack entry, `js/hermiq-agent-leaf.js`
- decidiq: `Util::addInitScript('decidiq', 'decidiq-integration-init')` in `Application.php`

**Check the NETWORK LOG and the registry, never the filename.** Load a consuming
page, look at what actually loaded, and read
`window.OCA.OpenRegister.integrations.list()` for the id and whether it has a
`mount`. An app absent from one convention is not an app absent from the page.

Instance of [[a-green-instrument-is-not-a-present-feature-adr-115]].

## A SECOND way a leaf goes dark: a constant the installed openregister does not have (2026-09-20)

Different cause, identical symptom, and this one hid behind a GREEN board.

openregister#3956 (2026-09-18 17:20Z) added `LeafDescriptor::LOADS_VIA_SHARED_ENTRY`
/ `LOADS_VIA_OWN_SCRIPT` and a `loadStrategy` constructor parameter. A leaf app that
passes them against an OLDER installed openregister raises
`Error: Undefined constant …LeafDescriptor::LOADS_VIA_SHARED_ENTRY`. Every one of
these listeners wraps registration in `catch (Throwable)` so one bad leaf cannot take
the catalogue down — so **the leaf is never contributed, nothing errors, and the
feature is simply absent.** One warning line in nextcloud.log is the entire trace.

**hermiq measured it live**: its agent leaf "NEVER REGISTERED AT ALL — seven
occurrences in nextcloud.log", on every page load. hermiq's fix was to drop the
argument entirely.

**planninq's fix is the portable one** (#627/#629, `RegisterProjectsLeafListener`):
check the capability before passing it, and check BOTH HALVES — the constant it reads
AND the parameter the constructor accepts, because a stub or partial backport carries
one without the other. Behind a `protected descriptorSupportsLoadStrategy()` seam so a
test can drive it. Degrade to "registers WITHOUT a load strategy", never to "does not
register".

🔑 **Three things that generalise beyond leaves:**

1. **CI green does not see this at all.** decidiq was GREEN on `development` while
   carrying two unguarded call sites. The version skew only bites at runtime against
   whichever openregister is installed. Grep the fleet for the call, do not trust boards.
   ⚠️ **But "dark" is NOT automatic — measure the render path per app.** decidiq's tabs
   KEPT RENDERING despite both leaves failing to register, because decidiq injects its
   own bundle (`Util::addInitScript(self::APP_ID, 'decidiq-integration-init')`,
   `lib/AppInfo/Application.php:198`) and the render path resolves surfaces from the
   CLIENT registry (`ObjectDetails.vue` -> `useIntegrationRegistry()`), which never reads
   `openregister.integrations.leaves`. Its real loss was SERVER-side: absent from
   `LeafRegistry`, from the capability, and from `LeafScriptListener`'s bundle catalogue.
   hermiq, which does NOT self-inject, lost the render too. I asserted decidiq was dark
   before checking; the lane refuted it by tracing the path.
2. **The sibling-app checkout served an openregister ~21 hours behind the branch tip**
   on two consecutive planninq runs, despite being a plain
   `git clone --depth 1 --branch development`. So the SAME commit goes red or green
   depending on which sibling the runner happened to fetch. Cause unestablished.
3. **Make the swallowed warning the assertion's failure message.** planninq's test read
   `actual size 0 matches expected size 1` for three days and told nobody anything.

Unguarded call sites found 2026-09-20 (humaniq 2, decidiq 2), both lanes dispatched.
Same family as [[a-logged-catch-around-a-store-write-turns-a-missing-schema-into-silent-evidence-loss]]:
a `catch` that only logs converts a version skew into a missing feature.

**A fourth failure mode, found 2026-09-20: the PARTIAL BACKPORT.** An openregister that
ships the `LOADS_*` constants but NOT the `loadStrategy` constructor parameter answers
`defined()` with YES and then throws `Unknown named parameter $loadStrategy`. So a guard
that checks only the constant still registers nothing. Check BOTH halves: `defined()`
AND a `ReflectionClass` scan of the constructor. Proven with a three-row harness
(post-#3956 control = 2 of 2 leaves, partial = 0 of 2, pre-#3956 = 0 of 2).

**Fleet sweep 2026-09-20: decidiq was the LAST unguarded app.** humaniq and planninq
carry the seam, hermiq removed the argument. Two loose threads: hermiq's comment now
asserts something FALSE about openregister development (both halves exist there), so its
leaf opts out of load-strategy verification for no live reason; and versioniq has no
`development` branch and was never assessed.

- First ask whether the app PROVIDES a leaf or HOSTS leaves (18 Sep 2026). portaliq declares no LeafDescriptor, so it needs no `leaves` entry. As a host it needs `installIntegrationRegistry()`, `registerBuiltinIntegrations()` and `registerLeafIntegrations()` in `src/main.js`; without them, no widget it declared rendered (portaliq#616).
- 19 Sep 2026: there are three loading conventions:
  - `shared-entry` (`js/<app>-leaves.js`)
  - `own-script` (`Util::addInitScript` on every page: hermiq, decidiq)
  - `already-present`
- openregister #3954 refused leaves on filesystem evidence and would have broken hermiq and decidiq; #3955/#3956 let a descriptor declare its convention, and only `shared-entry` without a bundle is refused.
- A `leaves` bundle is enqueued only on pages of apps that ship a register descriptor, so it never reaches Files, Photos or Settings.
- A `*leaf*` glob also matches leaflet map chunks.
