---
name: a-cross-app-id-reference-is-a-runtime-lookup
description: "Renaming another app's id in your code points a duck-typed lookup at a name nothing answers to — the integration silently no-ops instead of erroring"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6d0fe027-52f8-4c66-9774-c7e3909eb1f5
  modified: 2026-08-29T09:14:47.689Z
  hub: hub_blast-radius
  visibility: public
---

# A cross-app id reference is a runtime lookup, not a name

Caught 2026-08-22 during the fleet app-id rollout, by a subagent that checked reality instead of trusting my instruction.

**The mistake I made.** Having renamed the 14 GitHub repos, I told the rename agents to also update references to *other* apps' ids (`openconnector`→`integriq`, `docudesk`→`filinq`, …) "since the fleet moves together."

**Why it was wrong.** Only the REPOS were renamed. Ten of twelve apps still declare their OLD `<id>` on development — `filinq` is still `<id>docudesk</id>`, `integriq` still `openconnector`. A cross-app reference is not a brand mention; it is a lookup against the id that is actually installed:

```php
IAppManager::isInstalled('docudesk')
class_exists('OCA\DocuDesk\Service\SigningService')
const DOCUDESK_APP_ID = 'docudesk'
```

**The failure mode is silence.** These checks are duck-typed — the negative branch is "that app isn't here, skip the integration". Point them at a name nothing answers to and every integration silently no-ops (`skipped-no-docudesk`). No exception, no log, no failing test. You would disable working integrations across the fleet and nothing would report it.

🔑 **An identifier that another system answers to can only be renamed when THAT system's answer changes — and a duck-typed lookup turns the mismatch into a no-op instead of an error.**

**The rule.** Rename only the app's OWN id. Leave every reference to another app's id untouched, and inventory them, so a follow-up pass can move them once those ids actually land. Apps declare no `<dependencies><app>` entries on each other, so Nextcloud will not block a mismatched install either — there is no safety net above the call site.

**Related frozen-identifier classes found the same day** (humaniq): idempotency keys that double as crash-recovery probes (`HRMQ-NETPAY-`), CalDAV object URI prefixes (`hrmq-leave-` — renaming double-creates every synced event and orphans the originals), and a published CloudEvent type another app subscribes to by exact string. Plus the OpenRegister register slug, which orphans every object. All must stay on the old string with a comment saying why.

## The worst instance is in the SHARED LIBRARY, so one rename hits all 21 apps

2026-08-29, found while reviewing thematiq#419 (the `beta`→`main` promotion that
publishes `nldesign` → `thematiq` as a STABLE App Store release).

`@conduction/nextcloud-vue`'s `useScopedTheme` builds all three of its URLs from
a hardcoded app id, and **no caller passes `opts.appSlug`**:

    generateFilePath('nldesign', 'css', `tokens/${set}.css`)
    generateUrl('/apps/nldesign/api/token-sets')
    generateUrl('/apps/nldesign/api/contrast/evaluate')

`CnAppRoot` calls `useScopedTheme()` itself, so this is not one app's
integration — it is **every app that mounts the shell**. And every path in that
composable degrades to default styling *by design* (REQ-STA-1), so the rename
would have shipped the whole fleet rendering unthemed with nothing in any log.
The release existed to make the OpenCatalogi demo portal themed; publishing it
unchanged would have defeated its own purpose.

🔑**Before promoting a rename to a RELEASE, grep the shared library for the old
id, not just the apps.** A per-app reference breaks one integration; a
library-level one breaks the fleet, and it ships to the App Store, where there
is no version-ordering rule to walk it back ([[the-app-store-accepts-a-downgrade-with-a-200]]).

🔑**Both ids are live during a rename**, so pinning either is wrong. Fixed in
nextcloud-vue#840 by RESOLVING the id — try each candidate, remember the one
that answered — rather than assuming one. Old id first, since that is what is
deployed. Same shape as any other duck-typed lookup: ask, do not assume.

⚠️Not everything spelled `nldesign` is the app id. `theme.source === 'nldesign'`
is the DESIGN-SYSTEM id, an external Dutch-government standard that must never
be renamed — the same distinction thematiq's own `info.xml` comment spells out.

Related: [[an-app-id-rename-orphans-per-user-preferences]] · [[a-config-key-no-component-reads-is-a-comment]] · [[fleet-iq-renaming]].

## Corollary: freeze the literal on BOTH sides or the app looks in the wrong place

filinq, 2026-08-22. The backend correctly froze the Files folder holding every
generated document (`DEFAULT_OUTPUT_FOLDER_PREFIX = 'DocuDesk'`, commented).
The FRONTEND was renamed with the app — 41 `/Filinq` path literals across the
store, a sidebar guard and the anonymisation widget. Net effect: the app lists
a folder that does not exist, every existing document becomes invisible, and
nothing errors.

