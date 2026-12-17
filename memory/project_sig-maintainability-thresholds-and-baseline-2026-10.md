---
name: sig-maintainability-thresholds-and-baseline-2026-10
description: "SIG reviews openregister + Woo apps; its 4-star thresholds are far stricter than our phpmd defaults, and the 2026-10-29 baseline fails unit size, complexity and interfacing in all three apps"
metadata:
  node_type: memory
  type: project
  hub: hub_quality-gates-and-ci-verdicts
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-10-29T09:53:22.659Z
  visibility: public
---

On 2026-10-29 Ruben said the Software Improvement Group (SIG, Sigrid) will assess our components, at least openregister and the Woo components (opencatalogi, integriq/openconnector).

**Threshold source:** the public SIG/TÜV NORD CERT "Guidance for Producers" v17.0 (2025), plus the public docs in github.com/Software-Improvement-Group/sigridci (`docs/reference/quality-model-documents/`). The 2026 model (1 May 2026) drops Volume from the rating and aggregates with a power mean. Open Source Health puts AGPL at "critical", GPL at "medium" and LGPL at "low" licence risk.

4-star limits, per language, as a share of code:
- duplication ≤5.6% (clones of ≥6 lines)
- unit size: units >15/30/60 LOC ≤47.1/23.1/8.3%
- McCabe complexity >5/10/25: ≤20.2/7.3/1.1%
- parameters ≥3/5/7: ≤15.0/3.3/0.9%
- fan-in per module >10/20/50: ≤10.0/5.6/1.9%
- component independence ≥93.7% hidden code
- component entanglement ≤0.077

**Baseline 2026-10-29** (lizard 1.24.3 + jscpd 4.0.5 on origin/development): all three apps fail unit size, complexity and interfacing in PHP. openregister PHP has 17.7% of code in units >60 LOC, 3.9% in units with CC>25 and 12.6% in units with ≥5 parameters. Its duplication is 7.5% of raw lines and about 12.7% of code LOC. Component independence is about 40% in every app, because the components are layers (Service/Db/Controller).

**Why:** hydra's phpmd runs at its defaults (CC 10, methods up to 100 lines, 10 params) with baselines (openregister 484), so a green gate here is not green at SIG.

**How to apply:**
- lizard undercounts PHP parameters; count the unique `$names` in `long_name` instead.
- lizard crashes on openconnector `src/components/LtiPlatformDetails.vue`, so run it per file.
- Agree the component definition (scope file) with SIG before the review.
- The measuring script lived in the session scratchpad (`tools/sig_profile.py`) and is gone. Rebuild it as a hydra gate.

Related: [[quality-tooling]] a private note

**Decision 2026-10-29 (Ruben, AskUserQuestion):** SIG goes before the dossiq focus. Scope: openregister, opencatalogi, integriq, filinq and anonymiq (Python, `ConductionNL/anonymiq`). Start all of: the SIG metric as a hydra gate, a scope proposal for SIG, refactoring the largest methods, npm audit plus `.mailmap`, and any other config files that can lift the score.

**Additions 2026-10-29 (Ruben):**
- SIG talks to us only AFTER the technical audit. There are no prior scope agreements, so the code and repos must score well under SIG's own default scoping.
- Our components are **EUPL-1.2**, not AGPL. That holds for the GitHub licence, info.xml, composer.json, publiccode.yml and the file headers of openregister, opencatalogi, openconnector, filinq and anonymiq.
- anonymiq has GitHub Actions disabled. Ruben wants a CI/CD pipeline for it.
- SIG has priority, but other sessions may use spare agent capacity for finishing dossiq and planninq. Ledger: `~/memcap-work/sig/STATE.md`; brief: `~/sig-lanes/shared/BRIEF.md`.

**L11 component design (2026-10-29, `~/sig-lanes/l11-components/component-design.md`):**
- Moving files alone cannot reach 93.7% independence. The best possible clustering of openregister reaches about 65%, and a functional move makes entanglement worse until the decoupling is done. What does move the score is per-component registrars in Application.php (+8 points) and interfaces in a Kernel component. Reaching 93.7% takes about 400 to 800 interfaces for openregister, but only about 50 for opencatalogi.
- Where `class_alias` shims break: event listeners are matched by `get_class`, so an aliased event silently never fires. Lazy aliases break `instanceof` and `catch`. Container lookups by string build a second instance unless each moved class gets a `registerServiceAlias`. `oc_jobs.class` stores the class name, so moved jobs run twice. Psalm and PHPMD baselines are keyed by file path.

