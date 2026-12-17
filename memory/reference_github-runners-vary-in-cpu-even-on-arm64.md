---
name: github-runners-vary-in-cpu-even-on-arm64
description: GitHub-hosted runners land on different CPUs (x64 up to 2x apart; arm64 is Neoverse-N2 or V3); a benchmark must pin the CPU with a guard and retry
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-stale-world
  originSessionId: af57e5ac-870e-460f-a715-974138d78eb9
  modified: 2026-12-11T09:54:23.774Z
  visibility: public
---

GitHub-hosted runners don't give you a fixed CPU, so a benchmark run on them is not reproducible unless you guard for it.

- **x64 runners:** on 10 Dec 2026, one day of jobs landed on four CPU models (Xeon 6975P-C, Xeon 8573C, EPYC 7763, EPYC 9V74/9V45). The same request differed by up to 2x between them.
- **arm64 runners (`ubuntu-24.04-arm`):** not uniform either, despite the common claim. Jobs land on Neoverse-N2 (Cobalt 100) or on the newer, faster Neoverse-V3. I had assumed they were all one CPU, and a run on 11 Dec proved me wrong.

**What the Common Ground Checker benchmark does (Ruben, 11 Dec):**
- Measuring jobs run on arm64.
- The job fails at once if `lscpu` does not name `EXPECTED_CPU_MODEL` (Neoverse-N2).
- The `benchmark-retry.yml` workflow (a `workflow_run` trigger) reruns the failed jobs, at most 3 times, if every failure was that CPU check.
- On top of that, the Maykin reference components (Open Klant, Open Zaak) run in the same job as the component being measured, so the ratio between them is always fair.

**How to apply:** for any timing comparison on hosted CI, record the CPU and guard against a mismatch. Never compare milliseconds across runs without that. See [[commonground-checker-fork]].
