---
name: a-renamed-app-id-silently-hid-the-buildiq-button
description: "The orange Buildiq edit button vanished from all 21 fleet apps because nextcloud-vue looked up OC.appswebroots['openbuild'] after the app id shipped as buildiq, with no error anywhere."
metadata:
  node_type: memory
  type: reference
  originSessionId: fa07acd5-0910-477e-a459-50cf9da6b01f
  modified: 2026-08-31T02:53:39.398Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Reported 2026-08-30 as "Buildiq is installed but all apps are missing the orange
Buildiq button". Cause was the `-iq` rename, exactly as suspected.

`useBuildiqEditAvailability()` gated the button on
`useAppStatus('openbuild').enabled`, which is an **`OC.appswebroots` lookup keyed
by the Nextcloud app id**. openbuild shipped `<id>buildiq</id>` (#334), so the
map had no `openbuild` key, `available` stayed false, and
`CnBuildiqEditButton`'s `v-if` rendered nothing. **No error, no failed request,
no console warning** — the duck-typed-lookup no-op CLAUDE.md warns about.

Verified on the live instance: `OC.appswebroots` holds
`buildiq: "/custom_apps/buildiq"` and **no `openbuild` key at all**.

Two sites, both fixed in nextcloud-vue #868, released **2.25.1**:

| file | stale lookup |
|---|---|
| `useBuildiqEditAvailability.js` | `useAppStatus('openbuild')` — the button |
| `CnAppRoot.vue` `currentUserGroups` | `loadState('openbuild', ...)` — owner gate |

Both now check `buildiq` first and fall back to `openbuild`.

🔑 **NOT changed: `manifest.openbuildEditable`.** That is shipped manifest data
and stays frozen at its written spelling, per the rename rule.

⚠️ **The wrong key was a written-down assumption, and the test agreed with it.**
The docblock said *"The `openbuild` app id is unchanged by the rename, so the
lookup key stays as it is"* (true when written, falsified by #334), and the unit
test asserted availability by seeding `appswebroots.openbuild` — so it encoded
the same wrong belief and could never fail. Run every new case against the OLD
code first: [[hub_tests-that-cannot-fail]].

🔑 Peers of this class: `loadState` is namespaced by the **publishing** app's id,
and `/apps/<id>/...` URLs move too. Grep `src/` for the old id after any rename.

## The same rename hid in four more places, and grep could not see three

Sweeping buildiq's E2E afterwards, all four remaining failures were this same
defect, and the search that "proved" the file clean was the problem.

🔴🔥**AN ESCAPED REGEX HIDES FROM A PLAIN GREP.** Three sites matched a URL as

```js
/\/apps\/docudesk\/api\/templates(\?.*)?$/.test(resp.url())
```

`grep -c 'apps/docudesk'` returns **0** on that file, because the source escapes
its slashes. The file reads clean while three regexes still name the old id.
`waitForResponse` then never matched and the tests died on a 30s timeout, which
reads as a slow app rather than a pattern that can no longer match anything.
🔑 After a rename, grep the ESCAPED form too: `grep -rn 'apps\\/oldid'`.

🔴🔥**A DELETE OF A STALE KEY REMOVES NOTHING, SILENTLY.** The degradation test
simulated an absent app with `delete oc.appswebroots.docudesk` while the id was
`filinq`. Nothing was removed, `useAppStatus('filinq')` still reported it
installed, and the assertion failed for a reason unrelated to what it tested.
Same map and same class as the button, in the opposite direction: that one READ
a stale key, this one DELETED one.

⚠️ **A PR that changes only an E2E spec does not run E2E.** buildiq#618 came
back `41 pass, 0 fail` with `E2E Tests (Playwright)` = **skipping**. PRs into
`development` skip it by design; the PUSH run carries it. Merging is what
exercises the fix — confirmed on push run 33366919341, E2E completed success.
Taking the PR's green would have been claiming proof from a job that never ran.
