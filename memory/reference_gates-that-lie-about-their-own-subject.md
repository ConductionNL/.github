---
name: gates-that-lie-about-their-own-subject
description: "Four gate/CI failures whose label named the wrong subject, and the reading that identified each real cause"
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-16T23:44:00.506Z
  hub: hub_ci-probe-design
  visibility: public
---

Four failures measured 2026-08-16/17 where the job's own label named something
other than the actual cause. Each cost real time; each was settled by reading the
artefact rather than the verdict.

**1. `gate-4 composer-audit` is the ONE gate whose verdict changes with the clock
alone.** It reports "CVEs or advisories". scholiq's `development` failed it — and
`composer audit --locked` on the identical lock, with **composer 2.10.2 (CI's own
version, in a container)**, returned clean, **exit 0**. The advisory had been
withdrawn or re-scoped between the run and the check. **A rerun alone turned
scholiq GREEN, with no code change.** Independently confirmed on openconnector:
passed 18:42, failed 20:30, passed again — on a diff with **zero composer files**.
`composer audit` reads a live advisory database, so **pinning the gate package does
not pin the feed**. Local composer 2.7.7 cannot reproduce it (no `--abandoned`
flag); use CI's version.
⚠️ It is also **diff-scoped**: it SKIPS when neither `composer.json` nor
`composer.lock` is in the diff. So it can skip on a PR and run on the push — which
is how a PR shows Hydra Gates green and still lands a RED `development`.

**2. A PHPUnit cell can die in the coverage ratchet, not the suite.** openconnector's
8.3/stable34 cell was red while its own suite was clean (`Tests: 2354`, zero
errors) — the job died in the ratchet's **merge-base leg**, where a repo stub was
incompatible with NC 34's real `LazyFolder`. A same-sha re-run came back 6/6 green.

**3. Coverage-ratchet failures: the DENOMINATOR tells you which kind you have.**
openregister #2523 "dropped 0.02%" — but that was arithmetic, not noise: **129
statements removed, 111 of them covered**, the removed block at **86.05%** against
a project mean of **59.57%**. Deleting better-tested-than-average code lowers the
aggregate; re-running can never clear it. The real cause was a **stale
`scripts/coverage-guard.php`** predating the changed-files flag, so the workflow's
capability probe fell through to whole-project scope. Fix is the canonical
`quality-config/coverage-guard.php` from `.github` (verify byte-identity by md5).
Scoped correctly the same PR *improved* coverage 96.81% → 98.46%.
🔑 **Never buy back a ratchet with filler tests** — it games the guard and leaves a
worse repo. Diagnose whether the denominator moved.

**4. A FREE FLAKE DETECTOR already runs on every `development` commit.** Those
branches get **both** a push run and a PR run of the same sha. openbuild's
`version-rollback` spec: push run **192 passed / 0 failed**, PR run **191 / 1**,
identical code. Any spec disagreeing across that pair is non-deterministic **by
construction** — no reruns, no extra CI spend.

⚠️ **The pair is NOT always available, and the failure mode is dangerous.**
`code-quality.yml`'s `concurrency` group deliberately dedups the two triggers on
feature branches and **CANCELS the push run**. A cancelled run is **no verdict** —
reading it as "the agreeing half" turns the detector into a **false all-clear**.
Precondition: both runs reached a real conclusion on the same sha. Most reliably
available on `development` itself, where the two triggers are not competing —
which is also where you most want it.

🔑 The through-line: **a gate reporting a security finding is not the same as a
security finding existing.** Reproduce with the tool's own version, on the same
artefact, before believing the label.

See [[gh-cli-reports-absence-as-success]],
[[parity-not-green-is-the-merge-gate]],
[[coverage-guard-fails-on-measurement-noise]],
[[cancelled-is-not-failed-and-red-bases]].
