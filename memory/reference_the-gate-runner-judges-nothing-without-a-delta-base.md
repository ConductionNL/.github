---
name: the-gate-runner-judges-nothing-without-a-delta-base
description: Running run-hydra-gates.sh locally without BASE_REF makes every diff-scoped gate report NOT APPLICABLE — which reads like green but measured nothing.
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-27T17:24:02.269Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Running the fleet gate runner locally to substitute for a CI run stuck behind a
saturated queue:

    bash .github/hydra-gates/scripts/run-hydra-gates.sh
    → ALL 67 APPLICABLE GATES GREEN

That looked like a pass. It was not. **gate-98 (repair-step-registration) had
reported NOT APPLICABLE** — "no delta base was resolved, so there is no changed
file set to read and no repair-step registration was inspected" — which is
precisely the gate that mattered for the change under test (a new repair step).
The runner says so in its own output, and says it clearly: *"This gate judges
what a change ADDS; with no base it has nothing to judge, and saying so is not
the same as passing."*

Re-run with an explicit base:

    HYDRA_GATE_BASE_REF=origin/development BASE_REF=origin/development \
      bash .../run-hydra-gates.sh

and two real findings appeared: **gate-98 PASS** (the registration was fine) and
**gate-16 spec-coverage FAIL — 8 changed methods missing `@spec`**, which CI
would have failed on. Found before pushing only because the base was supplied.

🔑 Read the COVERAGE line, not the verdict: `COVERAGE: 70 of 78 declared gates
reported a result (8 not applicable …; 70 of 70 applicable gates ran)`. The
denominator moves with the base.

🔑 `gate-4 composer-audit` fails locally with a packagist curl timeout, and with
`COMPOSER_DISABLE_NETWORK=1` fails as "Network disabled". Both are environment
artefacts, not CVEs — check the log before treating it as a finding.

🔑 gate-70 is diff-scoped to `src/manifest.json`: it fails on `development`
itself but is NOT APPLICABLE to any PR that does not touch the manifest, which
is why fleet PRs pass it while the debt is real.

**How to apply:** when running the gates locally, always pass the base. Then
count what actually ran, and treat NOT APPLICABLE on a gate relevant to your
change as "unmeasured", never as "clean".

Related: [[a-diff-scoped-gate-passes-by-not-looking]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## The second way to get no delta base: uncommitted work

Passing `HYDRA_GATE_BASE_REF=origin/development` is not enough if the change is
still UNCOMMITTED. The branch tip then IS `origin/development`, and the runner
says so:

    Delta base: UNUSABLE — 'origin/development' was named but it is the SAME
    COMMIT as HEAD, so the diff would be empty by construction.

Every full-tree gate still runs and passes, so the summary line reads
`ALL 68 APPLICABLE GATES GREEN` — while every diff-scoped gate quietly reported
NOT APPLICABLE. I published that as "all gates green" on three shillinq PRs
before CI found `gate-99 demo-data-coverage` on one of them and exposed it.

🔑 **COMMIT FIRST, THEN RUN THE GATES.** And read the `Delta base:` line, not
just the verdict — it names the base and the changed-file count, or says
UNUSABLE and why.

⚠️ `BASE_REF` is NOT the variable the runner reads; it is `HYDRA_GATE_BASE_REF`.
Setting only `BASE_REF` looks like it worked and measures nothing.
