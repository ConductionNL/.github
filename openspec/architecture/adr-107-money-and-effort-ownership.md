# ADR-107: Money and effort have one home each — Shillinq books, Pipelinq charges, Hrmq costs labour, domain apps only classify

> **Renumbered ADR-081 → ADR-107 on 2026-08-26.** `ADR-081` was claimed by two
> documents at once. It stays with [Adopt Vue 3 across the fleet](adr-081-vue3-migration.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-081"; this document moved to the
> next free number. Existing citations reading "ADR-081" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status

Proposed

## Date

2026-08-05

## Context

Procest shipped a quarterly IV3 (*Informatie voor Derden*) cost report: a
`Iv3ReportService` aggregating a `case.kosten` array by BBV taakveld, a
`Iv3TaakveldList` reading a hand-maintained `lib/Settings/iv3_taakvelden.json`
(version stamp `iv3-bbv-v2`), a controller, a route, a nav entry and a
dashboard page with a CSV export.

Three findings, in ascending order of importance.

**1. The feature was structurally unfeedable.** A live check of all eight
quarters of 2025 and 2026 on the dev instance returned 18 cases scanned and
zero qualifying entries, every time. `case.kosten` has exactly one writer in
the whole app — `VaststellingService::finalize()`, which appends a
`subsidy_disbursement` entry on a subsidy settlement. Nothing writes
`handling_cost`. Nothing writes `leges_income`. There is no UI to record a cost
against a case, and the beschikking's computed `legesbedrag` is never pushed
into `kosten`. Two of the report's three columns could not become non-zero as
the app stood. The aggregator was correct; it was reading a field almost
nothing filled.

**2. Shillinq already owns this, better.** Shillinq carries a canonical
**BbvTaakveld** catalogue seeded per *Besluit BBV bijlage IV* — versioned
(`_meta.bbvVersion: "2024"`, with future revisions coexisting), carrying a
legal-basis citation and an `effectiveFrom`/`effectiveTo` validity window per
code, and doubling as the enum source for `BbvAccountMapping.taakveld`. It also
carries `Iv3ReportGenerator` (per-taakveld lasten/baten over `Account` +
`GLLine`, emitting both IV3 XML and CSV), `CBSExportService`,
`CBSSubmissionController` and `ActivityCostAllocationSplitter`. Procest's
parallel list has none of that: no legal basis, no validity windows, no
revision coexistence. Two taakveld catalogues in one fleet is one catalogue
too many, and the weaker one was winning by being closer to the case.

**3. Income already has an owner, and it is not procest.** Procest ADR-003
(*case model consolidation and product fees*) decided that a municipal fee is a
**product in Pipelinq's register**, that procest implements no fee engine, and
that "the charge that lands on a concrete case is a Pipelinq financial
transaction, not a procest `legesberekening`". The leges subsystem was removed
from procest in that ADR's Wave 1. A `leges_income` entry type in a procest
aggregator is a residue of the model ADR-003 replaced.

Alongside this, effort has no home at all. Hrmq has `TimeEntryEventService`, a
`TimesheetApprovalListener` and an `hr-attendance` schema, and
`EmploymentContract.hourlyWage` — but `hourlyWage` is a **gross wage**, not an
employer cost. Hrmq computes the employer charges (Awf/Aof/Wko/Whk/Zvw) during
payroll and then discards them for costing purposes. Nothing in the fleet can
answer "what did this case cost to handle".

The fleet already has a settled shape for a cross-app financial hand-off:
Pipelinq's `Expense`, on transition to `approved`, is dispatched to Shillinq as
an AP voucher through OpenRegister's `WebhookService`, one-way, with
`apSyncStatus` / `apSyncedAt` on the source object recording the outcome
(REQ-AP-001). This ADR reuses that shape rather than inventing a second one.

## Decision

1. **Shillinq is the only general ledger, and the only statutory reporter.**
   Every amount that is booked, allocated to a taakveld, or reported to CBS
   lives in Shillinq's `Account` / `GLLine` model and leaves through
   `Iv3ReportGenerator` / `CBSExportService`. **Shillinq's `BbvTaakveld`
   catalogue is the fleet's single taakveld authority.** No other app ships a
   taakveld list.

2. **Domain apps classify; they do not aggregate.** A domain app (procest
   today; any case/matter app tomorrow) owns its objects and the **taakveld
   classification** of its types — procest keeps `caseType.iv3Taakveld` — and
   MUST NOT sum money, hold a ledger-shaped array, or emit a statutory report.
   Procest's IV3 feature is deleted in full: `Iv3ReportService`,
   `Iv3TaakveldList`, `iv3_taakvelden.json`, `Iv3ReportController`, its route
   and nav entry, `Iv3ReportDashboard.vue`, the tests, and the `case.kosten`
   field.

3. **Pipelinq originates charges; Shillinq books them.** Per procest ADR-003 a
   fee is a Pipelinq product and the charge is a Pipelinq financial
   transaction. That is unchanged. What this ADR adds is that the transaction
   reaches Shillinq's ledger, carrying the taakveld, by the same one-way
   `WebhookService` dispatch the `Expense` → AP-voucher path already uses. **A
   domain app never books income.**

4. **There is ONE hourly cost, and it is a sum.** An hour of an employee's
   time costs more than their wage: overhead, equipment, workplace, tooling and
   overtime all land on the employer too. The rate is therefore composed, never
   branched:

   ```
   hourlyCost = wageCost + Σ additions
   ```

   **`wageCost` is hrmq's, and it is derived from the CONTRACT — never from an
   actual payslip.** A proforma payroll calculation over the contract's own
   terms yields the loaded cost: gross plus the employer charges hrmq already
   computes (Awf/Aof/Wko/Whk/Zvw), over contracted hours. A **reasoned manual
   override** per employee covers what the derivation cannot reach, and MUST
   record who set it and why. `EmploymentContract.hourlyWage` stays what it is
   — a gross wage — and is never reused as a cost rate.

   A payslip is the wrong basis and it is worth saying why, because it is the
   obvious one: a payslip is a PERIOD artefact and legitimately differs month
   to month for reasons that have nothing to do with what an hour costs —
   sickness and doorbetaald loon, a bonus or bijzondere beloning, retro
   adjustments, leave buy/sell, loonbeslag, bijtelling, a 13th month. Costing
   work off whichever payslip happened to be most recent makes the same hour
   cost different amounts depending on when it was logged, and makes any
   figure irreproducible after the fact. The contract is stable, reproducible,
   and is what the employment actually commits to. hrmq already has the
   mechanism — a stateless proforma calculator that reuses the real payroll
   engine and persists nothing.

   **`additions` are named, sourced amounts per hour.** Each carries a key, an
   amount, where it came from and why. Two ways to get one: a free field an
   administrator fills in, or a calculation — **Shillinq is expected to compute
   the overhead and equipment additions**, because it is the app that holds the
   general ledger those pools live in. A domain app never invents one.

   An addition states its amount as **either a fixed per-hour figure or a
   percentage of the wage base, never both** — an amount with two readings has
   no defensible value. Fixed is the shape most employer overheads actually
   have: rent and management fees do not scale with an individual's salary.
   A percentage resolves against the **wage base only**, never a running
   total, so a rate cannot depend on the order its additions happen to be
   listed in.

   **Additions are scoped to a population, not to a person.** A cost policy
   applies to the whole organisation, to everyone under a given collective
   labour agreement, or to a single contract, with the most specific winning
   **per key** — so a contract-level equipment figure replaces the CLA one for
   equipment alone and leaves the CLA overhead standing. Scoping by CLA selects
   a group ("everyone under the ICK CLA carries EUR 25/h for rent and
   management fees"); it is NOT a claim that the CLA says so, and such a policy
   therefore never lives in the CLA corpus, which holds only figures
   transcribed from published CLA texts with a citation. Policies are
   effective-dated, because overheads are re-budgeted and costing last year's
   hours at this year's overhead would silently restate history.

   **There is exactly one rate, never a normal one and an overtime one.**
   Overtime is more expensive per hour, and it is expressed as an **addition**,
   not as a second rate. Two rates would force every consumer — every widget,
   every allocation, every report — to know which one applies and to agree
   about it; a single rate plus a named addition keeps that knowledge in one
   place and keeps the composition auditable, because the reason a given hour
   cost more is a line in the sum rather than a branch in the code.

   **A `wageCost` that already blends overtime MUST NOT also carry an overtime
   addition.** A base that divides total pay by total hours has any overtime
   premium already averaged across every hour; adding an overtime component on
   top charges it twice. This is the one way the model silently produces a
   wrong number, and it is the second reason the basis is the contract: a
   proforma over contracted terms contains no overtime, no one-offs and no
   sick pay, so the base is clean **by construction** rather than by
   vigilance. The rate MUST still declare whether its wage base separates
   overtime, and a consumer MUST NOT apply an overtime addition to one that
   does not — an imported or externally-supplied base can be blended even
   though hrmq's own derivation never is.

5. **Collective terms are inherited; an individual contract may only improve
   on them.** Overtime surcharges and leave entitlement come from the
   collective labour agreement (Dutch: CAO) the contract names. A contract MAY
   carry its own, and when it does the override wins **in full** — never merged
   per category, because taking Sunday from the contract and Saturday from the
   CLA produces terms that exist in neither document and that nobody agreed to.

   Every override MUST carry a reason: departing from a collective agreement is
   something a person decided and must be able to justify, and unexplained it
   is indistinguishable from a data-entry error.

   **An override may not be WORSE than the collective agreement or the law.**
   Two floors apply and the stricter wins. An override below either is
   REFUSED — not stored and flagged. Storing an unlawful term and reporting on
   it afterwards is not the same as not permitting it, and "may not be worse
   than the law" requires the latter. Because an override wins in full, the
   check also covers the quiet version: an override that OMITS a category the
   CLA pays a surcharge for removes that surcharge entirely.

6. **Effort is recorded against the domain object and costed by hrmq.** Hours
   logged on a case are hrmq time entries carrying the case reference. Hours ×
   the composed hourly cost becomes a cost allocation dispatched to Shillinq,
   taakveld taken from the case's `caseType`. The domain app supplies **context
   and classification**; hrmq supplies **the wage base**; Shillinq supplies
   **the ledger-derived additions and the booking**.

7. **Cross-app hand-off shape.** One-way dispatch over OpenRegister's
   `WebhookService`, with a `syncStatus` / `syncedAt` pair on the source object
   recording the outcome, mirroring REQ-AP-001. The receiving app is the only
   one that may reject. A source app MUST degrade gracefully when the receiver
   is absent — an unsent allocation is a visible pending state, never a silent
   drop.

8. **BBV taakvelden are translated for display, never for record.** Every
   `BbvTaakveld` record MUST carry a translated display label alongside its
   canonical Dutch name, and every surface that shows a taakveld to a user MUST
   render the translated label. Three rules make that safe:

   a. **The code is never translated.** `0.1`, `6.72a` and the rest are
      identifiers. They are rendered verbatim in every locale, and they are
      what a taakveld is matched, stored and reported by.

   b. **The Dutch name is the value of record.** The official *Besluit BBV
      bijlage IV* name (`Bestuur`, `Burgerzaken`, `Ruimtelijke ordening`) stays
      the canonical field and is what the IV3/CBS submission carries. A
      translation never reaches a statutory export.

   c. **Translations are authored, not generated.** They ship as data in the
      catalogue, reviewed like any other content. A machine-translated
      statutory term is worse than an untranslated one, because it reads as
      authoritative — `Overhead` and `Treasury` are already English in the
      Dutch source, and `Openbaar groen en (openlucht) recreatie` has no
      one-word equivalent that survives a naive translation.

   This resolves the reporting-language mismatch directly: the surfaces are
   English-first per ADR-007, and a Dutch-only statutory catalogue was the
   reason a nominally English page rendered a column of Dutch names.

## Consequences

- **Procest loses its in-app IV3 report.** That is the intent: it reported
  zeros and could not do otherwise. Procest keeps `caseType.iv3Taakveld`, which
  is the classification Shillinq needs, and gains a case-detail cost widget and
  an hour-tracking widget that write through to Shillinq and hrmq
  respectively.
- **Procest gains a soft dependency on Shillinq**, of the same kind ADR-003
  already created toward Pipelinq: a reference and a dispatch, not a code
  dependency. With Shillinq absent, cost and hour capture degrade to a pending
  state and nothing is lost silently.
- **The `case.kosten` data is dropped, not migrated.** On the dev instance it
  holds nothing but subsidy-disbursement entries; there is no quarter in which
  the report was non-empty. Any deployment that does hold entries MUST be
  checked before the deletion lands — this is the one migration risk in the
  change, and it is a check, not a conversion.
- **Two taakveld catalogues become one.** Procest's `iv3-bbv-v2` list is
  deleted rather than reconciled. Codes classified under it are plain BBV codes
  and resolve against Shillinq's catalogue; the 2023-refinement roll-up
  behaviour procest implemented (`6.72a` → `6.72`) MUST be preserved by
  Shillinq's catalogue or explicitly dropped with a reason — it is not
  automatically inherited.
- **Translating the BBV catalogue is a Shillinq deliverable, not a per-app
  one** (Decision 8). Because the catalogue is now single-homed, the ~55
  taakveld labels are translated once and every consuming surface in the fleet
  inherits them. Had procest kept its own list, the same names would have
  needed translating in each app that showed them — which is precisely why the
  duplicate catalogue was worth removing beyond the correctness argument.
- **The catalogue's translations must survive a BBV revision.** A new
  `bbvVersion` ships new and changed codes; a revision that adds a code without
  its translated label leaves a surface half-Dutch. Whatever seeds a revision
  MUST fail loudly on a missing translation rather than falling back to the
  Dutch name silently — a silent fallback is indistinguishable from a correct
  translation at a glance.
- **A domain app can no longer answer "what did this cost" locally.** That is
  the trade: one honest answer in Shillinq beats a convenient wrong one in
  three apps. Reporting surfaces that need the number read it from Shillinq.
- **Deriving from the contract removes a whole class of defect that deriving
  from a payslip would have needed guards against.** Verified 2026-08-05:
  hrmq's `Payslip` carries `grossPay` and `hoursWorked` and no overtime line at
  all, so a payslip-derived base could not have separated overtime even in
  principle — every such base would have been blended, and the overtime
  addition would have been permanently unusable. The contract basis makes the
  base clean by construction instead, and needs no Payslip change to work.
- **The cost rate depends on hrmq's proforma calculator, which is by design a
  reuse and not a second engine.** It is stateless, persists nothing and adds
  no tax logic — every figure comes from the same `PayrollCalculator` a real
  run uses. A cost rate that drifted from payroll would be its own defect
  class, so the rate MUST NOT grow a private calculation.
- **A period whose tax tables are not published yet yields no rate.** That is
  correct: costing next year's work at this year's rates would be a guess
  wearing a number's clothes. The caller surfaces "cannot cost this yet".
- **The addition set is open, and that is deliberate.** Overhead, equipment and
  overtime are the known three; a jurisdiction, a sector or an audit will want
  a fourth. Because additions are named and sourced rather than folded into one
  opaque number, adding one is data, not a schema migration — and a cost figure
  can always be explained line by line, which is what an auditor asks for.

## Two calls taken without review, and why

Both were put to review and neither had been answered when implementation had
to continue. Each was resolved toward the option that changes least and
contradicts nothing, so that reversing either is a decision rather than a
recovery.

**Income origination stays with Pipelinq** (decision 3). ADR-003 says a fee is
a Pipelinq product and the charge is a Pipelinq financial transaction, so
"cost/earning allocation moves to Shillinq" is read as: Shillinq **books** both
sides while Pipelinq still **raises** the charge. The alternative — a domain app
dispatching income straight to Shillinq — is simpler but contradicts ADR-003 and
leaves the fee catalogue with no transaction behind it. Reversing this needs
**ADR-003 amended, not just this ADR**; nothing built so far depends on it,
because everything implemented to date is cost-side.

**The `cao` field and `Cao` schema keep their Dutch names.** English-facing text
says "collective labour agreement (CLA)" per ADR-007, but the identifiers are
untouched. CAO is a Dutch legal instrument like BBV, and renaming the schema
would touch the corpus loader, the rule checks, the seed and every consuming
fragment — a refactor with real breakage risk and no functional gain. If the
fleet decides to translate it, that is its own change with its own migration,
not a side effect of a costing ADR.
