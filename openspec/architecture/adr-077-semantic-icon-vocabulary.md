# ADR-077: Semantic Icon Vocabulary — one icon per concept, fleet-wide

## Status

Proposed

## Date

2026-07-30

## Context

A user who learns that a glyph means "Store" in one Conduction app should read
the same glyph the same way in every other app. Today they cannot. A 2026-07-30
scan of every manifest-shipping app (21 apps, 366 menu entries across
`src/manifest.json` + `src/manifest.d/*.json`) found **120 distinct icons for
262 distinct labels**, with no rule connecting concept to glyph.

Four distinct problems compound:

1. **Two competing dialects, no rule about which to use.** 45 distinct legacy
   Nextcloud CSS classes (`icon-category-dashboard`) coexist with ~75 MDI
   PascalCase names (`ViewDashboardOutline`), sometimes inside one app.
   `CnAppNav` carries a 64-entry `CSS_ICON_TO_MDI` bridge to render the legacy
   dialect monochrome; its own docblock warns that **unlisted** `icon-*` names
   fall through to the raw NC CSS class, which is not safe on NC34+ light
   themes (several now ship a baked white `background-image` data-URI and
   render invisible). Six such names are live in manifests today:
   `icon-category-security` (doriath, hermiq, portaliq, softwarecatalog),
   `icon-briefcase`, `icon-chart` (scholiq), `icon-category`,
   `icon-category-auth` (decidesk), `icon-user-admin` (zaakafhandelapp).

2. **Icons carry no meaning, because they are massively overloaded.** One glyph
   is reused across unrelated concepts, so it communicates nothing:

   | Icon | distinct concepts it represents |
   |---|---|
   | `icon-category-monitoring` | 18 — Reporting, Taxes, Kassabon, Memory, SLA attainment, AI oversight, Process mining … |
   | `icon-comment` | 17 — Advice, Chat, Interpellations, Pupil dossier, Reviews, Zienswijzen … |
   | `icon-category-organization` | 15 — **Store**, Cases, Contracts, Pipeline, Government, Services, Categories … |
   | `icon-checkmark` | 13 — Leads, Tasks, Approvals, Compliance, Decisions, Password health … |

3. **The same concept gets different glyphs in different apps** — 21 drifting
   labels, including the ones a user meets first in every app: **Dashboard**
   (`icon-category-dashboard` ×14 / `ViewDashboardOutline` ×2 / `ViewDashboard`
   ×1), **Documentation** (`icon-info` ×16 / `BookOpenVariant` /
   `InformationOutline`), **Features & roadmap** (`icon-toggle` ×17 /
   `MapMarkerPath`), **Store** (`icon-category-integration` in hermiq vs
   `icon-category-organization` in openbuild), plus Settings, Cases, Case
   types, Contracts, Organisations, My work, Applications, Orders, Compliance,
   Sales.

4. **The drift is already shipping visible defects, not just inconsistency.**
   `CnAppNav.mdiIconComponent()` resolves an MDI menu icon **only** through
   `ICON_MAP` — the registry a host app populates by calling `registerIcons()`.
   Unlike `CnIcon`, it does **not** fall through to `DASHBOARD_ICONS`, and
   `cssIconClass()` returns `''` for any non-`icon-*` value. So an MDI name
   absent from that app's registry yields no `#icon` slot **and** no CSS class:
   the entry renders with **no icon at all**. Live-verified on hrmq
   (2026-07-30, NC 8080): **29 of 72 nav entries render blank** — Configuratie,
   Administraties, Planning, Assets, AVG-verzoeken, Documenten, Jaaropgaven,
   Wagenpark, and 21 more. Static audit across the fleet: **51 menu entries**
   blank (hrmq 36, shillinq 13, decidesk 1, openconnector 1). Contributing
   causes: decidesk calls `registerIcons()` **with no arguments** (registers
   nothing) and has no `src/icons.js`; shillinq invented **28 MDI names that do
   not exist upstream** (`LedgerOutline`, `FileSignOutline`,
   `SwapHorizontalBoldOutline`, `FinanceOutline`, …) and aliased them locally,
   so those names render in shillinq but are silently blank anywhere they are
   copied.

