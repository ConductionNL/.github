---
name: hub_patterns-research-and-reasoning
description: "Reasoning and research patterns: the one lesson about instruments that report success, diagnosis traps, search-before-building scope, public-register and market research"
metadata:
  type: reference
  node_type: hub
  hub: patterns
  visibility: public
---

# Patterns: research and reasoning

**Belongs here:** lessons about reasoning itself (instruments, controls, theories, scope boundaries) and about market, tender and public-register research.

**Not here:** a concrete test or harness trap → [[hub_patterns-tests-and-e2e]]; a concrete gate or tooling trap → [[hub_patterns-ci-gates-and-tooling]]; product-code behaviour → [[hub_patterns-openregister-and-ui]]

## The one lesson: instruments that report success

The index keeps the principle and the links; the operative readings live here.

- 🔴 **5 WAYS DESIGN-SYSTEM ADOPTION FAILS WHILE THE PAGE RENDERS** → [[design-system-adoption-silent-failures]] — only **COMPUTED STYLE + GEOMETRY** see them. **A comparison is only as wide as its fixture.**
- 🔴🔥 **`IFS=$"\t"` IS LOCALE-TRANSLATION, NOT A TAB** → [[ifs-dollar-double-quote-mangles-every-path]] — 186 worktrees reported "clean" without one check running. 🔑 **THE CONTROL MUST COVER THE LAYER THAT MADE THE NUMBER.** ⚠️ **`git status` WRITES the index** — dead as an age signal.
- 🔴🔥 **A GUARD MUST BE CHECKED IN THE POSITIVE DIRECTION TOO** → [[a-guard-must-be-checked-in-the-positive-direction]] — "stop doing X in S" needs **X gone in S _and_ X still there in not-S**. `getCurrentUser()` resolves at MODULE-EVAL time ⇒ null in an init script. 🔑 **read `head[data-user]`.** ⚠️ **a `window`-scoped singleton cannot cross a FRAME.**
- **An instrument built from the same source as the bug reports ZERO** → [[gate-helper-writes-a-log-not-an-exit-code]]. `$?` after a pipe = LAST stage.
- 🔴🔥 **A WRITE TOOL THAT CANNOT READ ITS OWN OUTPUT, AND REPORTS SUCCESS** → [[a-write-tool-that-cannot-read-its-own-output]] — a CONTROL file split reader- from writer-broken in ONE call. **ROUND-TRIP ANY WRITER.**
- 🔴 **A DENYLIST ROTS WHEN THE CAPABILITY IS RENAMED** → [[a-denylist-rots-when-a-capability-is-renamed]]. 🔑 **ASK THE MODEL TO LIST ITS TOOLS.** ⚠️ over-denying fails SILENTLY.
- 🔴 **THE SLOW PART OF AN AGENT TURN IS THE HARNESS, AND IT ALONE DEGRADES UNDER LOAD** → [[harness-overhead-is-load-sensitive-inference-is-not]] — process init swings **7×**.
- **AN AUTOFIX CAN CHANGE MEANING** — `--fix` also fixes SUPPRESSED violations; withhold, keep the rule on, record the debt. **CANCELLED/SKIPPED ≠ FAILED ≠ PASSED** · **a DECLARED gate may be enforced NOWHERE** · **`\b` fails after `_`** · **a control sharing your instrument is NOT a control** → [[cancelled-is-not-failed-and-red-bases]] · [[a-rename-must-reach-bare-identifier-keys]] · [[measure-the-entrypoint-not-the-chunk]].
- 🔴 **TWICE: AN UNREADABLE API RESPONSE MERGED A KNOWN-FAILING PR** → [[my-own-merge-guard-read-empty-as-pass]]. ⚠️ check for another agent mid-sweep.
- 🔴 **TWO AGENTS FIXING ONE LINT ERROR = CLEAN MERGE + DOUBLED PROSE** → [[two-agents-fixing-one-lint-error-doubles-the-prose]] — 6 docblocks explained themselves twice; no gate sees redundancy. 🔑 **before sweeping a CATEGORY, grep whether someone already did.** ⚠️ a rising error count on a shared branch is not YOUR damage — check WHICH files.
- 🔴🔥 **A RENAME'S UNIT FIXTURES ARE RENAMED WITH IT, SO THEY PROVE NOTHING — ONLY LIVE DATA CARRIES THE OLD DIALECT** → [[hrmq-refactor-programme]] — 1110 green + psalm + Ajv, and the rule silently exempted the one real vehicle. 🔑 **diff LIVE ROWS after any rename; acceptance = the RULE COUNT, not the migration's log.**
- 🔴 **NC INITIAL STATE IS `<input type=hidden value=base64>` — `.textContent` IS ALWAYS `''`, SET OR UNSET.** **A property that cannot say NO is not evidence.**
- 🔴🔥 **A TOLERANT READER MASKS A WRONG WRITER** → [[the-editor-wrote-a-dialect-the-engine-could-not-read]] — store wrote `{source,target}`, engine reads ONLY `{from,to}`, canvas normalised both. Drawn, saved 200, **invisible to the runtime**. 🔑 **test what the CONSUMER receives.**
- 🔴🔥 **MY NEGATIVE CONTROLS WERE ALL ONE NODE ROLE, SO A VALIDATOR BLIND TO TRIGGERS LOOKED TRUSTWORTHY** → [[a-validator-blind-to-a-whole-node-role]] — 🔑 **vary the control across the instrument's WHOLE DOMAIN, not just its happy edge.** · **`job.singleRun` declared+editable+read nowhere** ⇒ "run once" ran forever.
- 🔴 **OPEN THE SCREENSHOT FIRST — a FIRST-OPEN MODAL COVERS THE CANVAS IN EVERY CI RUN** → [[a-first-open-modal-covers-the-canvas-in-every-ci-run]] — dismissed via `localStorage`, so a fresh Playwright context meets it EVERY time; it covers only the MIDDLE, so sidebar assertions pass and it hid for months.