**Gate 122 built 2026-10-29 (lane L1):** `check_sig_maintainability.py` in conduction/hydra-gates (.github#871, nightly wiring #872, skill hydra#759). `ratchet` on a delta base, `report` without one. Traps found while building it: jscpd's weak mode reports clones spanning docblocks with partial edge lines, so count only literally equal code lines; jscpd's pairwise clones UNDERCOUNT SIG-style duplication about 3x (openregister PHP 2.7% vs 8.8% by 6-line windows), so the report uses the line-window definition. filinq tracks a generated `phpmetrics/` d3 bundle that dominates its JS profile. Component root: descend while one dir holds >80% (lib/Service holds 50 to 71% of lib/ in the fleet, so >50% picked the wrong root).

**Refactor trap (2026-10-29):** splitting a long method into 3-argument helpers lowers size and CCN but RAISES interfacing. SIG counts units with ≥3 params (4-star limit ≤15%), and openregister is at 38%. 🔑 Extracted helpers take ≤2 params, with shared state on a context or value object. Report the params≥3 share before and after in every PR.

**Trap (2026-10-29): a whole CI job counted as "inherited red" hides new red inside it.** "Hydra Gates" was already red fleet-wide, so L13's decoupling interfaces in openregister `lib/Contract/` broke gate 67 (openregister-contract-parity, ADR-084: lib/Contract is the PUBLISHED contract and must equal hydra-gates/contracts/) without anyone seeing it. 🔑 Compare failing GATE NUMBERS and failing TEST NAMES, not job names. Internal decoupling interfaces belong in `lib/Kernel/Contracts`, never in openregister `lib/Contract`. Gate 67 also fires wrongly in other apps that have a lib/Contract (L18 is scoping it to openregister).

**State at end of 2026-10-29 (component independence, layer view, SIG limit 93.7%):**
- opencatalogi: 94.7%, merged.
- filinq: 93.90% with the 11-PR stack #1490..#1516.
- integriq: about 88% with the stack up to #2795.
- openregister: about 53% with the open stacks. L13d's Db strategy (`~/sig-lanes/l13d-or/db-strategy.md`) projects about 62-64% after about 10 PRs and 73-75% after about 30. 93.7% would take about 800 interfaces and 100-160 PRs, so it is not reachable before the audit. Entanglement IS reachable: path K (Kernel entity interfaces) plus the mapper interfaces bring the violation degree to 0.069 (limit 0.077).

**phpmd trap (2026-10-29):** the shared `~/.pdepend` cache hid a real CyclomaticComplexity finding in openregister #5081, so the lanes' earlier local "phpmd clean" results were stale. The CI phpmd job counts as inherited red in openregister and filinq, so new phpmd findings also pass unseen in CI. 🔑 Run phpmd with a lane-private HOME. Open follow-up: audit the merged SIG PRs for phpmd findings they introduced (diff the phpmd output of development before and after the SIG merges, per file).

**Gate 119 trap (2026-10-29):** procedure-code's "the change added N" is measured against the committed `.procedure-code-baseline.json`, not against the PR's base. Development itself had drifted to 14 against a baseline of 10, so every PR read "added 1-4" even when it added nothing. 🔑 Run `check_procedure_code.py --ref <ref> --list .` on development AND on the branch, and compare the counts. Decoupling interfaces that take a procedure class's name (`DsoClientInterface`) DO raise the count: name them by what they do (dec 182).

**K-path correction (L13d, 2026-10-29):** Kernel entity interfaces (K1-K3, #5110/#5115/#5116) do NOT lower entanglement on their own; the simulation had also switched ~300 callers. Measured: independence 54.0%, violation degree 0.2337. D1-D3 (mapper interfaces) on top gives about 57%.

**Goal raised 2026-10-29 (Ruben, AskUserQuestion): 5 stars for the 5 SIG apps.** SIG publishes only 4-star limits (5 stars = top 5% of its benchmark), so the yardstick is HALF of each 4-star risk-band limit, e.g. units >60 ≤4.2%, CCN>25 ≤0.55%, params≥3 ≤7.5%, duplication ≤2.8%, independence ≥96.9%, entanglement ≤0.0385. Full list in ~/sig-lanes/shared/BRIEF.md.

**Trap (2026-10-29): moving registrars into lib/AppInfo DESTROYS component independence** (integriq 91.4% -> 40.8%). Each registrar names the implementations it binds, so AppInfo becomes a hub that exposes 332 classes. My +1.2 estimate counted only the registrar files themselves, and Ruben said yes on that wrong number. 🔑 Simulate a move with measure.py before proposing it.

**Trap (2026-10-29): "red on a PR without files of that kind = stale base" is not safe.** openregister #5082 added a JSON golden fixture with empty keys; eslint lints JSON under tests/. I merged it as stale and turned development's eslint red. 🔑 Read the failing FILE in the log before calling a red inherited.

**Correction (2026-10-30, L32): opencatalogi's PHPUnit did NOT skip.** The "skipping" check row was Playwright. CI runs phpunit.xml on a real Nextcloud with OpenRegister installed, so stubs-only local errors (15E/2F) never appear there, and phpunit.xml has failOnWarning=false fleet-wide. The real hole was in the shared workflow: supersession cancels push run N, and run N+1's path filter diffed only its own push, so a docs-only push skipped tests for the cancelled run's code (fix: .github#881). 🔑 Read which job a "skipping" row is before calling a gate dead; and a job counted as "inherited red" (integriq PHPUnit, 8/8 legs) can hide new failures.

**Trap (2026-10-30): a dedupe refactor can switch off a static gate's checks.** filinq #1570 moved each leaf's `new LeafDescriptor(` into a base class; gate 24 (integration parity) reads that statically per file, so its R3/R4 comparisons (35 assertions) silently stopped running, and gate 7 dropped findings when a helper's name looked like a guard. 🔑 Compare the gate's check counts before and after, not just PASS/FAIL; a count that drops in a refactor is a finding.

**ARCH plan for openregister (2026-11-01, `~/sig-lanes/shared/ARCH-PLAN-openregister.md`; Ruben allowed class moves fleet-wide on 1 Nov, one approved plan per app):** a functional move alone gives 49% -> 69% (gate 122 confirmed on a scratch copy), and 14 of those 20 points come from ONE rule: a class that only one other component calls moves to that component (290 classes). The move halves the interfaces needed: about 200 for 93.7% and 400 for 96.9%, against 800 in layers. 🔑 Freezing the fleet-used classes in place to avoid an alias layer costs 7 to 19 points (the residual lib/Service becomes a hub), so the alias layer is what makes the move pay; freezing only `ObjectEntity`, `Schema`, `Register` costs 0.2 points and avoids 550 fleet `instanceof` sites. 🔑 Moves make entanglement worse (cyclic pairs 19 -> 78) until about 100 interfaces are in, so hub interfaces go first, in layers, and no move PR lands without its component's interfaces. Internal interfaces go in `lib/Kernel/Contracts`, never `lib/Contract` (gate 67).

**OR-ARCH move plan (2026-11-04, `~/sig-lanes/or-arch/PLAN.md`, simulated with gate 122's own code via `or-arch/tools/g122sim.py`):** module coupling needs NO move: 20 interfaces on the highest fan-in services/mappers, with EVERY caller (also inside the component) typed against them, give 3.4/1.6/0.85% (5 stars); foreign callers only leaves >50 at 2.1%. Independence: moves + ~260 interfaces for 4 stars (94.5%), ~440 for 5 stars, but gate 122 flattens at 96.8% unless interfaces are thin (only methods foreign callers use) and fleet-unused exceptions move to their only user. Fleet surface: 13,942 refs to 342 moving classes in 21 apps (ObjectService alone 6,110). 🔑 New move traps: `JobScheduleService` keys schedules by `md5(jobClass)` in appconfig, `job_run.job_class` history, `oc_flow_operations.class` for `lib/WorkflowEngine`, `WebhookService` builds event class names from strings (so no event may move), six event classes live outside `lib/Event`, 11 `__DIR__`-relative paths, and hermiq/shillinq tests load openregister files by path. The alias layer (ClassAliasMap, component-move.py, RepointMovedBackgroundJobs) is on development since 1 Nov, still empty.

**Execution traps (OR-ARCH pass A + Search pilot, 2026-11-04, openregister #5502 #5519 #5525):** 🔑 (1) Moving a controller out of lib/Controller BLINDS the hydra gates: gate 5 reported 47 routes "not judged", gates 7/14 stop seeing them, and they still print PASS. Controllers stay in lib/Controller until the gates resolve controllers anywhere under lib/; keeping them there for good costs ~10 points of independence. (2) Retyping callers to an interface breaks every test whose FAKE CONTAINER is keyed by the concrete class (`=== SchemaMapper::class`, `X::class => mock`): 27 failures, null services; goldens that record `container.get` names change too. (3) An interface copied from its class repeats one-param-per-line signatures and imports: gate 122 reads 6-line clones; put signatures on one line and import only what code or type tags use. (4) Gate 122's ratchet counts a MOVED file's pre-existing duplicates as new (no rename detection): 71 findings on the pilot, all inherited. (5) Fleet test stubs DECLARE OpenRegister classes under the old namespace (358 declarations of moving classes in 17 apps, e.g. shillinq tests/stubs/OpenRegister/...): a fleet PR that switches to the new name must move the stub too, or its tests error. (6) The move alone lowers independence until the callers' components move too (pilot: 50.85 -> 49.98%).
