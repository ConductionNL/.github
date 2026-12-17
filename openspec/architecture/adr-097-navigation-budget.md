# ADR-097: Navigation Budget — four domains, six at the ceiling, and what does not count against them

## Status

Proposed

## Date

2026-08-19

## Context

hrmq's main menu carries 11 top-level groups and 64 navigable entries over 113
pages. That was the finding that started this ADR. Measuring the rest of the
fleet before writing it changed what the ADR had to say, because hrmq is not the
outlier — it is the median.

**Fleet census, 2026-08-19**, counting top-level entries in the `main` menu
section only, excluding captions, read from each app's `src/manifest.json` in a
local workspace:

| App | Top-level | Entries | Pages | In gear foldout |
| --- | ---: | ---: | ---: | ---: |
| pipelinq | 22 | 21 | 51 | 0 |
| scholiq | 21 | 92 | 275 | 1 |
| softwarecatalog | 17 | 16 | 29 | 0 |
| procest | 17 | 13 | 58 | 16 |
| shillinq | 29 | 358 | 595 | 0 |
| hrmq | 11 | 64 | 113 | 0 |
| hermiq | 10 | 10 | 21 | 4 |
| docudesk | 9 | 9 | 22 | 0 |
| openconnector | 8 | 18 | 36 | 0 |
| openregister | 7 | 24 | 36 | 0 |
| larpingapp | 5 | 12 | 24 | 1 |
| portaliq | 5 | 5 | 20 | 0 |
| decidesk | 5 | 5 | 25 | 0 |
| opencatalogi | 4 | 11 | 20 | 0 |
| zaakafhandelapp | 3 | 8 | 28 | 3 |
| openbuild | 3 | 3 | 13 | 0 |
| doriath | 2 | 2 | 15 | 3 |
| launchpad | 1 | 1 | 3 | 2 |

**10 of 18 exceed six.** Five apps use the gear foldout at all. Six carry a
configuration-shaped entry at the top of the main menu (ADR-079 Decision 5).

