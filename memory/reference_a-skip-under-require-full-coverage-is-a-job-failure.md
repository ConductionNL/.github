---
name: a-skip-under-require-full-coverage-is-a-job-failure
description: A hydra gate that SKIPS for wiring reasons fails the job outright when require-full-coverage is set, so a narrow input path turns a new gate into a red build
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

A gate that reports `SKIPPED (wiring)` is not neutral. Under
`hydra-gates-require-full-coverage` the runner treats "a gate whose SUBJECT
MATTER EXISTS did not report" as a FAILURE, and prints
`ALL GATES PASSED — EXCEPT GATES <n>, WHICH DID NOT RUN`. NOT APPLICABLE is
excluded from that verdict; wiring and structural skips are not.

**Why:** gate 109 (`seed-required-slugs`) shipped 2026-09-05 reading descriptors
only from `lib/Settings`, which is a CONVENTION not a rule. zaakafhandelapp keeps
its whole register at `tests/e2e/ci-register.json`, so the gate skipped and
zaakafhandelapp#633 went red on nothing else at all, the same day the gate
landed.

**How to apply:** when writing a gate, discover its input by SHAPE, not by path
or filename (`components.schemas` as an object, not `*register*.json`), and
before merging run it across every app in `apps-extra` checking for rc!=0 —
including skips, not just findings. A fleet sweep that only counts FINDINGS will
report a gate that reads nothing as clean.

Related: [[the-seed-required-schema-list-is-a-slug-renames-ninth-hiding-place]],
[[a-gate-run-from-the-wrong-cwd-or-a-stripped-tree-answers-confidently-and-wrongly]],
[[a-wrong-measurement-is-worse-than-a-short-exemption-list]].