The root cause of (4) is architectural: **a per-app icon registry makes every
app independently responsible for a fleet-wide concern**, and there is no
signal when it is incomplete. Every app that adds a menu entry must remember to
edit a second file, and forgetting produces a silent blank rather than an error.

ADR-062 rule 8 already requires detail-page widget icons to be "resolvable by
the shared icon registry", and ADR-053 established the precedent that a
manifest presentation field takes a **semantic token** resolved by the library
rather than a raw literal. This ADR extends both to navigation and names the
vocabulary.

## Decision

### 1. MDI PascalCase is the only icon dialect in manifests

A manifest `icon` field MUST hold an MDI PascalCase name (`ViewDashboardOutline`)
that exists in `vue-material-design-icons`. Legacy Nextcloud `icon-*` CSS class
names are **deprecated** in manifests. The `CSS_ICON_TO_MDI` bridge in
`CnAppNav` stays as back-compatibility for un-migrated apps and for
third-party/host-provided entries — it is not a target for new work. The two
non-name forms stay legal and unchanged: an image URL / `data:` URI and a raw
SVG path (`CnIconBrowser`'s Gemeente / Den Haag / RVO sets).

### 2. One concept, one icon — the vocabulary is shared and versioned

`@conduction/nextcloud-vue` owns a `SEMANTIC_ICONS` table mapping a **concept
slug** to exactly one MDI name. It is a bijection: no concept has two icons, and
no icon serves two concepts. Adding a concept is a library change with a
one-line rationale, not a per-app choice. Every name in it is validated against
the installed `vue-material-design-icons` set at build time, so an invented name
cannot enter the table (the check that caught `LedgerOutline`).

**Tier A** concepts are the cross-app chrome every user meets in every app.
An app that has the concept MUST use the Tier A icon — this is what buys
recognisability, and it is gate-enforced.

**Tier B** is the shared domain vocabulary. An app SHOULD use the Tier B icon
when it has the concept; a domain-specific need not covered by Tier B is
resolved by adding a concept to the table, not by inventing a local name.

A concept whose LABEL means different things in different domains does not
belong in this table at all. gate-60 resolves a concept by matching a schema
title, lowercased, so `application` matched both a software application and an
ATS job application, and told four apps (stackiq, learniq, buildiq, humaniq) to
put a generic app-window icon on a candidate. Adding a `job-application` key
could not fix it, because the label "Application" always resolves to
`application`: the collision is in the key. `application` was therefore removed
rather than disambiguated. `apps` is unambiguous and stays.

### 3. The library registers the vocabulary; apps stop hand-maintaining registries

The library's rendering components (`CnAppNav`, `CnIcon`) consult the vocabulary
directly: resolution order is the app's `registerIcons()` entries first (so an app
can still override), then `SEMANTIC_ICON_COMPONENTS`, then the widget registry.
Per-app `registerIcons()` calls and `src/icons.js` files remain supported for
genuinely app-specific glyphs (larpingapp's `Sword`), but they stop being
load-bearing for anything in the vocabulary. This deletes the defect class in
Context (4) rather than asking 21 apps to each maintain a longer list correctly.

The vocabulary is a **pure export**, deliberately not an import-time
`registerIcons()` side effect. The published dist's `sideEffects` allowlist has
previously tree-shaken import-time side effects out of consumer bundles, and that
failure is silent — nothing renders, no error. Making the renderer pull the table
it needs removes any side-effect ordering to get wrong and leaves nothing for a
bundler to drop.

### 4. An unresolvable icon degrades visibly, never invisibly

`CnAppNav` MUST render a visible fallback glyph (`HelpCircleOutline`, matching
`CnIcon`) when an icon name resolves to nothing — the same discipline ADR-062
rule 8 states for widget headers. A missing icon must look wrong so it gets
fixed; today it looks like a deliberate design choice. This is the honesty rule:
**silent blank is worse than a wrong glyph**, because only one of the two is
discoverable.

### 5. Icons are semantic, never decorative

An icon is chosen for what the entry *is*, not for visual variety. Two menu
entries meaning the same thing in different apps carry the same glyph even when
their labels differ (`Zaken` / `Cases` / `Dossiers` → `case`). Conversely, two
entries in one app that mean different things MUST NOT share a glyph — the
overloading in Context (2) is the failure this forbids. Where an app legitimately
needs the same concept twice at different scopes, the distinction belongs in the
label, not in a second arbitrary glyph.

### 6. Migration is mechanical and gate-ratcheted

Gate 60 (`hydra-gate-icon-vocabulary`) validates every changed manifest
against the hydra-vendored `scripts/schemas/semantic-icons.json` (not the app's
pinned copy, same rule as gate 22),
diff-scoped per ADR-020:

- **HARD FAIL** — an `icon` value that is neither a vocabulary concept's icon,
  an existing MDI name, a URL/`data:` URI, nor an SVG path (catches invented
  names like `LedgerOutline` before they ship).
- **HARD FAIL** — a Tier A concept rendered with a non-canonical icon.
- **HARD FAIL** — a legacy `icon-*` name **not** present in `CSS_ICON_TO_MDI`
  (the NC34 invisible-glyph hazard).
- **WARN** — any remaining bridged legacy `icon-*` name (deprecation pressure),
  and a Tier B concept using a non-canonical icon.

The gate does **not** try to detect "one icon used for several entries" from
labels. Rule 5 deliberately allows one concept at different scopes to share a
glyph, and concept is not recoverable from arbitrary labels, so a label-count
heuristic flags correct manifests. One-icon-one-concept is enforced where it is
decidable — the vocabulary table itself is asserted to be a bijection by
nextcloud-vue's `tests/components/semanticIcons.spec.js`.

When `vue-material-design-icons` is not installed the gate cannot tell an
invented name from a real one; it says so on stdout rather than passing quietly.

## Consequences

- A glyph becomes readable across the fleet: Store is `StoreOutline`
  everywhere, Dashboard is `ViewDashboardOutline` everywhere.
- 51 blank menu entries are fixed, and the mechanism that produced them stops
  being reachable — the library, not each app, guarantees resolution.
- Overloading is designed out: because the table is a bijection, an app cannot
  express "Store" and "Cases" with one glyph without failing the gate.
- Apps lose the freedom to pick glyphs ad hoc. Adding a genuinely new concept is
  a nc-vue PR, which is slower than editing a manifest — deliberately, since
  that is where a fleet-wide vocabulary belongs.
- ~45 legacy `icon-*` usages migrate across nearly every app. The ratchet plus
  the retained bridge make this incremental rather than a flag day; nothing
  breaks while an app is mid-migration.
- shillinq's 28 invented names must resolve to real MDI names or become
  vocabulary concepts. Its app-local aliases stop being an acceptable pattern.
- **Bundle cost is real and accepted, not zero.** Because the renderer consults
  one table, the vocabulary's icons are bundled whether or not an app references
  them — a pure export cannot be tree-shaken per-key. Measured: the vocabulary's
  132 icons add **98 icons / ~35 KB of SVG path data** on top of the 101 icons
  the library already imports unconditionally (the widget registry plus the
  `CSS_ICON_TO_MDI` bridge). That is the price of making resolution guaranteed
  instead of per-app, and it buys the removal of a silent-failure class. Icons
  are still imported individually (no barrel/wildcard), so the cost is bounded by
  the table's size and visible in review when it grows.

## Amendment 2026-07-30 — scope is EVERY icon field, not just menus

The first rollout migrated `menu[]` because that is the cross-app chrome. Page
and tab icons, widget headers, and `actions[]` / `headerActions[]` entries were
left on legacy `icon-*`. That split was not defensible: those render through the
same CnIcon registry, and an unbridged legacy name is an invisible white glyph on
NC34+ light themes **wherever it appears**, not only in the navigation. Rules 1–5
apply to every `icon` field in a manifest, and gate 60 walks the whole document.

Two consequences:

1. **An actions family.** A menu entry names a domain NOUN; an action entry names
   a VERB. The vocabulary gained `view`, `create`, `edit`, `delete`, `run`,
   `test`, `upload`, `publish`, `download`, `refresh`, `open-external`, `copy`,
   `share`, `filter`, `print`, `image`, `link`, `more`, `save`, `cancel`,
   `alert`. 132 concepts → **153**, still a bijection.

2. **Foreign icon systems are out of scope, explicitly.** A bare lowercase value
   (`search`, `cubes`, `building`, `world`) is not this dialect —
   softwarecatalog's public ContentBlocks landing-page data carries a
   FontAwesome-style set drawn by a different renderer. Only `icon-*` classes and
   PascalCase MDI names are ADR-077's business; the gate ignores the rest rather
   than emitting noise.

Where a label named no concept, the migration used the `CSS_ICON_TO_MDI` bridge
target — the glyph already on screen — so those entries changed dialect without
changing appearance.

## Amendment 2026-07-30 (b) — the ContentBlocks dialect, and a gate that enforces registration

**A second dialect exists and is legitimate.** opencatalogi's page editor offers
13 lowercase icon names (`search`, `cubes`, `cube`, `users`, `building`,
`document`, `gear`, `link`, `world`, `truck`, `scroll`, `themes`, `house`) for
ContentBlocks cards. They are stored in page/register data and rendered by the
**public Softwarecatalogus website** with its own glyph set — not by CnIcon — and
they are documented for end users in that site's page-management handleiding.
That makes them a published contract: renaming them to MDI would break the public
site and invalidate the documentation.

So they are **governed, not exempted**. The set is declared in
`scripts/schemas/semantic-icons.json` as `contentBlockIcons`, and any lowercase
icon value outside it is a gate failure. The previous revision skipped every
lowercase value wholesale, and that blanket exemption hid a real defect —
shillinq's `AppointmentSeries` schema carried `calendar-sync`, a kebab-cased
`CalendarSync` that resolves to nothing. Adding a name to the set now requires
updating three things together: the editor's picker, the vendored mirror, and the
public site's glyph mapping.

**The gate now enforces the rule the ADR is actually about.** Rule 3 says an app
must not have to hand-maintain a registry for vocabulary icons, but nothing
checked that the registry it *does* keep is complete — which is exactly how 51
menu entries came to render with no icon at all. Gate 60 now fails when:

- a name the manifests use is **not registered** via `registerIcons()`;
- `src/main.js` **never calls** `registerIcons()`, or calls it with **no
  arguments** (eleven apps did the latter and looked fine only because every icon
  was still a bridged `icon-*` class);
- a **bridged legacy** `icon-*` appears at all. This was a warning while the
  fleet carried ~350 of them; every app is now at zero, so one reappearing is a
  regression rather than debt.

It also reads the OpenRegister register files under `lib/Settings`, not just
manifests — a schema's `icon` is drawn by CnIcon in index and detail headers
exactly like a manifest one, and skipping those files is how `calendar-sync`
survived.

## The vocabulary

Concept slugs are stable identifiers; the ICON column is the canonical MDI
component name. 153 concepts, 153 distinct icons — every name validated against
`vue-material-design-icons` (7,447 available).

### Tier A — universal chrome (MUST)

| Concept | Icon | Replaces today |
|---|---|---|
| `dashboard` | **ViewDashboardOutline** | `icon-category-dashboard` / `ViewDashboard` / `ViewDashboardOutline` |
| `documentation` | **BookOpenVariantOutline** | `icon-info` / `BookOpenVariant` / `InformationOutline` |
| `features-roadmap` | **MapMarkerPath** | `icon-toggle` / `MapMarkerPath` |
| `settings` | **CogOutline** | `icon-settings` / `Cog` / `CogOutline` |
| `admin` | **ShieldAccountOutline** | `icon-settings` / `CogOutline` / `icon-category-organization` |
| `search` | **Magnify** | `icon-search` |
| `store` | **StoreOutline** | `icon-category-integration` / `icon-category-organization` |
| `tutorial` | **PlayCircleOutline** | `icon-play` |
| `about` | **InformationOutline** | `icon-info` |
| `notifications` | **BellOutline** | — |
| `activity` | **Pulse** | `icon-history` |
| `audit-trail` | **History** | `icon-history` / `TextBoxOutline` |
| `my-work` | **ClipboardAccountOutline** | `icon-user` / `icon-checkmark` / `icon-toggle` |

### Tier B — shared domain vocabulary (SHOULD)


**Data & Records**

| Concept | Icon |
|---|---|
| `data` | DatabaseOutline |
| `schema` | FileTreeOutline |
| `record` | CubeOutline |
| `data-quality` | ClipboardPulseOutline |
| `import` | DatabaseImportOutline |
| `export` | DatabaseExportOutline |
| `migration` | DatabaseArrowRightOutline |
| `mapping` | SwapHorizontal |
| `log` | TextBoxOutline |
| `job` | ClockOutline |

**Documents & Files**

| Concept | Icon |
|---|---|
| `document` | FileDocumentOutline |
| `documents` | FileDocumentMultipleOutline |
| `folder` | FolderOutline |
| `template` | FileReplaceOutline |
| `catalogue` | Bookshelf |
| `signing` | SignatureFreehand |
| `contract` | FileSign |
| `correspondence` | EmailOutline |
| `attachment` | Paperclip |

**Cases & Process**

| Concept | Icon |
|---|---|
| `case` | FolderAccountOutline |
| `case-type` | FolderCogOutline |
| `task` | CheckboxMarkedCircleOutline |
| `tasks` | FormatListChecks |
| `workflow` | SitemapOutline |
| `board` | ViewColumnOutline |
| `approval` | CheckDecagramOutline |
| `decision` | Gavel |
| `queue` | TrayFull |
| `deadline` | ClockAlertOutline |
| `objection` | FileAlertOutline |
| `appeal` | ScaleBalance |

**Communication**

| Concept | Icon |
|---|---|
| `chat` | MessageTextOutline |
| `comment` | CommentOutline |
| `meeting` | CalendarAccountOutline |
| `agenda` | CalendarTextOutline |
| `appointment` | CalendarClockOutline |
| `calendar` | CalendarOutline |
| `consultation` | CommentQuestionOutline |
| `forum` | ForumOutline |

**People & Organisations**

| Concept | Icon |
|---|---|
| `person` | AccountOutline |
| `people` | AccountMultipleOutline |
| `group` | AccountGroupOutline |
| `role` | AccountKeyOutline |
| `organisation` | OfficeBuildingOutline |
| `organisation-unit` | Domain |
| `partner` | HandshakeOutline |
| `client` | AccountStarOutline |
| `employee` | AccountTieOutline |
| `lead` | AccountArrowRightOutline |
| `prospect` | AccountSearchOutline |
| `substitution` | AccountSwitchOutline |

**Commerce & Finance**

| Concept | Icon |
|---|---|
| `sales` | CartOutline |
| `purchasing` | CartArrowDown |
| `product` | PackageVariantClosed |
| `inventory` | Warehouse |
| `order` | ClipboardListOutline |
| `invoice` | ReceiptTextOutline |
| `payment` | CreditCardOutline |
| `payroll` | CashSync |
| `expense` | ReceiptOutline |
| `bank` | BankOutline |
| `bank-transaction` | BankTransfer |
| `bookkeeping` | NotebookOutline |
| `tax` | PercentOutline |
| `budget` | CalculatorVariantOutline |
| `forecast` | ChartTimelineVariant |
| `revenue` | CurrencyEur |
| `pricing` | TagOutline |
| `subsidy` | HandHeartOutline |

**Reporting & Monitoring**

| Concept | Icon |
|---|---|
| `report` | FileChartOutline |
| `reporting` | ChartBoxOutline |
| `analytics` | ChartLineVariant |
| `kpi` | Speedometer |
| `monitoring` | Gauge |
| `statistics` | ChartBar |
| `process-mining` | ChartSankey |

**Security & Compliance**

| Concept | Icon |
|---|---|
| `security` | ShieldOutline |
| `compliance` | ClipboardCheckOutline |
| `policy` | ShieldCheckOutline |
| `vulnerability` | ShieldAlertOutline |
| `certificate` | CertificateOutline |
| `vault` | LockOutline |
| `key` | KeyOutline |
| `authorization` | ShieldKeyOutline |
| `privacy` | ShieldLockOutline |
| `anonymization` | EyeOffOutline |
| `consent` | FileCheckOutline |
| `confidentiality` | FileLockOutline |
| `retention` | CalendarRemoveOutline |
| `governance` | ShieldCrownOutline |

**Integration & Technology**

| Concept | Icon |
|---|---|
| `integration` | Api |
| `connection` | TransitConnectionVariant |
| `webhook` | Webhook |
| `automation` | VectorPolylinePlus |
| `agent` | RobotOutline |
| `ai` | Brain |
| `tool` | ToolboxOutline |
| `apps` | ViewGridOutline |
| `module` | PuzzleOutline |
| `source` | SourceBranch |

**Location & Geo**

| Concept | Icon |
|---|---|
| `location` | MapMarkerOutline |
| `map` | MapOutline |
| `map-layer` | LayersOutline |

**Learning**

| Concept | Icon |
|---|---|
| `course` | BookOpenPageVariantOutline |
| `learning` | SchoolOutline |
| `competency` | MedalOutline |
| `timetable` | TableClock |
| `progress` | TrendingUp |
| `portfolio` | BriefcaseOutline |
| `exam` | ClipboardTextOutline |
| `student` | AccountSchoolOutline |

**Publish, Test Connection).**

