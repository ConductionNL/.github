---
name: kvk-demo-programme
description: "KvK demo (30 Nov 2026): separate local docker stack with KVK house style (permission for a hackathon), KvK tokens verbatim, Fable boards, KvK case types as dossiq config; ledger ~/memcap-work/kvk-demo/STATE.md"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Started 30 Nov 2026 (Ruben). A KvK demo as a SEPARATE local docker stack (new repo ConductionNL/kvk-demo, on the
zuiddrecht snapshot model: snapshot/build.sh + seed.sh, pre-built ghcr image), not inside the Zuiddrecht stack.
Apps: dossiq + openregister + pipelinq, launchpad as intranet start page, thematiq.

- Styling: KvK's NL DS tokens VERBATIM in thematiq, from nl-design-system/themes `proprietary/kvk-design-tokens`
  (npm `@nl-design-system-community/kvk-design-tokens`). The set already shipped on thematiq development in #2081 (27 Nov 2026); the
  workspace checkout apps-extra/nldesign was 3 weeks stale and showed none, so read origin/development, not the checkout.
  thematiq#2373 (30 Nov) only added the hackathon permission to docs/reference/token-set-licences.md. Branch
  cloud/live-thematiq-kvk (PR #2083 closed) is superseded; its header-icon fix is on development.
  Fable draws boards under design-system `screens-src/kvk/`; build lanes match the apps to the boards.
- Licence: upstream LICENSE.md restricts the KVK house style to KVK. **KVK gave Conduction permission to use it for a
  hackathon (Ruben, 30 Nov 2026).** Scope is that hackathon; anything wider needs KVK again.
- Case types: modelled on kvk.nl procedures (research in ~/memcap-work/kvk-demo/procedures.md), shipped as dossiq
  configuration, never procedure-named code.
- Data: fictional companies, people and KVK numbers only; never Conduction's own KvK number.
- Ledger ~/memcap-work/kvk-demo/STATE.md, clones under ~/kvk-demo/.

**Why:** a fleet demo in KVK house style with realistic Handelsregister cases.
**How to apply:** resume from the ledger; keep the KvK seed out of ~/zuiddrecht (another lane owns it).

Related: [[zuiddrecht-demo-repo]] [[thematiq-follows-nl-design-tokens-verbatim]] [[thematiq-token-sync-and-new-set-checklist]] [[procedures-are-configuration-code-is-generic]] [[opus-for-design-agents]] [[demo-fixture-dates-must-be-offsets-not-dates]]