### Full index of pattern references

Moved here from `MEMORY.md` to keep the index small; every one of these is an
expression of the one lesson above.

[nlds](reference_design-system-adoption-silent-failures.md) ·
[ifs](reference_ifs-dollar-double-quote-mangles-every-path.md) ·
[guard+](reference_a-guard-must-be-checked-in-the-positive-direction.md) ·
[helper](reference_gate-helper-writes-a-log-not-an-exit-code.md) ·
[writer](reference_a-write-tool-that-cannot-read-its-own-output.md) ·
[deny](reference_a-denylist-rots-when-a-capability-is-renamed.md) ·
[harness](reference_harness-overhead-is-load-sensitive-inference-is-not.md) ·
[cancel](reference_cancelled-is-not-failed-and-red-bases.md) ·
[keys](reference_a-rename-must-reach-bare-identifier-keys.md) ·
[entry](reference_measure-the-entrypoint-not-the-chunk.md) ·
[empty](reference_my-own-merge-guard-read-empty-as-pass.md) ·
[dupe](reference_two-agents-fixing-one-lint-error-doubles-the-prose.md) ·
[edge](reference_the-editor-wrote-a-dialect-the-engine-could-not-read.md) ·
[blind](reference_a-validator-blind-to-a-whole-node-role.md) ·
[modal](reference_a-first-open-modal-covers-the-canvas-in-every-ci-run.md)

## Diagnosis and scope

### 🔑 "NOT FROM HERE" IS NOT AN ANSWER: FOLLOW THE INCONSISTENCY TO THE DATA

2026-09-09. A folder button rendered `Vergunning 1` where the config said no
count should appear. Three readers, from opposite ends, all established the same
negative: nothing in the library sets that count. Register path, filter menu,
quick-filter bar, compiled build, installed dist and `main` all agree.

**The answer was in the seed data.** `fixtures.ts` names the case type
``${RUN_PREFIX} Vergunning ${machineSuffix}``, so the `1` is a per-call counter
inside the TITLE. No count is rendered anywhere. The spec's own comment already
said so.

