---
name: our-sig-estimator-is-optimistic-calibrate-on-their-snapshot
description: "Our openregister maintainability estimator (check_sig_maintainability.py) overrates unit size/interfacing/coupling by 0.4-0.65 and entanglement by 1.2-2.8 against SIG's real scan of c14c238; quote calibrated or structural facts, never raw ratings"
metadata:
  node_type: memory
  type: reference
  hub: hub_quality-gates-and-ci-verdicts
  originSessionId: 62e319a7-daf0-4874-a9f5-f2d6ed76fcc0
  modified: 2026-12-12T06:31:19.777Z
  visibility: public
---

Measured 11 Dec 2026 by re-running our tool on SIG's own snapshot c14c238 (SIG scanned 12 Nov): raw vs SIG was duplication 4.98/5.4, unit size 5.05/4.4, complexity 5.27/4.9, interfacing 4.98/4.5, module coupling 5.03/4.4, entanglement 4.17/1.4 (folders) and 2.25/1.1 (functional), maintainability 4.5-4.58/4.2. Offsets live in openregister `tools/sig/rating-calibration.json` (#14834); it is a one-point calibration.

Two more facts from the same day:
- Until #14849 (12 Dec) `sigrid.yaml` said `component_base_dirs: [""]`, so SIG grouped by folders and never read `sigrid.components.yaml`. Now sigrid.yaml carries a generated `components:` block (10 areas + Frontend + CodeRunner) and ComponentDefinitionTest guards it; the cloud lander lists sigrid.yaml as generated.
- The unit properties dropped after 12 Nov because of feature code from the cloud build lanes (long methods, constructors with 8-11 deps), not the modularity refactors. `tools/sig/unit_ratchet.py` (#14834) now blocks any worsening, also in the lander.

**Why:** I told Ruben our tool said 5.4 entanglement and 4.6 overall; calibrated it was ~3.95 overall with unit size and interfacing below 4.4.
**How to apply:** never put a raw estimate in front of Ruben or SIG as an expected rating; give the calibrated column or structural facts (cycles, references against the order, exposed share). See [[sig-maintainability-thresholds-and-baseline-2026-10]], [[sig-component-independence-floor-is-entities-and-interfaces]], [[the-instrument-answers-about-something-adjacent]].

**14 Dec 2026 (Ruben, AskUserQuestion; reconfirmed same day): goal every property ≥5.0, deliberately safely inside the 5-star band (which starts at 4.5); 4.5 is NOT enough.** With constant offsets 5.0 is unreachable (raw 5.65 unit size / 5.63 coupling, above the 5.5 cap) while our tool already meets 43 of 44 five-star checks on 2aedb5954ed, so the COUNTING differs, not the scale. Decisions: (1) fit our own tool to the c14c238 scan, do NOT ask SIG for unit lists (lane `estimator-fit`, writes `research/fitted-units-<sha>.md` on sig-pipeline/state); (2) every NEW unit fleet-wide ≤15 lines, McCabe ≤5, ≤2 params incl. constructors (lane `new-unit-bounds` for gate 122 + unit_ratchet; rule already in WORKER.md and APP-LANE.md); (3) unit lanes U01-U15 keep running. Phase 2 (interfacing: constructors; coupling: thin interfaces on top fan-in classes) is queued only after the fit lands.

**14 Dec 2026: the gap's main cause, from SIG's own unit lists (validation deck 2 Dec, Ruben's SIG folder).** SIG counts FILE-LEVEL code as one unit: `appinfo/routes.php` = one unit of 1290 lines (2698 on main 14 Dec), each `*Interface.php` whole (ObjectServiceInterface 115), a Vue SFC whole (FileConfiguration.vue 261) besides its methods, JS module-level objects (llmOptions.js 230). Lizard only sees functions, so all of that is invisible to our tool. Constructor-promoted params count. Module coupling = fan-in per file weighted by LOC (ObjectEntity 630 lines/fan-in 60 tops it). Scope volume 450,885 LOC (PHP 416,391) vs our 570,751: SIG excluded tools/, scripts/, docker/, l10n js, phpmetrics-deps, tests, generated. Lanes queued: estimator-fit (models this), routes-attribute-routing (NC32 min allows #[ApiRoute]; gates that parse routes.php must learn attributes FIRST or they go dead), thin-kernel-interfaces (122 of 1338 interfaces >15 code lines; never lib/Contract). The deck is "Vertrouwelijk": lane prompts on the PUBLIC state branch carry only our own unit names/LOC, never security findings or cost figures. Security HIGHs F126 (maxLength DDL) and F1 (bulk validate) are already fixed on main.

**16 Dec 2026: fit landed (#16005), plan made.** Fitted rules: unit lines = signature to closing brace; file-level code = one unit; each `??` is a branch; module fan-in = call sites (props + class constants). Residuals on c14c238: size +0.10, complexity +0.04, coupling -0.21, duplication -0.42 (ours pessimistic, safe), interfacing +0.60 STILL OPEN (lane interfacing-fit). Main 6f1d9349 calibrated: dup 5.39, size 4.55, complexity 4.98, interfacing 4.35, coupling 4.54. To 5.0: size ~112k of 209k lines out of the >15 band (diffuse: top 300 units hold only 27k), coupling ~14.7k module lines below fan-in 10 (MagicMapper 6.7k, ObjectService 3.3k, MagicSearchHandler 3.2k, MagicRbacHandler 1.4k, EntityRecognitionHandler 1.1k), complexity ~2.4k. Unit lanes U01-U15 raised 40->25 and told (wave7/UNIT-LANE.md step 4) to pick from research/fitted-units-<sha>.md; new lanes coupling-hub-classes, interfacing-fit. Gate-122 fleet port ConductionNL/.github#1075 open (MERGE PLEASE).
