---
name: forms-are-process-steps-programme
description: hrmq forms/process redesign programme 2026-08-21 — auto-forms render the data model not the process step; approvals wrote no provenance; gates learned pageTemplates; transition-inputs contract landed in OR+nc-vue
metadata:
  node_type: memory
  type: project
  originSessionId: cfdfe0e2-fd43-4091-800b-b816ea6eb5f1
  modified: 2026-08-21T23:37:21.620Z
  hub: hub_programmes
  visibility: public
---

Programme started 2026-08-21 from the Timesheet create form on /apps/hrmq/mijn/uren. Full pattern
list: scratchpad `fleet-form-process-plan.md` (published as artifact at session end).

**The root defect class:** CnFormDialog auto-renders EVERY non-readOnly schema property; hrmq used
page-level form config (`includeFields`/`excludeFields`/`fieldOverrides`/`actionToggles` — all
long-supported by CnIndexPage) on **0 of 109 pages**, so employee forms exposed the whole approval
trail + denormalizations + finance plumbing. **Forms must render the process step, not the object.**

**Verified defects with fleet reach:**
- 🔴🔥 **Approve/Reject wrote NO provenance**: OR's TransitionEngine mutates only the status field;
  CnLifecycleActions POSTed only `{action}` → `approvedBy/approvedAt` persisted null and the
  CloudEvent emitted empty approver data, while schema descriptions claimed otherwise. Check every
  app whose lifecycle "stamps".
- 🔴🔥 **First user of a schema mechanism finds the gate gap**: hydra-gates never expanded
  `pageTemplates`/`pageInstances` (hrmq#122 = first user → 157 false findings on gates 53/55/60,
  incl. a second latent bug: `_src_dir()` on relative fragment paths → fragment pages judged
  against an EMPTY icon registry). Fixed in .github#542 with must-PASS/must-FAIL/no-change
  controls. 🔑 a gate must model the REAL pipeline, sync-noted to nc-vue's expandPageTemplates.
- 🔴🔥 **NoSelfApprovalGuard NEVER DENIED ANYTHING** — it compared `employeeId` (Employee object
  uuid) with the acting Nextcloud ACCOUNT uid: two namespaces, never equal, so every
  approve/reject/vaststellen it guarded was allowed on Timesheet+Expense+PerformanceReview while
  specs/descriptions/docblock all claimed enforcement. **It had no unit test**; the e2e that
  finally ATTEMPTED a self-approval found it. Fixed to compare account-to-account via the
  denormalized `userId`; 7-case test added; must-fail control = 3 fail on the old comparison. The
  LeaveBuySell delegation test had encoded the same confusion in its fixture (pinning the defect).
  🔑 **check both operands of every guard comparison come from the same identifier namespace.**
- 🔴🔥 **A form with no `order` renders ALPHABETICALLY** — the booking form asked End before Start
  (breakMinutes, description, endedAt, projectId, startedAt). `fieldsFromSchema` sorts
  overrides.order > prop.order > alphabetical. Declare `order` on the SCHEMA (fixes every surface);
  make the e2e ASSERT order, never assume it.
- 🔴🔥 **76 seed objects could never import**: bare-slug references into `format:uuid` properties.
  OR's `@ref:<slug>` token (resolved pre-validation by ImportHandler, `components.objects` ONLY)
  is the sanctioned form. Keep `format:uuid` — it is the only thing making a broken reference fail
  LOUDLY instead of persisting as referential garbage. 4 referenced seed objects had never been
  authored at all. Guard added: `npm run check:seed-refs` (real CI leg via frontend-checks).
- **`allowCreate` is dead config** (not a CnIndexPage prop) — the hours-redesign draft itself used
  it; the real key is `actionToggles.showAdd`.
- **`AggregationController::value()` resolved schema slugs GLOBALLY too** — a `stat` widget on a
  fleet instance counted another app's rows (measured: aggregation returned 0 while the
  register-scoped list returned 168h for the same filter). CLOSED by openregister#2774, which
  generalised it into a shared `RegisterScopedSchemaResolver` across ~45 previously-inverted
  call sites (`setSchema` before `setRegister`). #2694 had fixed `schemas#show` only.

**New contracts landed (2026-08-21):**
- **openregister#2686 (merged)**: `POST /api/objects/{id}/transition` accepts optional `data`;
  schema declares `x-openregister-lifecycle.transitions.<action>.inputs: [{field, required}]`;
  undeclared key/missing required → 400; values ride the SAME saveObject write as the status flip;
  `status` cannot be overridden via inputs.
- **nextcloud-vue#723 (open → beta)**: CnLifecycleActions `schema` prop + CnTransitionInputDialog;
  transitions with `inputs` open a dialog then POST `{action, data}`; without inputs the wire
  format is byte-identical `{action}`. CnDetailPage forwards its cached schema automatically.