**Correction, 2026-08-20 (shillinq row):** the row above was read from the
base `src/manifest.json`, not the **effective** manifest Decision 1 itself
specifies as the counting basis (`manifest.d` fragments merged,
`menu-layout.json` relocations applied). Re-measured on the effective
manifest: 29 top-level entries, not 16; 358 total menu nodes, not 122; 595
pages, not 228. The table above carries the corrected figures. Source:
`nav-six-clusters/design.md` §0–1 (shillinq PR #923). See **Amendments**
below for the change this correction preceded.

Three observations shape the decisions below.

**(1) The count is a symptom, and sometimes the disease is elsewhere.** hrmq's
64 entries include 18 index pages over 6 schemas — the same list rendered once
per role, with the filter hardcoded in the manifest (`MijnUren` /
`Timesheets` / `TimesheetApproval` / `TeamUrengoedkeuring` are one query four
times). Those pages exist because row-level RBAC was never configured, not
because anyone wanted four menu entries. shillinq at 358 entries over 595
pages and scholiq at 92 over 275 are very likely the same shape at larger
size. shillinq has since been measured for it —
`nav-six-clusters/design.md` §4 confirms 27 schemas with more than one
`type: index` page and 64 duplicate index pages, folding to 12 schemas / 29
pages (see Amendments) — scholiq has not. An app told only to reduce its
count will reduce it by nesting, which is worse than the disease.

**(2) A cap without exemptions produces a dishonest menu.** Every app has a
landing dashboard (ADR-096 Decision 1) and most have a personal self-service
surface. Counting those two against a budget of four leaves two entries for the
app's actual domains, which no app can meet — so the cap gets met by folding
domains together into a group called "Overig", and the menu is now worse *and*
compliant.

**(3) The rule that stops regrowth is not the number.** hrmq's three
unauthorised groups are `Uren` (a record type), `Planning` (a lifecycle stage)
and `Simuleer loonstrook` (a single tool). Each was individually reasonable and
none is a domain. A count cap alone would have been satisfied by any three
other entries of the same kind.

## Decision

### 1. An app's main menu carries at most 6 top-level entries; 4 is the target

Counted over `menu[]` entries in `section: "main"`, excluding `type: "caption"`
dividers, on the **effective** manifest — after `manifest.d` fragments merge and
`menu-layout.json` relocations apply, which is what the user sees.

A seventh requires an amendment to the app's own architecture record, naming
what it demotes and why nothing could be. "Adding a menu entry" is not a
decision an individual change gets to make quietly; that is how all ten got
there.

### 2. Dashboard and the personal surface do not count against the budget

Two entries are exempt, because every app has them and counting them makes the
budget unmeetable:

- **The landing dashboard**, required by ADR-096 Decision 1.
- **One personal surface** — "My HR", "Mijn zaken", "My work" — the caller's own
  records.

The exemption is for exactly one of each. An app with two personal surfaces has
one personal surface and one domain.

### 3. The personal surface links to a personal dashboard and carries children

The exemption in Decision 2 is conditional, because "My …" is otherwise the
easiest place in the menu to hide an unbudgeted second app.

A `main`-section personal entry MUST:

- **route to a `type: "dashboard"` page scoped to the caller** — the personal
  landing surface, standing in the same relation to the personal entry as the
  app dashboard does to the app. Not an index page, and not a bare parent with
  no route of its own.
- **carry children**, which are the caller's own collections. A personal entry
  with no children is a dashboard with an extra click in front of it and should
  be a widget on the app dashboard instead.

Its children are not budgeted, for the same reason no group's children are —
Decision 1 counts top-level entries, and a personal surface with six children is
six views of one person's own data, not six domains.

**Its children SHOULD shrink as RBAC lands, and this ADR does not require it.**
Once a schema's `authorization` block scopes rows to the caller, "my timesheets"
and "timesheets" are the same page seen by different people, and the personal
child becomes a second route to it. Whether to keep that second route is a
product call — a self-service surface is the most legible thing in the app for a
non-specialist user, and legibility is a real reason to keep a redundant route.
What is not a reason is that the underlying page was never scoped.

### 4. A top-level entry names a domain

Not a role, not a record type, not a lifecycle stage, not a single tool.

- **Role** — "Manager portal", "HR", "Employee". A role is a filter over the
  domains, and the mechanism for it is RBAC plus `visibleIf`, not a branch.
- **Record type** — "Hours", "Invoices", "Documents". A record type is an index
  page inside the domain that owns it.
- **Lifecycle stage** — "Planning", "Intake", "Archive". A stage is a status
  filter on a collection, and `menu[].query` deep-links one.
- **Single tool** — "Simulate payslip", "Import wizard". A tool belongs to the
  domain it operates on, or on the dashboard.

This is the clause that survives the count. An app that satisfies Decision 1 and
violates this one will be back over the cap within two quarters.

### 5. A second index over an already-indexed schema is a role lens, not a page

Where a manifest declares two `type: "index"` pages over the same
register+schema differing only in a hardcoded filter, a default filter, or
column order, that is one page:

- a **preset** filter is `menu[].query`, which the manifest v2 schema documents
  as "deep-links a nav entry to a pre-filtered index page";
- a **scoped** filter — the caller's own rows, the caller's team's rows — is an
  `authorization` block with a `match` clause, which OpenRegister's
  `PermissionHandler` already evaluates.

Both mechanisms ship today. Neither was used, in the app where 18 of 60 index
pages are duplicates.

### 6. Depth is capped at two

One level of children, which is all `menuItemLeaf` permits anyway. Stated so
that nobody meets Decision 1 by nesting — the failure mode this ADR most expects
is a compliant menu that is harder to navigate than the one it replaced.

### 7. Configuration is out of the main menu — see ADR-079 Decision 5

Governed there rather than here: this ADR is about how many top-level entries an
app has, ADR-079 is about what a top-level entry may be, and configuration
placement is a settings question. ADR-079 Decision 5 names the six current
violations.

### 8. Enforcement — `navigation-budget`, as a ratchet

A hard gate at six would block every pull request in ten repositories on the day
it ships, and a gate that blocks everything is a gate that gets suppressed. The
model is the existing `gate-52 custom-widget-ratchet`.

This gate takes the next free gate number at implementation time, not a number
claimed here — gate-65 has already shipped, as `coding-standard-adoption`, and
is not this gate. Decision 5's own duplicate-index measure did not wait for the
rest of this ADR: it shipped separately as gate-68 `duplicate-index-pages`
(2026-08-19).

- Read the **effective** manifest via `scripts/lib/build_effective_manifest.js`,
  so fragments and relocations count as rendered.
- **At or under 6** — HARD FAIL on exceeding it.
- **Over 6** — the count MUST NOT increase. Diff-scoped per ADR-020, as gate-53
  is: a pre-existing 22-entry menu warns, a change adding a 23rd blocks.
- Decisions 4 and 5 run **WARN** in the first release and promote to blocking
  once the fleet baseline is at or under the cap. Both are judgements about
  what an entry *is*.
- Decisions 2 and 3 are checked together: an entry claiming the personal
  exemption is verified to route to a `type: "dashboard"` page and to carry
  children. An entry claiming the exemption and meeting neither is **counted
  against the budget**, which is the fail-safe direction — the gate never grants
  an exemption it could not verify.
- **The count is emitted on every run, passing or failing.** A gate that prints
  nothing when it passes cannot be shown to have run, and this one's whole value
  is the number it carries.

**The census is committed as the ratchet's floor before the gate lands.** A
ratchet with no recorded starting point reads every repository as already
compliant or already failing depending on which way the default falls, and both
are wrong. The table in Context is that baseline; it is re-measured against each
app's integration branch — not whatever branch happened to be checked out — and
committed with the gate.

## Consequences

**Positive:**

- The fleet's navigation has a number attached to it, and a run that prints the
  number. Today no app knows whether it is unusual, and five of them are.
- Decisions 4 and 5 route growth pressure into the mechanisms that already
  exist — `menu[].query`, `authorization` match clauses, detail-page widgets —
  rather than into the menu, which is the only surface with no natural limit.
- Decision 3 makes the personal-surface exemption cost something. An app that
  wants it builds a personal dashboard, which is a thing users want anyway.

**Negative / trade-offs:**

- **Ten apps carry a WARN for as long as it takes.** A standing warning is a
  standing invitation to stop reading warnings; the ratchet's floor and the
  emitted count are what keep it legible, and the per-app budget changes are
  what make it end.
- **The five worst apps cannot comply by regrouping.** pipelinq at 22, scholiq
  at 21, softwarecatalog and procest at 17, shillinq at 29 need structural
  work — shillinq's is in flight (`ConductionNL/shillinq#923`, see
  Amendments).
  For scholiq and shillinq that work is probably Decision 5, not Decision 1 —
  and this ADR asks them to be measured for role-lens duplication before anyone
  starts moving menu entries, because a regrouping that predates the measurement
  is a regrouping that will be redone.