| Concept | Icon |
|---|---|
| `view` | EyeOutline |
| `create` | Plus |
| `edit` | PencilOutline |
| `delete` | DeleteOutline |
| `run` | PlayOutline |
| `test` | CheckCircleOutline |
| `upload` | Upload |
| `publish` | CloudUploadOutline |
| `download` | Download |
| `refresh` | Refresh |
| `open-external` | OpenInNew |
| `copy` | ContentCopy |
| `share` | ShareVariantOutline |
| `filter` | FilterVariant |
| `print` | PrinterOutline |
| `image` | ImageOutline |
| `link` | LinkVariant |
| `more` | DotsHorizontal |
| `save` | ContentSave |
| `cancel` | CloseCircleOutline |
| `alert` | AlertCircleOutline |

**Hr**

| Concept | Icon |
|---|---|
| `leave` | CalendarWeekendOutline |
| `hours` | ClockCheckOutline |
| `onboarding` | AccountPlusOutline |
| `offboarding` | AccountMinusOutline |
| `vacancy` | AccountBoxOutline |
| `asset` | DesktopTowerMonitor |
| `fleet` | CarOutline |

## Related

- ADR-024 / ADR-036 (App manifest, universal widget manifest) — the `icon` field
  this constrains.
- ADR-044 (Menu architecture) — the menu pipeline whose entries carry these icons.
- ADR-053 (Semantic color tokens) — the precedent: a manifest presentation field
  takes a semantic token the library resolves, not a raw literal.
- ADR-062 rule 8 (Detail-page grid discipline) — already requires widget icons to
  resolve against the shared registry; this ADR names the registry's vocabulary
  and extends the rule to navigation.
- ADR-010 (NL Design System) — monochrome `fill:currentColor` glyphs are what
  keep the nav themable in light, dark, and NL-government themes.
- ADR-020 (Gate scope is the PR diff) — how gate 33 is scoped.