- **Menu groups can carry a route** (CnAppNav itemTo() — group with route = landing link with
  working chevron; fragments can fill a group's route via mergeMenuItems). Basis for
  "Mijn HR → /mijn personal dashboard" (ADR-097 exemption: personal entry must route to a
  caller-scoped `type:"dashboard"` AND carry children).

**hrmq design rulings (settled, do not re-litigate):** TimeEntry (start/stop, NL urenregistratie)
vs Timesheet (period aggregate, NL urenstaat); month grain `YYYY-MM` fixed for auto-created
timesheets; process fields stamped by pre-save listener (V1-gated proof that `-ing` event payload
mutation persists, fallback via ObjectTransitionedEvent); manager truth = OrgAssignment chain
(shared OrgResolutionService so stamp and nl-mss audit cannot disagree); administration derived
from employment (no dropdown on hours surfaces); readOnly ONLY for immutable-after-create
(`TimeEntry.origin`) because OR enforces readOnly with NO backend bypass; register-level RBAC
accepted as baseline. i18n lands LAST (translate the final surface once).

**Fleet follow-ups queued:** pipelinq + openconnector validate-manifest.js base-only gap;
gates 69/62/visual-coverage don't scan expanded pages (documented acceptable gap); openregister
#2687 standalone-clone IRequest stub fatal.

## Release + process lessons (2026-08-22)

- 🔴🔥 **A GREEN RELEASE THAT SHIPS AN OLD VERSION.** nc-vue's `beta` channel recomputed
  **2.8.0-beta.3** (a February version) — BELOW the `^2.9.1` every app requires — so a green
  beta Release was unconsumable, and `beta → main` CONFLICTED (beta had diverged; main was at
  2.11.1). Route used instead: cherry-pick onto `hotfix/*` off main (branch protection allows
  `beta→main` or `hotfix/*→main`). 🔑 **verify the published VERSION MOVED and that it satisfies
  the consumers' range** — `npm view <pkg> dist-tags` + unpack and grep the fix.
- 🔴🔥 **I OPENED A PR BEFORE PUSHING THE AGENT'S COMMIT — it merged a NO-OP** (humaniq#137
  re-merged the dashboard commit; `l10n/` never landed) and CI was green because the branch
  genuinely contained nothing new. The only copy of that work was in a scratchpad clone that a
  session restart wiped. 🔑 **after an agent reports "committed", verify the commit is ON THE
  REMOTE (`git ls-remote` / `git log origin/<branch>`) before opening or merging the PR.**
- 🔴 **`gh pr checks` mixes SUPERSEDED runs into the rollup** — a cancelled duplicate showed as
  FAILURE (0s duration) beside a fully green latest run. Judge by the LATEST run per workflow.
- 🔑 **A fix can be STRICTER than the problem.** Register-scoping every identifier form 404'd
  `POST /api/objects/{registerId}/{schemaId}` (10 Newman assertions). A slug is ambiguous; a
  numeric id/uuid is unique BY CONSTRUCTION, so scope slugs only and treat the register's
  `schemas` list as the cache it is. Three tests had pinned the over-strict rule.

- 🔴🔥 **INSTANCE-LEVEL "PENDING REF" STATE LEAKS BETWEEN OPERATIONS.** #2774 made
  `ObjectService::setSchema()` record the raw ref so a later `setRegister()` could re-scope it
  (fixing ~45 inverted call sites in one place) — but never cleared it after use, and
  ObjectService is reused for many operations per process. Minutes after merging, `occ upgrade`
  showed a pipelinq repair step seeding `trustConfiguration` being told **"posJournalEntryOutbound
  is not carried by register trust-configuration"** — a slug from an unrelated operation. 🔑 **the
  error was right about the rule and wrong about the subject; that mismatch is the tell.** Fixed
  by making the ref single-use (openregister#2792). Any state stored on a shared service to bridge
  two calls must be consumed and cleared, or it becomes the next caller's input.

## Remaining gap after the programme (2026-08-22)

- **Form FIELD labels are only partly translated.** They come from SCHEMA property titles
  (`fieldsFromSchema` renders `prop.title`), a surface the l10n catalogue deliberately does NOT
  cover — it covers manifest strings + `src` `t('hrmq', …)` keys. Live result on the booking form
  in a Dutch session: `Start`, `Einde`, `Break (minutes)`, `Omschrijving`, `Project`, `Billable` —
  Dutch only where the key happens to coincide with a manifest string. Closing it means adding
  schema property titles (hundreds across 52 schemas) to the catalogues and extending
  `check:l10n` to that surface. AP-9 residue at a different layer; not started.