- **Decision 4 is a judgement call.** "Is Planning a domain or a stage?" has a
  defensible answer both ways in some apps. Shipping it as WARN buys the
  argument time; it does not settle it, and it will produce review disagreements
  that a count never would.
- **The exemptions are a gap someone will use.** Decision 3 closes the obvious
  one. A determined app can still put four domains under one honestly-named
  parent, and no gate will catch it. That is a review concern, and this ADR says
  so rather than pretending the gate is complete.

## Alternatives considered

- **A hard cap with no exemptions** — rejected: Context (2). Counting the
  dashboard and the personal surface against a four-entry budget leaves two, and
  the observed response to an unmeetable rule is a compliant menu that is worse.
- **A count cap and nothing else** — rejected: Context (3). The three entries
  that pushed hrmq over were a record type, a stage and a tool. Any three others
  of that kind satisfy a count.
- **A cap on total entries rather than top-level** — rejected: it punishes an
  app with genuinely many collections for organising them well, and it would
  make shillinq's 358 and scholiq's 92 the headline when the real finding there
  is probably duplication, which a different measurement exposes.
- **Enforce at review, no gate** — rejected: ADR-079 Decision 1 has been in
  force since 2026-08-03 and six apps carry a configuration entry at the top of
  their main menu today. A rule the fleet cannot see itself failing is a rule
  that has already stopped binding.
- **Fold this into ADR-096** — rejected: ADR-096 states the landing/index/detail
  *norm* and says explicitly that it is "not a cap". Overloading it would change
  what a reader thinks ADR-096 decided.

## Related

- **ADR-079** — settings surface placement; Decision 5 owns the
  configuration-out-of-the-main-menu clause and names the six violations.
- **ADR-096** — dashboard landing / index / detail norm; Decision 1 is why the
  dashboard exemption in Decision 2 exists.
- **ADR-020** — gate scope to PR diff; the diff-scoping `navigation-budget`
  inherits.