🔑 **A frozen literal has to be frozen everywhere it is spelled, not just
where it is defined.** After freezing anything, grep the NEW name across the
whole repo and ask of each hit: is this the same identifier? The backend
constant looked right in review precisely because the comment explaining the
freeze was sitting next to it.

Caught only by an e2e test asserting a seeded document appears in the listing
("the seeded document must be listed in /DocuDesk"). No unit test, no gate and
no type checker can see this — the string is valid either way.

## The CI-provisioning half of the same trap (portaliq, 2026-08-23)

Every PHPUnit and E2E cell in portaliq aborted before running a single test:
`Failed to enable required additional app 'nldesign'`. The theme app's `<id>`
had moved to `thematiq` on `development` — the very ref the workflow pins it
to. The **repo slug still redirects**, so the checkout succeeded and only
`occ app:enable <id>` broke. 🔑 **a rename breaks the ENABLE, not the CLONE**,
so the failure surfaces one layer downstream of where you would look.

🔴🔥 **FIXING ONLY THE PROVISIONING WOULD HAVE TRADED A LOUD FAILURE FOR A
SILENT ONE.** `PortalThemeResolver::THEME_APP` was hardcoded to `nldesign`;
enabling the app under its new id would have made CI green while the portal
rendered UNTHEMED — intact markup, readable text, no console message, no
failed request. The loud environment error was the only thing pointing at it.
🔑 **when a rename breaks something loudly, look for the second reference that
breaks quietly.**

Fix: accept EITHER id (`['thematiq','nldesign']`, newest first, resolved via
`isInstalled()`) rather than pick a flag day, since released builds still ship
the old id while `development` ships the new one. Deleted the old public
constant outright — a constant holding the stale value is what reintroduces
the bug.

⚠️ **`app` must be the `<id>` at the PINNED ref, and the answer differs per app
AND per ref.** buildiq pins the same fleet's docudesk to `main`, where the id
had NOT moved — "fixing" it to `filinq` by analogy would have broken a working
config. I checked each one instead of generalising, and only one of the two was
actually stale.

🔑 **The existing tests could not tell the ids apart**: they stubbed
`isInstalled()` to true for ANY argument, so they passed under either name and
would never have noticed the constant going stale. Proved the new ones were not
vacuous by narrowing the candidate list to the old id alone and watching them
fail.

---

## 🔴🔥 THE OTHER HALF, measured 2026-08-24: when the TARGET moves, YOUR reference dies

The 2026-08-22 lesson was "do not rename another app's id". The mirror case is worse, because it needs no mistake by you at all: **the other app renames, and your pinned reference stops resolving.** Four fleet apps were in that state at once, each silently:

| App | Pinned | Now | What stopped |
|---|---|---|---|
| dossiq | `OCA\Decidesk\Event\*` | `OCA\Decidiq` | listener never registered → ZGW Besluit stopped materialising |
| stackiq | `OCA\Decidesk\Event\*` | `OCA\Decidiq` | contract approvals stopped delegating |
| openregister | `OCA\Doriath\Service\*` | `OCA\Keepiq` | brokered credential store read as unavailable |
| decidiq | `OCA\Docudesk\Service\*` | `OCA\Filinq` | PDF delegation silently fell back |

🔑 **A `class_exists` guard going false is INDISTINGUISHABLE from the optional app not being installed** — which is the case the guard was written for. So the integration dying looks exactly like it never having been set up. Nothing errors, nothing logs, no test fails.

⚠️ **The two failure shapes differ and both mislead.** A guard that skips → silent no-op. A guard that fails CLOSED → throws *"decidesk is not installed"* **on an instance where it is installed**, pointing every reader at the wrong problem.

🔑 **The fix is a LIST, newest first, resolved to the first that exists** — never a pinned string. Keep the old spelling until no supported install ships it; dropping it breaks the integration in the *other* direction during a staggered upgrade, which is the window these broke in.

⚠️ **A list is only resilient if it SPANS the rename.** decidiq already had a candidate list — with the same old app's name twice. And the class list can move too: `Docudesk\PdfRenderService` has no Filinq counterpart, so a mechanical namespace swap would still have left an unresolvable candidate.

⚠️ **Namespace-resolve, not class-resolve, when a SET is required.** openregister needs all four services; a per-class fallback could resolve a half-set spanning both spellings — a store that exists on paper and fails on the first call.

🔑 **Test the property, not the literal.** An app can only follow another app's class name, so assert: the list names the current namespace, tries it FIRST, and still names the old one. Pinning one spelling then fails a test instead of silently disabling a feature.

**The sweep that finds them** (run it after any fleet rename):
```
grep -rl "OCA..Decidesk\|OCA..Docudesk\|OCA..Openconnector\|OCA..Doriath\|OCA..Procest\|..." */lib
```
then confirm each live with `class_exists` on old vs new — a name in source proves nothing.
