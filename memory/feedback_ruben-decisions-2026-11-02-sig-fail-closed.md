---
name: ruben-decisions-2026-11-02-sig-fail-closed
description: Ruben 2 Nov SIG decisions - unverifiable consent/independence refuse, humaniq climb stops at administration, integriq Action moves only after a Sigrid measurement
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
Ruben's answers of 2 Nov 2026 (AskUserQuestion, all "Recommended"):
- dossiq consent for a case move inside one organisation: when the case or case type cannot be read, REFUSE (no deliberate fail-open).
- dossiq panel independence: compare each panel member with everyone on the contested decision (decidedBy, owner, createdBy, steller, signatories); any match blocks; sync the blocking requirement into the main spec.
- humaniq manager climb (#763): never cross the administration boundary; no manager inside it means no manager.
- integriq component independence: measure on Sigrid itself before moving the stored-data lib/Action classes; only move (with a repair step) if Sigrid shows them exposed.

**Why:** a check that cannot verify must not pass (same direction as #5077 panel independence and filinq signing #1772).
**How to apply:** when a lane finds a fail-open on an access, consent, signing or independence check, default to fail-closed with a clear reason and a trail entry; class moves of stored-data names need a real Sigrid number first. Related: [[working-style]].

**3 Nov additions (AskUserQuestion, all Recommended except integriq):** merge on local green when CI is the bottleneck; DI constructors: split the big services; integriq: move the stored-data lib/Action classes now with a repair step (overrides "measure on Sigrid first"); SIG agent cap 14 (screens 4); Vue duplication via shared configurable nc-vue components; dossiq: wire the deliberation guard into the real status path, refuse a case without a case type, refuse an advice request without objection; humaniq: approver must be in the employee's administration by unit AND by the manager's own employee record, plus a restamp repair for open records; portaliq: void accounts get no notifications/mail and cannot be partners; OpenRegister task sequences advance only on an approving outcome; exclude scripts/ and openspec/changes tooling via sigrid.yaml.

**3 Nov batch 4:** humaniq approver without administration stays fail closed; expense claims of every allowed kind (travel and other costs) are approved the same way as hours (approver stamped by the same resolver), and the restamp covers them; OpenRegister pre-save events on bulk/import/flow writes become a configuration setting; versioniq signed installer deletes a stale backup folder first.

**3 Nov batch 5:** OR task sequences approve on approved+done by default (chains may declare a stricter set); OR's 'consume' verb follows the same rule; dossiq guards creating an advice request straight into in-deliberation too; filinq merges its two anonymisation widgets into one (product change, spec first).

**Batch 6 (2 Nov):**
- dossiq #5088, a refused create into deliberation: error log only, no OpenRegister trail row for an object that was never saved.
- humaniq expense categories: add an admin setting listing allowed categories (all on by default); the server refuses a claim in a switched-off category. Follow-up PR after #771 lands.
- dossiq advice requests: guard both (a) panel/objection edits during deliberation re-run the panel check, and (b) any status jump past in-deliberation (incl. create straight into advice-issued) is refused; fail closed. An empty objection counts as unverifiable (follows "refuse without objection").
- OpenRegister bulk/import/flow save events (#5376): default ON for schemas with x-openregister-lifecycle, off otherwise; schema > register > app config 'fire_events_on_bulk_writes' override.
- dossiq #5092: 'inadmissible' also only from in-deliberation (refuse skips); a contested decision with no recorded author counts as unverifiable (refused), same as an empty objection.

**2 Nov, CI guards for SIG:** gate 122 BLOCKS at the 4-star bounds in all 20 fleet apps (hydra-gates-sig-blocking: true); a per-app score FLOOR checked on EVERY PR (a check already met may not become unmet; the floor only rises); 5-star findings are reported in the PR summary but do not block.
- dossiq panel check: no objection record, an objection without contestedDecision, or a contestedDecision that does not resolve all count as UNVERIFIABLE (refused), like no author.
- Ruben 2 Nov: SIG down to 10 lanes while screens runs 8 (load 60-80); no refills until load stays <40; back to 14 when screens' dossiq round winds down.
- dossiq SIG: 4-star PHP push first (constructors params>=7, duplication, then size>30/params>=5), touched units to 5-star bounds; no class moves; SIG cap stays 10.
- dossiq: only dossiq's own transitionAdviceStatus() may write advice-issued/inadmissible (internal-write marker); raw API writes into those statuses are refused. Follow-up PR after #5092.
- SIG scope (Ruben 2 Nov): SIG stays on code quality (4/5-star refactors, CI guards) plus fixes its reviews surface; specs, boards and new features stay with screens / build-all.
- SIG cap back to 14 (Ruben 2 Nov evening: 'we need this work done'), memory-gated via heavy.sh.
- humaniq expenses: add an HR-only 'reopen' transition approved -> submitted (not claimant, not approver), audit-logged, only for claims not yet in a payroll run; the claim then goes through approval again. Spec first.

**2 Nov evening, SIG first (Ruben):**
- SIG takes control: up to 20 SIG agents; screens drops to 4-6, dossiq-only.
- "You may merge what you need, we do cleanup afterwards": standing approval for SIG admin merges (still: REVIEW PRs only after an RW SAFE; development reds fixed forward).
- Lanes BUILD AND FIX EVERYTHING FIRST (all code, lint, static analysis, @uses/coverage annotations, goldens), THEN run the expensive tests ONCE. No test-fix-test loops; they cost time and money.
- dossiq: only bezwaarcommissie members + admins may issue/refuse committee advice via the transition route (Awb 7:13 independence); handlers 403.
- larpinq unique-holder: fail CLOSED when holders can't be read (refuse writes that add a holder of a unique item; other writes unaffected); fireEventsOnBulkWrites: true on larpinq character/item/condition schemas so bulk/import run the check.

## 2 Nov late: lifecycle creates (openregister#5400)
- **Creates into a later state:** each lifecycle schema can DECLARE extra states a create may start in (for example learniq slots `free`, enrolments `active`). Anything not declared is refused. Repairs, seeds and fixtures run as system. Ruben chose this over "apps create then transition" and over dropping the create rule.
- **Historic imports:** an admin can mark an import as historic, and it then runs with system rights, so rows keep their state. Ordinary users' imports stay checked per row.
- **larpinq unique items (#915 -> #916):** an unknown or unreadable item gets a non-retry "unknown item" refusal; only a failed lookup says "try again".

## 2 Nov night: more SIG decisions
- **openregister#5400 historic import:** keep the narrow admin-only scope. It lifts only the initial-state check, with permissions, guards and validation still on. There is no system elevation from a web request (ADR-099 rule 9).
- **Gate 122 Vue reader fix (.github#893):** roll it out honestly. First re-record the 8 floors it would turn red (openregister, opencatalogi, dossiq, pipelinq, learniq, portaliq, buildiq, hermiq), then switch the reader. The shown stars drop to the truth.
- **SFC boundary duplication** (`</script> <style>` windows): keep counting it until a real Sigrid upload or SIG confirms either way.
- **humaniq agenda access:** an employee's agenda is visible to self, manager(s), HR and same-org-unit colleagues; others get 403. An org-unit agenda is visible to members, managers and HR. Interviews and secondment hours are visible to self, manager and HR only.
- **humaniq availability and capacity** (free and planned hours per employee): same rule as the agenda (self, managers, HR, same-unit colleagues; others get 403).
- **Org-unit agenda managers:** also parent-unit managers and registered deputies (ManagerDeputies), not only the unit's own manager.

- 3 Nov: OR import result reports guard-kept-local conflicts (never aborts); dossiq CaseTeamAccessProjector records its rewrite as the shipped baseline; humaniq "is manager" check strict on unreadable placement dates (approvals included); parent-manager climb stops at the administration boundary; stackiq dead `compactToJsonConfiguration` removed with a spec amendment.
- 3 Nov: dossiq assigned-group members may READ a case (read only, same active organisation only).
- 3 Nov: a group member viewing a dossiq case who is not behandelaar sees a banner to add themselves as behandelaar before editing (self-claim, assigned group + same org only).
- 3 Nov: dossiq group read capped at 'vertrouwelijk'; self-claim through a narrow OpenRegister self-assign action (only when unassigned); OpenRegister reports declared actions per caller in @self.can.
- 3 Nov: dossiq CaseTeamAccessProjector merges its team rules and keeps admin-added authorization rules (reports a conflict instead of overwriting).
- 3 Nov: dossiq team rules follow the case types (admin edits to a managed team rule are restored), but every overwrite is reported.

- **3 Nov, tenancy belongs in OpenRegister.** Ruben: "should not multitenancy be maintained by open register?" Decision: every OR read rule keeps the caller's organisation filter unless the rule says `crossOrganisation: true` (the marker #5426 introduced for matrix rows, extended to all rules). Breaking: a fleet scan adds the marker where crossing is intended, in the same change. App-side tenancy checks (learniq#2012, portaliq#1926) stay HELD and are slimmed back once OR enforces it.
  **Why:** a plain group rule lifting the org filter is a trap every schema author falls into; apps re-implementing tenancy violates ADR-022.
  **How to apply:** never fix a cross-tenant leak with an app-side org check; fix the OR rule semantics or the schema rule. Put it in every security brief.
  **Refinement (3 Nov, later):** RW89 showed OR cannot enforce tenancy where there is no Nextcloud caller: portal accounts, reads with `_rbac`/`_multitenancy` off, occ as system, signed assertions on public routes. App-side checks on those paths are NOT redundant. Ruben then released learniq#2012 + portaliq#1926. Rule: OR owns tenancy for Nextcloud callers; an app owns it only where OR never sees a caller.
  **Portal requests (3 Nov, Ruben: "would be nonsense to build it twice"):** OR gets a scoped "act for organisation X" context; portaliq sets it from the verified portal session/signed claim and reads with multitenancy ON. No NC users for portal accounts. After adoption, the app-side tenancy checks in learniq/portaliq (#2012/#1926) are removed. Lane ORP.

**3 Nov decisions (SIG programme):** cascade creates check the caller's create rights; explicit uuid on save matches `_uuid` only; stackiq refuses adopt-by-name, admin links explicitly; AVG accountability and processing-activities show non-admins their active organisation only; a rule condition on metadata records never carry is an error and fails closed; keepiq passkey server verification stays as is, tracked in keepiq#1458; lanes wait through background notifications, never wait loops or hook workarounds; merge on local testing, never stuck on CI. `.github` main: one-off admin merge of #901 only, the standing rule (admin = development only) still holds.
