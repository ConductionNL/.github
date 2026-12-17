---
name: routable-is-not-reachable
description: "A nav refactor's removals must keep each entry REACHABLE, not merely leave its route alive; and the local check:manifest validates only the BASE manifest, so the assembled one goes unchecked."
metadata:
  node_type: memory
  type: reference
  originSessionId: bd5c0ce0-33d2-48cd-9649-94b91e3e1842
  modified: 2026-08-20T11:50:23.424Z
  hub: hub_blast-radius
  visibility: public
---

**A PAGE WHOSE ROUTE STILL RESOLVES CAN STILL BE UNREACHABLE.** learniq
`menu-six-main-items` (2026-08-20) retired `DashboardAdmin`/`Teacher`/`Student`
from the nav with the written rationale "their pages stay routable". They were —
and nobody could get to them. The top-level `Dashboard` routes to `/`, which
renders only the user's **default** role view, so an admin who also teaches had
no way left to open the teaching dashboard.

ADR-044 §5 lists exactly three ways a retired entry may stay reachable:
**relocated into the foldout, folded into a card, or kept in the main nav**.
"Route still exists" is not one of them. `removals` may retire ONLY a duplicate
navigation entry whose page is reachable by another route.

🔑 **For every id in `menu-layout.json` `removals`, name the surviving surface
that reaches it.** If you cannot point at a menu entry or a card, it is an orphan.

## The gate that caught it, and the two ways it can lie to you

`gate-53 effective-manifest-crossref` → `removals-invariant` is the mechanical
check. Two traps around it:

1. **The local `npm run check:manifest` validates only `src/manifest.json`.**
   Post-fragment-split that file held 4 pages, so it passed with "Ajv 0 errors"
   while the *assembled* manifest (base + `manifest.d/*` + `menu-layout.json`)
   carried real schema violations — PascalCase widget ids where the v2 schema
   demands kebab-case. Only gate-53 assembles and checks the real thing.
   ⚠️ **A green `check:manifest` says nothing about the manifest that ships.**
   Expression of [[a-check-that-did-not-run-looks-like-one-that-passed]].

2. **A gate failing on a legitimate pattern may just be a STALE PIN.** Vendored
   hydra-gates **v1.8.0** built reachability from the menu tree alone, so all 42
   ADR-044 §4 card entries read as orphans — the gate failed the very refactor
   the ADR recommends. **v1.8.1** already computed a transitive closure over
   declarative route refs (`ROUTE_REF_KEYS`: route, viewAllRoute, rowRoute,
   clickRoute, onSuccessRoute) and credits the cards. 🔑 **Before "fixing" the
   gate, diff the checker against the newest tag / `.github@main`** — see
   [[hydra-gates-vendored-contract-shadows-the-real-one]] and its "CHECK THE TAG THE
   LOCKFILE PINS". Gates live in `ConductionNL/.github`, package
   `conduction/hydra-gates`.

Splitting the two apart mattered: of 45 removals, **42 were the gate's stale
blind spot and 3 were real orphans**. Fixing only one of those would have
shipped a defect or distorted the IA.

## A menu item may carry BOTH a route and children

`CnAppNav`: *"Route items are handled by `:to` and skip this path"* — so a
parent with `route` + `children` renders as a real link whose chevron expands
the children. That is how `Dashboard` keeps linking to `/` while hosting the
three role views at depth 2, instead of forcing a choice between them.

Related: [[an-expression-of-a-pattern-matches-the-pattern]].
