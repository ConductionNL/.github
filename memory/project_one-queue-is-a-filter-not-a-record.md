---
name: one-queue-is-a-filter-not-a-record
description: "2026-09-04 — pipelinq's queue records retired and dossiq given a Queue page; both apps now express \"waiting for someone\" as a filter, not an entity"
metadata:
  node_type: memory
  type: project
  originSessionId: ff7cb96d-f669-4720-a480-84e702fe28a0
  modified: 2026-09-04T04:35:01.906Z
  hub: hub_programmes
  visibility: public
---

**Shipped 2026-09-04.** Ruben: "drop the concept of queues, there is only one queue and
that's all the tickets not currently being worked on which can then be filtered."

Both merged to `development` with `--admin` (CI bottlenecked; verified locally instead):
- pipelinq [#1754](https://github.com/ConductionNL/pipelinq/pull/1754) — 70 files, +638/-4297
- dossiq [#1795](https://github.com/ConductionNL/dossiq/pull/1795) — 11 files, additive

**The rule, now shared by both apps.** A work item is either waiting for someone, or it
is somebody's. Three surfaces, no fourth:

| | pipelinq (`ticket`) | dossiq (`case`) |
|---|---|---|
| Queue `/queue` | `assignee: "IS NULL"` + `status_in: [new, in_progress]` | `assignee: "IS NULL"` + `isFinalStatus: false` |
| Mine | `/my-work` | `/my-work` (Assigned to me) |
| All | `/tickets` | `/cases` |

pipelinq's `queue` schema, `ticket.queue`, `QueueService`, `QueueOverflowJob`,
`DefaultQueueService` (→ `DefaultSkillService`), the queue store/views/dialog, the
werkplek queue-filter widget and the Client-360 "Active queues" tile are all gone.
**Skill-based routing survives untouched** and is what replaces queue routing:
`RoutingController` already matched category→agent skills and never referenced a queue.

⚠️ **Upgrading pipelinq needs `occ openregister:schemas:prune-retired`** — the schema
import never removes a retired row (see [[renaming-a-schema-slug-has-nine-hiding-places]]).
Tickets that stored a queue UUID keep an inert orphan key in their stored JSON.

🔑 **The filter spelling is the trap**, not the design → [[the-isnull-filter-operator-is-dead-over-http]].
The queue filter is now `assignee: "IS NULL"` + `status_notIn: [resolved, completed,
rejected, converted, closed]` (pipelinq) — naming the CLOSED half, so a new open status
joins the queue by default. ⚠️ I first wrote "OpenRegister has no not-in operator" into
the manifest, the proposal AND the merged PR body. **That was false**: `notIn` and `ne`
both work. Corrected in pipelinq #1760.

🔑 **gate-68 `duplicate-index-pages` WARNs on any second `type: index` over a schema** and
proposes a `menu[].query` preset (ADR-097 Decision 5). It is non-blocking, and the answer
here is written into both manifests' `_note`: a preset's values are schema-constrained to
string/number/boolean, so pipelinq's five-value `status_notIn` list **cannot be expressed
as one**; and a preset is only a link, so the target page's own facets share one filter map
with it and can widen the queue back to everything. A base filter on the page cannot be
cleared by the reader. Do not "fix" this warning by folding the page away.

🔑 **gate-60 caught `TrayFull` unregistered in dossiq's `src/icons.js`** — an unregistered
icon renders NO icon, not a fallback. ADR-077 maps concept `queue` → `TrayFull`; pipelinq
already had it. Adding a menu entry means checking `src/icons.js`.

🔑 **gate-102 caught two untranslated manifest strings.** Editing an English manifest
string ORPHANS its existing `nl.json` key — retarget the key, do not add a second one,
then `npm run l10n:build`.

**Verification, since CI never ran it:** pipelinq `composer check:strict` PASSED (2244
tests) + 82/82 applicable gates green; dossiq PASSED (3036 tests) + 78/78 green; builds,
eslint and prettier clean on both.

Worktrees left in place: `~/gate19-worktrees/pq-retire-queues` and
`~/gate19-worktrees/dq-queue` (the latter is a CLONE, not a worktree — dossiq is a
submodule whose git dir doubles as a working tree, see
[[a-git-worktree-of-a-submodule-destroys-the-submodules-git-dir]]).

## Follow-ups that came out of verifying it (all merged 2026-09-04)

- **openregister #3405** — `_isnull` made a real operator; dead `cleanQuery()` deleted;
  `?ordering=` documented as unsupported → [[the-isnull-filter-operator-is-dead-over-http]]
- **nextcloud-vue #990** — a nav group's children now honour `order`
  → [[a-nav-groups-children-ignored-their-order]]
- **pipelinq #1760 / dossiq #1800** — corrected the false not-in claim and the wrong
  diagnosis in both queue notes
- **pipelinq #1762 / dossiq #1802** — two e2e defects the live run exposed: the
  quickFilters strip is `role="tab"` not buttons, and row counts must wait for a row to
  be visible (counting on `cn-page` alone read 0 from a page about to render 9)

🔑 **The Playwright run is what caught all four.** Unit tests and gates were green on
every one of them.

## Verified end to end on a throwaway instance (:8087, `ocw-e2e`)

pipelinq **27** Playwright tests green (queue 5, navigation 5, pages 17); dossiq **11**
(queue 4, work-navigation 3, navigation 4). ⚠️ A fresh instance blocks the app behind
Nextcloud's `firstrunwizard` AND pipelinq's own setup wizard: disable the former and set
`occ config:app:set pipelinq currency --value=EUR`, or every spec fails at a missing
`#app-navigation-vue` on a perfectly healthy build.

✅ **Prune done on :8080** (2026-09-04): `occ openregister:schemas:prune-retired
--app=pipelinq --slug=queue --apply --force` → schema 54 deleted, 6 objects removed,
table dropped. It SKIPS without `--force` when the schema still owns objects. Verified no
collateral damage: ticket 30, client 20, lead 20, task 3, pipeline 2, skill 3,
agentProfile 3 all intact; `queue` now answers "Schema not found".
⚠️ The `/api/schemas` listing caps at 500 and ignores an `application=` filter, so a slug
missing from it proves NOTHING — query the objects endpoint instead.
