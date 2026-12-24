---
name: app-chrome-seven-items
description: ADR-114's seven-item bottom-left chrome, complete and gate-enforced across the fleet
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

**Done 2026-09-04.** Every app's bottom-left chrome is the same seven items,
and gate-107 (`app-chrome`) hard-fails all five declared ones.

Final state, measured against `origin/development`:

- 20 manifest-driven apps, **gate-107 passes on all 20** with Store blocking.
- 18 carry a Store row. **keepiq is the one exemption** (its register declares
  no schemas, so an install could write nothing); thematiq is excused earlier
  by `pages.length === 0`; versioniq ships no `src/manifest.json` at all, and
  the runner guards on that file, so the gate never runs there.
- 19 carry a chrome e2e spec, **all 19 assert the Store row** (keepiq's asserts
  its ABSENCE).

The Store is declarative fleet-wide: openregister hosts the plane
(`GenericStoreService` / `GenericStoreInstaller` / `GenericStoreController`)
and an app adds a `type:"store"` page plus a top-level `store` block. **No app
ships a store backend.** Following decidiq's precedent none declare an
`installable` allowlist, because a configuration set exists to introduce
schemas the instance does not have yet.

🔑 An **empty** `installable` means install NOTHING, not install anything —
omitting the key and declaring `[]` differ on purpose.

Both ratchets are taken: Reports blocking 2026-09-03, Store 2026-09-04.
The exemption is a one-app list, not a measurement — see
[[a-wrong-measurement-is-worse-than-a-short-exemption-list]].

⚠️ Verifying any of this needs the right instrument, or it lies three
different ways: [[a-gate-run-from-the-wrong-cwd-or-a-stripped-tree-answers-confidently-and-wrongly]].

**Superseded as the target (ADR-126, hydra#800, merged 2 Dec 2026).** ADR-114's seven-item footer is no longer the rule: the footer keeps only Documentation, and Store, Reports, Features & roadmap and Flows move to the Advanced foldout. See [[advanced-foldout-order-and-main-menu-for-daily-work-only]]. The state above still describes what gate-107 enforced on 4 Sep; the gate change (ConductionNL/.github#972) was open on 14 Dec 2026, and it lets the old placement pass with warnings. "18 apps carry a Store row" does not mean 18 working stores: on 2 Dec, 16 of 18 apps had a `store` block without built-in items, so the page was empty when no source was configured.