🔑 **The tell was an inconsistency nobody's reading explained.** The helper's
comment claimed a type with no matches renders *without* the count; no library
path behaves that way. **A rendering component cannot produce "sometimes a
suffix, sometimes not" for a value it never sets.** That impossibility was the
signal that the variation lived in the data, not the render, and it was visible
an hour before anyone acted on it.

⚠️ Establishing that a value does not come from the code you are reading is
progress, not a conclusion. It narrows the search; it does not end it. Stopping
at "not from here" is how three people spend an hour on a library defect that
does not exist.

Related: [[absence-in-the-place-i-looked-is-not-absence]] is the same
error in the other direction.

### 2026-10-05: a scope note that promises a companion artefact becomes a measurement error when nobody builds it

The Woo stack column's header read: "The stack is the three apps the product names: integriq,
openregister, opencatalogi. Sibling apps that are NOT in this column: hermiq, anonymiq, dossiq,
**portaliq**. They get their own column in **openwoo-plus.tsv**."

`openwoo-plus.tsv` was never created. The exclusion was deliberate and documented; the other half of
the bargain was not kept, and nobody noticed for a day because the header reads as a complete thought.

**What it cost.** 27 matrix rows name portaliq as where the capability lives, and our column rated 20
of them not-yes. The gap triage then parked 16 gaps as "portaliq's, not ours to build" — defensible
only if portaliq is scored somewhere, and it was scored nowhere. So the published figure understated
us on exactly the half a citizen sees, and the triage leaned on an app no column measured. **Ruben
caught it from the page's own subtitle, not from the data.**

🔑 **A scope exclusion is only honest while its companion exists.** When a header says "X is measured
elsewhere", that elsewhere is a deliverable: create it empty on the same day, or fold X in. An
exclusion with no counterpart is indistinguishable from an omission once the author is gone.

🔑 **Grep your own scope notes for promised artefacts before publishing a total.** `openwoo-plus.tsv`
was one `ls` away from being caught.

Related: [[a-closing-note-is-not-a-closed-row]] — prose and the counted record are two different
records, and only the counted one is counted.

### 2026-10-05: "search before building" must search SIBLING APPS' BUILT CODE, not only open PRs

We built Woo request intake in opencatalogi (#1736) and pointed portaliq at it (#1192) while **dossiq
already had a live Woo request stack**: `lib/Woo/WooRequestIntake.php`, accepted spec `woo-case-type`
(terms, eight stages, per-stage notices, decision letter), objections, and portaliq's dossier flow already
feeding it. The parallel-fix check looked at open PRs on the target repo only, so a capability already
SHIPPED in a sibling app was invisible. Ruben then made dossiq the owner, turning a day's work into a
migration.

Same blind spot twice in one day: portaliq was outside the measured stack and 27 rows were mis-scored;
dossiq was outside it and a whole capability was rebuilt. **The measurement boundary became the search
boundary.**

🔑 Before building a capability, grep every fleet app's `development` for it (code AND
`openspec/specs` + `openspec/changes`), not just the target app's PRs. A capability measured nowhere is
not a capability that exists nowhere. Related: [[check-for-a-parallel-fix-before-building-one]] and the
promised-companion-artefact entry above.

- 🔴🔥**ONE FIX IS NOT THE CLASS** → [defect-class](reference_fixing-one-instance-of-a-defect-class.md) · a 5-app fix travels with the rollout → [rollout-fix](reference_a-fix-proven-on-five-apps-must-travel-with-the-rollout.md) · archiving breaks `@spec` → [dead-spec-tags](reference_archiving-a-change-breaks-every-spec-tag-pointing-at-it.md).

## Public registers research

### 2026-10-05: in a public register, the OLD product name is load bearing

Searching the algoritmeregister for a vendor by its current names undercounted by a third.
`xxllnc|zaaksysteem.nl|mintlab` returned **87** of 1,574 records; adding **`datamask`**, the former
product name, returned **150**. Verified first hand, not taken from the lane: both numbers reproduce
exactly against the register's own full export
(`https://algoritmes.overheid.nl/api/downloads/site-data/json`, 1,574 records).