- **ADR-037 / ADR-044** — the `manifest.d` fragment pipeline and
  `menu-layout.json` relocations, which are how an app restructures its menu
  without changing routes, and therefore the prerequisite for most per-app
  budget work.
- **ADR-024** — the app manifest, where `menu[].query`, `section` and
  `permission` are defined.

## Amendments

### shillinq: 29 top-level entries → Dashboard + 6 domain clusters (2026-08-20)

PR: `ConductionNL/shillinq#923` (`nav-six-clusters`), **open, not yet
merged** — recorded now per Decision 1's own requirement that a menu-set
change be named in an architecture record rather than made quietly; update
this entry if the PR's shape changes before merge.

**This is the compliance case Decision 1 asks for, not the exception case
it names.** Decision 1's own text only requires an amendment for a *seventh*
entry — growing past the cap. shillinq's top-level count is moving the other
direction, from 29 (corrected count, see the Context census note above) down
to 7 rendered top-level entries (Dashboard, Decision 2's exemption, + 6
domain clusters) — under the cap, at the target shape Decision 1 describes.
The same accountability applies regardless of direction: a reader of this
ADR needs to find why 23 former top-levels are no longer there.

**Why nothing could stay at top level (Decision 4):** of the 23 demoted
entries, 15 directly violated Decision 4 — each named a role, a record
type, or a single tool/configuration surface, not a domain. By category:
**record types** — `Orders`, `RecurringInvoicing`, `PaymentRequests`,
`AccountsPayableT2`, `PurchaseOrders`, `Verplichtingen`, `Contracts`;
**role** — `AccountantPortal`; **single tool / standard** —
`Ifrs16Leases`, `DualGaap`, `Ifrs15Revenue`, `Consolidation`,
`ContinuousControlsMonitoring`, `DBACompliance`; **configuration** —
`Administratie` (ADR-079 Decision 5 territory). The remaining 8 demoted
entries (`BankingTreasury`, `Cashflow`, `Projecten`, `Payroll`,
`PublicSector`, `Overheid`, `Subsidies`, `Sustainability`) were not
individually Decision-4 violations — each was itself reasonably domain-
shaped — but consolidated into the cluster that already owns their domain,
since Decision 1 counts top-level entries and six domain-named clusters is
where the fleet-wide taxonomy lands.

**Demotions, by fold target** (fold target names the domain per Decision 4;
source: `nav-six-clusters/design.md` §2):

| Fold target (domain) | Former top-level entries folded in |
| --- | --- |
| Banking & Cashflow | `BankingTreasury`, `Cashflow` |
| Bookkeeping | `Consolidation`, `Ifrs16Leases`, `DualGaap`, `Ifrs15Revenue`, `Projecten`, `Payroll` |
| Sales | `Orders`, `RecurringInvoicing`, `PaymentRequests` |
| Purchasing | `AccountsPayableT2`, `PurchaseOrders`, `Verplichtingen`, `Contracts` |
| Reporting & Compliance | `PublicSector`, `Overheid`, `Subsidies`, `ContinuousControlsMonitoring`, `Sustainability`, `AccountantPortal`, `DBACompliance`, `Administratie` |

**Decision 5 executed in the same change:** duplicate index pages over the
same register+schema (18 of hrmq's 64 that motivated this ADR; shillinq's
own equivalent) fold to one canonical page plus `menu[].query` presets —
64 duplicate index pages → 29 (27 duplicate-carrying schemas → 12), the
mechanism this ADR's Decision 5 specifies. That measure shipped separately
and already merged: gate-68 `duplicate-index-pages`
(`ConductionNL/.github#513`, companion skill `hydra#598`).

**Structural defects fixed en route** (not Decision 1/4/5 items themselves,
found while doing the fold): a top-level/leaf id collision on both
`PurchaseOrders` and `Verplichtingen` (the top-level group renamed to
resolve each); the `Payroll` group mislabeled "People & Projects"; the
duplicate `Public sector` / `Government` pair merged into one cluster
member; 4 dead `config.createDialog` pages deleted (unreachable — no
component read the config key that was supposed to open them).

**Measured outcome:** manifest bytes freed 29,253; byte-budget headroom
2,927 → 32,180. Top-level count 29 → 7 (Dashboard + 6), on the same
effective-manifest counting basis as the corrected Context census line.
