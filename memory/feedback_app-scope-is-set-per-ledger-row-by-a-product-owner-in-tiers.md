---
name: app-scope-is-set-per-ledger-row-by-a-product-owner-in-tiers
description: "Ruben, 17 Nov 2026: an app's scope is set per capability row in its parity ledger by a named internal product owner, who gives every row a tier poc | mvp | production | later | nee; the app's tier is computed from its rows"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: 4ea3990d-b997-4598-99a5-e8efa0208e94
  modified: 2026-11-17T20:49:08.190Z
  visibility: public
---

Ruben, 17 Nov 2026 (chose all three recommended options):

- **Where scope lives:** `<app>/openspec/parity/scope.json`, keyed by the row ids of `capabilities.json` (capabilities[] + pending[]). Schema: hydra `.claude/skills/parity-verify/scope.schema.json`. NOT inside capabilities.json, because that file is re-issued from the market corpus and a sync would wipe the decisions. Not gap-decisions.json either, which only covers gaps. Not spec headers, not `features.json`, not Spectr's `canonical_features`.
- **Who decides:** a named internal product owner per app. That PO triages every row, `pending[]` included, and records `tier`, a reason, `decidedBy` and `decidedOn`. Ruben decides only on escalation and fleet-wide choices.
- **Tiers:** `poc | mvp | production | later | nee`. They replace the old labels:
  - spec-header MVP becomes mvp
  - V1 becomes production
  - Enterprise becomes later
  - gap-decision `defer` becomes later
- **Tiers are exit criteria, not buckets.** An app's tier is computed: it has reached a tier once every row at that tier or lower is `built`.
  - **POC:** the core flow works as a happy path on demo data, and the main screens have boards.
  - **MVP:** every mvp row is built, with specs, scenarios, boards, green gates and a11y. The app installs as a beta.
  - **Production:** on top of MVP, the tender and law rows, migration and import, admin, e2e coverage and a capability page. Status `stable`.
- **Where the PO works:** a new per-app scope view on identity.conduction.nl/screens, in design-system. `scripts/screens/capabilities.py` already joins the ledgers into `capabilities.json` there. Decisions go back as PRs to `scope.json`.

- **The PO (Ruben, 17 Nov 2026):** one named colleague is the PO for all apps, for now. The first apps are thematiq and launchpad, not dossiq.

**Why:** the toolchain had four tier vocabularies that did not connect:
- `Feature tier` MVP/V1/Enterprise in spec headers
- `stable/beta/soon` in features.json
- the release ladder
- `defer` with no target

It also had no moment where a PO decides before a spec is written. team-po reviews a change only after it is written and does not read the ledger.

**How to apply:**
- State on 17 Nov 2026:
  - ADR-123 + schema: hydra#786.
  - Claude's proposals (decidedBy null): thematiq#1718 and launchpad#1299, both MERGED into development on 17 Nov (admin, every red inherited) so that the PO can review them as the current state. hydra#786 is still open.
  - dossiq#6667 and pipelinq#3953 merged the same day.
  - Interim review page for the PO (claude.ai artifact, all 4 apps): DELETED on 17 Nov 2026. Ruben chose "continue without it"; do not republish unless he asks. It was a db page:
    - `decisions/<app>--<row>` holds `{tier, proposed, note, by, at}`.
    - `additions/*` holds rows the PO adds: `{app, name, area, tier, why}`.
    - Source in `~/scope-work/review-page/` (html, flags per app, `build_data.py <apps>`, which writes data.json next to itself).
  - Syncing back means reading the db, then a PR per app:
    - decisions go to scope.json with `decidedBy: "<PO name>"`.
    - additions go to pending[] plus scope.json.
    - FIRST check that the corpus re-issue (`sync-capability-comparison.mjs`) keeps pending rows it did not create.
  - Not built yet: the scope view on /screens, and team-po/feature-counsel reading scope.json.
  - Clones: `~/scope-work/{hydra,thematiq,launchpad}`.
- Before an openspec change is built, check that its rows are decided and in the current tier.
- Never put a tier on a spec instead of on the row.

Related: [[capability-matrix-cells-carry-release-status]] · [[openspec-pass]] · a private note · [[specs-and-boards-fleet-first-then-build]] · [[the-drawn-boards-are-the-ui-canon]]

- Trap seen 17 Nov 2026 when making the tier proposals: a row can appear more than once in `gap-decisions.json` (a later reversal is appended, not replaced). Use the LATEST entry; on launchpad this made s-schedule, e-ack-ask, e-react and a-assistant "build", not decided-no.
- Clones for the proposals: `~/scope-work/{hydra,thematiq,launchpad,dossiq,pipelinq}` (branch `feat/scope-tiers`). Merge commits on development: thematiq 0b48b63ba, launchpad 0a76ebd41, pipelinq 9f403c266.
- Claude's proposals per app (rows, poc/mvp/production/later/nee): thematiq 201 (14/55/65/35/32), launchpad 185 (12/42/46/61/24), dossiq 406 incl. 164 pending (12/87/140/149/18), pipelinq 298 (13/37/104/109/35). thematiq and launchpad have every mvp row built; dossiq (63 of 87 mvp built) and pipelinq (31 of 37) have not reached mvp.
- Agent calls the PO should see: pipelinq portal login/MFA/account rows `nee` because ADR-046 hands the portal to portaliq; pipelinq POS and loyalty `later` though built; dossiq ZGW APIs and BRP/KvK lookup `production`, not mvp; several rows Ruben earlier decided "build" are proposed `later`.