**Why**: entries written in 2022 and 2023 were never renamed when the product was. A register records
what the buyer wrote on the day they wrote it, so it preserves every historical name forever.

🔑 **Search a register by every name a thing has ever had, not the name it has now.** Then say in the
method which names you searched, so the next reader can tell an absence from a miss.

This is the same shape as our own fleet rename ([[fleet-iq-renaming]]): the app id moves, and
any literal already written into stored data is frozen forever. We know the rule from the inside and
still nearly missed it from the outside.

Related: [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]] — asking a filtered question and
then reasoning about the whole is the same failure, and here the filter was a name.

### 2026-10-05: register entries copy each other ACROSS VENDORS — count independent texts, not entries

The Gooise Meren algoritmeregister entry (`/67654866`) names ZyLAB as provider and never names xxllnc,
yet 30 of its 34 long sentences appear word for word in xxllnc/DataMask entries (measured first hand).
Octobox entries at Zundert, Woensdrecht, Kampen, Zuiderzeeland carry DataMask paragraphs; Zundert's has
the vendor name swapped in. Two "Octobox" entries are a third product (Anonimizer).

Cost: the coverage pass used the copied entry as ZyLAB's only witness for three capabilities, and a
"three of five products force a full page check" convergence claim went into a pushed commit. It was two.

🔑 Before a register entry counts as evidence for a vendor, check its sentences do not also appear
under another vendor. A convergence flag needs N independent TEXTS. Same family as
[[i-asked-for-a-subset-and-then-reasoned-about-the-whole]] and the old-product-name entry above.

## Market, tender and company pointers

- [Brand hex](reference_conduction-brand-hex.md) cobalt `#21468B`·[strict rules](feedback_brand-rules-strict.md)·[app-icon](reference_app-icon-white-fill.md)·[EUPL-1.2](project_conduction-apps-eupl-license.md)·[Company](project_conduction-company-details.md)·[schema.org marker](reference_schemaorg-marker-convention.md)·[Integration MCP](project_integration-registry-mcp-value.md)·[Ollama/Qwen](ollama-qwen-setup.md).
- 🔥🔥 [TenderNed has NO contract value → cross-ref `pbNummerTed`→TED; NL 0%→40.3%](reference_tenderned-has-no-values-use-ted-crossref.md) — sync only called SEARCH → 54,299 zeroed. ⚠️ €12T sentinels → reject ≥€10B. ⚠️ OR `configurations/import` says "successful" with EMPTY arrays. 🔑 OC brokered path=`configuration.authentication.credentialRef`.
- 🔥🔥 [market_sizing_estimates is APPEND-ONLY → SUM(tam_eur) inflated TAM 68%](reference_spectr-market-sizing-append-only-tam-inflation.md) — Fix=`DISTINCT ON … calculated_at DESC`.
- 🔥 [Spectr doc pipeline GREEN-BUT-DEAD: NULL file_format=parser skips all](reference_spectr-doc-pipeline-null-format-blocks-parsing.md) — 7,467 "backlog" PHANTOM. Fix=magic-byte sniff.

## Completed-programme pointers

- [dutch-english](dutch-english-vocabulary.md) · [fleet-08-11](fleet-2026-08-11.md) · [alignment](nextcloud-alignment-2026-08-13.md) · [eslint10](reference_eslint10-ncconfig9-migration.md) · [sync/endpoints](sync-endpoints-db.md) · [portaliq](portaliq-phase-two.md) · [OR contract ADR-084](openregister-contract-programme.md)

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (58)

