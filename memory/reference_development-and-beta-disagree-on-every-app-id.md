---
name: development-and-beta-disagree-on-every-app-id
description: development has completed the iq rename for ALL 17 apps while beta/main still carry old ids — so neither id alone is correct and cross-app lookups need a newest-first LIST
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-26T09:29:00.600Z
  hub: hub_blast-radius
  visibility: public
---

🔴🔥**`development` HAS ALREADY COMPLETED THE iq RENAME FOR EVERY FLEET APP;
`beta` AND `main` HAVE NOT. NEITHER ID ALONE IS CORRECT.**

Measured 2026-08-26 from `appinfo/info.xml` (the only authority):

| branch | integriq | filinq | stackiq | dossiq | buildiq | keepiq | decidiq | larpinq |
|---|---|---|---|---|---|---|---|---|
| `development` | integriq | filinq | stackiq | dossiq | buildiq | keepiq | decidiq | larpinq |
| `beta`/`main` | openconnector | docudesk | softwarecatalog | procest | openbuild | doriath | decidesk | larpingapp |

⚠️**CLAUDE.md's "the rest are still old" is STALE** — it describes `main`. Always
read `?ref=development`; the Contents API and GitHub **code search** both default
to the DEFAULT branch, which is `main` on 8 repos. My first sweep reported
"shillinq 502 hits" — that was `main`, not the branch being worked on.

**Why it bites:** a cross-app id is a duck-typed runtime lookup. Hardcoding the
NEW id 404s / returns false against beta/main; keeping the OLD one does the same
against development. Both fail **silently**. See
[[a-cross-app-id-reference-is-a-runtime-lookup]].

**Fix shipped** = `FleetAppId`, a per-app shim holding a **LIST newest-first**
(`['integriq','openconnector']`) that returns whichever id the instance actually
registered. Added to openregister #2867, learniq #616, pipelinq #1437,
shillinq #1252. Duplicated per app deliberately — it should be DELETED once
beta/main catch up, and a shared package would outlive the problem.

🔑**THREE THINGS ARE KEYED ON THE APP ID, NOT ONE**: `isInstalled()`, the
**route name** (`openconnector.sources.show`), and the **URL segment**
(`/apps/<id>/`). Fixing only the first leaves two silent 404s.

🔑**A REMOTE INSTANCE CANNOT BE RESOLVED BY THE LOCAL `IAppManager`.** For
outbound HTTP to another server, probe candidates newest-first on 404 — but
**never probe a state-changing POST** (double-submit); pin it via config instead.

🔴**NEVER rename these**: OpenRegister **register slugs** (`setRegister('openconnector')`)
and any literal already written into stored data. Frozen forever — renaming one
orphans the records it names.

Remaining: ~5 **JS** sites (launchpad, pipelinq, learniq) still hardcode
`/apps/<old>/`. JS cannot call `IAppManager`; it needs the resolved id via
`IInitialState`/`loadState()`. Not yet done.
