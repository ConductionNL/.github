---
name: full-focus-dossiq-no-fleet-lanes
description: Ruben (23 Oct) — full focus AND ≥10 agents on dossiq: no lanes for other apps while Dq boards don't match; when stopping lanes, refill to ≥10 dossiq lanes in the same turn
metadata:
  superseded_by: specs-and-boards-fleet-first-then-build
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-23T04:50:54.328Z
  visibility: public
---

23 Oct, mid "all boards match" programme: I had started fleet build lanes (FLEET-OC/BQSQ/PQLRLP/MISC/DATA) for non-dossiq boards because the /goal said "all boards and apps match". Ruben: "im still seeing non dossiq stuff like stackiq comming trough but i want full focus and agents on dossiq". All fleet lanes were stopped; r25 became dossiq-only.

**Why:** dossiq is the board set Ruben watches (/screens DqDashboard); spreading agents over the fleet slows the one he measures.

**How to apply:** while dossiq boards don't match, every lane works on dossiq (or on nc-vue/openregister/thematiq changes a dossiq board needs). Other apps only when Ruben explicitly moves focus. Related: [[build-first-live-check-per-app-later]].

**And keep ≥10 agents running on dossiq.** Same day, after I stopped the fleet lanes I left ~5 agents running; Ruben: "WHY are you running only ONE agent? i have told several times to run at least 10 agents". When a refocus or stop drops lanes, refill to ≥10 *in the same turn* — per-board-group lanes (brief R20/DQ-BOARD-LANE-BRIEF.md) always have work. Check with ListAgents `running` after every stop.

**Focus moved 2026-10-29: SIG preparation goes first.** Ruben chose "SIG gaat voor" for the SIG review of openregister, opencatalogi, integriq, filinq and anonymiq. Lanes on those apps are allowed for SIG work (gate, scope proposal, refactoring the largest methods, npm audit, .mailmap, and config files that improve the score). See [[sig-maintainability-thresholds-and-baseline-2026-10]].

- Earlier instance, 11 Sep 2026: in a dossiq competitor session the work drifted into decidiq fixes from a fleet audit, and decidiq decision questions went to Ruben. Ruben: "Why are we asking decidiq questions in a dossiq competitors analytics session? Is the dossiq competitors analytics done?" decidiq was parked with a handover on decidiq#1277 and dossiq went first. Rule: keep a session's questions and lanes on the programme its goal names. Side findings get filed, not pursued.