- [[dutch-english-vocabulary]]: Dutch→English vocabulary programme (08-14) — ✅ COMPLETE
- [[a-defect-read-from-code-is-a-candidate-until-its-caller-path-is-traced]]: Defects lanes found by static code reading were wrong often enough that I relayed two false ones to Ruben (27-28 Sep 2026); trace callers and fallbacks at the tip before calling a finding real
- [[a-frame-audit-judges-every-frame-of-that-take-fresh]]: A frame audit against the boards must judge every frame of THAT take fresh; notes carried over from an earlier review go stale because lanes fix things between takes.
- [[brand-rules-strict]]: Hard rules for any visual artefact in the Conduction design system. Pointy-top point-up always, solid colours only, hex shapes for backgrounds, real company data on stationery.
- [[persist-research-to-db]]: Competitor/feature/app research must be persisted to Specter's Postgres DB — never into markdown dossier folders (in apps-extra/{app}/, in concurrentie-analyse/{app}/, or anywhere else)
- [[fleet-2026-08-11]]: Fleet programme — 2026-08-08 → 08-11 (detail)
- [[nextcloud-alignment-2026-08-13]]: Nextcloud CI/CD alignment — 2026-08-12/13
- [[ollama-qwen-setup]]: Local LLM configuration — Qwen 3.5 on Ollama with GPU optimizations for RTX 3070 Laptop 8GB
- [[openregister-contract-programme]]: OpenRegister contract programme (08-15) — ✅ ADR-084 published, gated, adopted by 7 apps
- [[portaliq-phase-two]]: Portaliq phase two — the fleet's headless CMS (08-15)
- [[conduction-apps-eupl-license]]: All Conduction apps are EUPL-1.2 canonically; AGPL in nextcloud/info.xml or README is the Nextcloud-store-listing workaround, not a real license.
- [[conduction-company-details]]: Real legal/contact details for Conduction BV. Use these on stationery, invoices, contracts, signatures, never placeholder addresses or KvK numbers.
- [[fleet-iq-renaming]]: Final app-renaming board (decided 2026-08-21) — every fleet app's new -iq/-inq name, the collision research behind it, and the scheme rule
- [[integration-registry-mcp-value]]: The strategic value of OpenRegister's integration registry (ADR-019) is MCP-enablement — it gives AI-agent access to NC apps that lack native MCP tools
- [[schema-research-strategy]]: Schema definitions should be researched from schema.org, standards, competitor models, and API docs — OpenRegister metadata must not be duplicated
- [[a-denylist-rots-when-a-capability-is-renamed]]: hermiq's governed CLI denied Task/TaskOutput/TaskStop but not the TaskCreate/TaskGet/TaskList/TaskUpdate surface that replaced them, and never denied SendMessage/ListAgents — the capability survived the rename while the denylist entry stopped matching; found by ASKING THE MODEL to list its tools
- [[a-first-open-modal-covers-the-canvas-in-every-ci-run]]: CnSupportDialog is a first-open note dismissed via localStorage — every Playwright context starts empty, so CI meets it EVERY run, centred over the flow canvas.
- [[a-fix-proven-on-five-apps-must-travel-with-the-rollout]]: I fixed the wizard-mask e2e regression on 5 apps, then rolled the same feature to 9 more WITHOUT the fix and turned their development red — PRs into development skip E2E, so nothing warned me.
- [[a-guard-must-be-checked-in-the-positive-direction]]: getCurrentUser() resolves at module-eval time and returns null in an init script — a session guard built on it suppressed the companion on EVERY page, and only the positive check found it
- [[a-name-match-between-schemas-is-not-a-duplicate]]: Auditing dossiq for duplicated concepts by NAME over-claimed twice; comparing the entity's columns to the schema's properties rejected 8 of 11 clusters
- [[a-rename-must-reach-bare-identifier-keys]]: Quoted-token renaming misses object keys written as bare identifiers — four distinct shapes, all of which fail silently rather than erroring
- [[a-research-agent-without-sources-writes-one-template-for-every-vendor]]: Asked to write competitor features and SWOT 'from their docs', an agent on a token budget wrote 229 features and 81 SWOT rows from general knowledge, one template repeated across vendors; per-vendor verification corrected or deleted most of them.
- [[a-review-check-by-new-comments-misses-unanswered-threads]]: Checking a PR for \"new review comments since X\" misses old unanswered threads and, unpaginated, even new ones; ask GraphQL reviewThreads for unresolved threads whose last comment is not ours.
- [[a-validator-blind-to-a-whole-node-role]]: OR's flow preflight caught only UnexpectedValueException, so every TRIGGER refusal (InvalidArgumentException) was swallowed and returned valid:true.
- [[a-write-tool-that-cannot-read-its-own-output]]: docudesk editDocument reported '5 anchors applied' while writing a .docx its own readDocument returns blockCount 0 for — the file held 5 <w:p> and visible text, so the reader was fine and the WRITER corrupted it; isolated with an untouched control file
- [[an-intelligence-db-competitor-feature-row-is-not-a-citation]]: Intelligence DB competitor_features rows behind the spring 2026 competitor ratings carry no source URL, so a rating resting only on a row id is unverifiable and drops to unknown on re-read
- [[app-icon-white-fill]]: Nextcloud nav-header app.svg must use fill=\"#fff\" — currentColor / dark hex renders as a black silhouette
- [[archiving-a-change-breaks-every-spec-tag-pointing-at-it]]: Archiving an OpenSpec change adds a date prefix to its directory, silently breaking every @spec tag that points at the old path — ~300 dead tags found across three apps
- [[board-groups-claimed-are-not-requirements-drawn]]: All 80 dossiq board groups merged read as done, but an independent read found 89% drawn, 61+ requirements undrawn and 9 of 40 sampled audit items missed (3 Nov 2026); measure requirements against board text before saying done
- [[cancelled-is-not-failed-and-red-bases]]: CANCELLED check-runs are not failures and not passes — counting them as red inflated a backlog 5x; and when every base is red, PR-vs-base is the only sound test
- [[compdiff-exempt-only-collapses-marked-panels]]: compdiff --exempt side-states only removes panels carrying data-compdiff-exempt; read exempted.board in the result JSON and split by unchanged boards before blaming side states for a drop
- [[conduction-brand-hex]]: Canonical Conduction Cobalt = `#21468B` (--c-blue-cobalt, Dutch flag blue). `#4376FC` is the LEGACY color, retired 2026-05-13.
- [[design-system-adoption-silent-failures]]: Five ways adopting a third-party design system fails while the page still renders — vendored @font-face, positional CSS selectors, blanket link colours, fixture-narrow comparisons, and a test pinning the broken shape.
- [[eslint10-ncconfig9-migration]]: eslint 10 + @nextcloud/eslint-config@9 migration — the peer-dep trap that silently unlinted every .vue file, the Node 22.14 floor, and the working recipe
- [[fixing-one-instance-of-a-defect-class]]: Closing #1216 fixed ONE aggregation; the identical placeholder defect sat in 54 more for weeks. Count the class before closing the instance — and when bulk-editing indented files, a shorter-indent pattern is a substring of a longer-indent line.
- [[gate-helper-writes-a-log-not-an-exit-code]]: hydra-gates helpers write findings to the log path in argv[1] and exit 0 — reading stdout or the exit code reports a clean run while findings sit in the file
- [[harness-overhead-is-load-sensitive-inference-is-not]]: The Claude CLI's duration_api_ms was being DISCARDED by hermiq's runner; capturing it showed inference is ~constant (~2.1-2.7s) while local process start + session init swings 7x with machine load — so a slow agent turn is almost never the model
- [[ifs-dollar-double-quote-mangles-every-path]]: IFS=$\"\\t\" is bash LOCALE-TRANSLATION, not a tab — it sets IFS to backslash+t, so every path splits at its first 't', git runs in nonexistent dirs, and 186 worktrees reported 'clean'. My positive control passed because it tested git directly, never the xargs harness that produced the numbers.
- [[intelligence-db-app-tagging-is-wrong-in-both-directions]]: Per-app counts in the intelligence DB (competitor rows by app_slug) do not measure research coverage: noise is tagged in, real competitors are tagged out or under retired slugs (Sep 2026)
- [[measure-the-entrypoint-not-the-chunk]]: ls on one emitted .js reports a fraction of what a page actually loads — read webpack's ENTRYPOINT total; and splitChunks predicates must key on chunk.runtime, not chunk.name, or async chunks escape the exclusion
- [[my-own-merge-guard-read-empty-as-pass]]: An auto-merge guard that classified PRs from a GitHub API read merged a known-failing PR when the API returned empty — the session's own lesson, applied to my own tooling
- [[nl-portal-open-inwoner-and-open-forms-as-reference-portals]]: Reference portals for Dutch resident 'mijn omgeving' design (researched 2026-10-02): NL Portal moved to the github.com/nl-portal/nl-portal monorepo and uses @gemeente-denhaag CSS; 'inwonersportaal' is most likely Maykin's Open Inwoner Platform; Open Formulieren has no resident 'my forms' list
- [[pin-a-competitor-read-to-a-release-the-tree-itself-confirms]]: A brief's version label, GitHub's latest release or a census read on a dev branch can name the wrong tree; confirm the tag with git describe and the version file inside the tree before folding any downgrade
- [[rate-limit-starved-shards-were-looping-not-slow]]: The 641/641/641 crawl was not losing its PAGE — refused shards never started; the COMPLETED ones repeated every run and ate the budget
- [[reading-a-capability-from-code-over-credits-in-predictable-ways]]: Rating our own capability column from code over-credits and under-credits in known ways (declarations, stale docblocks, headless cross-app DI, request-only specs, computed-but-undisplayed); checks for every reader brief
- [[schemaorg-marker-convention]]: Which schema.org marker OpenRegister's resolver actually reads (x-schema-org), and the fleet-wide adoption state + cheap-win pass
- [[spectr-appdetail-competitive-widgets]]: Spectr AppDetail — competing-products/features/market widgets; the competitive model already exists in intelligence-db under different names
- [[spectr-classifier-erp-inkoop-overmatch-phantom-tam]]: Spectr classify_tenders_fast.py substring keyword bug: bare 'erp'/'aanbesteding' mis-filed ~7,600 tenders → €9.4B PHANTOM TAM on shillinq; fixed + demand must be category-gated
- [[spectr-doc-pipeline-null-format-blocks-parsing]]: Spectr doc pipeline: extensionless TenderNed downloads leave file_format NULL → parse_all_docs silently skips them (14k docs); half the 'backlog' was phantom rows with no file on disk
- [[spectr-market-sizing-append-only-tam-inflation]]: market_sizing_estimates is APPEND-ONLY (row per app per run) — SUM(tam_eur) sums history and inflates TAM ~68%, unevenly, distorting the ranking. Consume DISTINCT ON latest.
- [[spectr-storage-and-hermiq-research-logged]]: Log research to the specter intelligence POSTGRES (intelligence-db:5433), NOT the NC spectr app register 2444 — plus counting gotchas that burned me twice
- [[ted-carries-winner-names-spectr-never-syncs-them]]: TED's organisation-name-tenderer holds the actual award winner and spectr never syncs it — tenders.winner is 97% empty for NL, making every 'who won' question unanswerable from the DB alone; plus a 2x value-doubling bug on 354 rows
- [[tender-relevance-scores-and-categories-miss-product-demand]]: tender_app_relevance scores and tender category tags are unreliable for finding a product's demand tenders; search tender names and requirement text by word-boundary keyword instead
- [[tenderned-has-no-values-use-ted-crossref]]: TenderNed's API exposes NO contract value anywhere — recover Dutch values via the pbNummerTed → TED cross-reference (and notice PDFs for national-only); incl. €12 TRILLION placeholder trap
- [[the-editor-wrote-a-dialect-the-engine-could-not-read]]: nc-vue's flow editor stored edges as {source,target}; the engine reads only {from,to}. Drawn, saved, and invisible to the runtime.
- [[two-agents-fixing-one-lint-error-doubles-the-prose]]: Two agents fixed the same phpcs WrongStyle errors concurrently; both merged cleanly and six docblocks ended up explaining themselves twice — git cannot detect a semantic duplicate
- [[vendor-sites-block-scripted-reads-so-use-their-public-apis-repos-or-archive-copies]]: Many competitor and docs sites refuse curl or WebFetch from the dev box or rate-limit bursts; known per-site workarounds (public APIs, docs repos, llms.txt, archive copies) as of Sep 2026
- [[sync-endpoints-db]]: Sync / flow · public endpoints · DB + instance health

<!-- MEMBERS:END -->
