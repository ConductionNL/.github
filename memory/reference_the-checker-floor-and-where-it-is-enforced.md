---
name: the-checker-floor-and-where-it-is-enforced
description: "Every fleet app commits .checker-floor.json (Common Ground checker status per criterion, best seen, plus score); checker_floor.py in .github hydra-gates/scripts/lib compares (exit 0 holds, 1 worse, 2 NORESULT, 3 no floor, 4 improved); enforced by diff-check, fv-merge.py, integrate.sh and the enable-checker-floor job"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---
Built 2026-11-12 on Ruben's order (every app must comply with the Common Ground component checker, and no app may regress). Twin of [[the-maintainability-floor-and-where-it-is-enforced]].

- **Format:** `.checker-floor.json` at the repo root: `commit`, `tool_version` (checker package version + commit), `scoring_digest`, `score` (0 to 100), `criteria` {id: pass|warn|info|fail}. Rank pass > warn > info > fail.
- **Comparator:** ConductionNL/.github `hydra-gates/scripts/lib/checker_floor.py` (.github#933): `record` (keeps the better status of the old floor; `--reset` after a checker/scoring change; refuses an unmeasured criterion), `compare <checkout> --base-ref REF` (floor = file at the merge base combined with the checkout's own; the change may not lower or delete it), `measure`, `--scan FILE`. Exit 0 holds, 1 worse, 2 NO RESULT (scanner missing/crashed, or a floor criterion unmeasured), 3 no floor file, 4 improved (raise with record). `checker_scoring.json` next to it pins the scoring.
- **Scanner:** rubenvdlinde/CommonGroundChecker `scripts/scan-local.ts` (`npm run --silent scan:local -- <checkout>`; fork PR #3 to main). Floors are recorded with branch `scan/local-build` (local preview stack + the CLI). `CHECKER_HOME`, else auto-clone of `CHECKER_REF` into `~/.cache/hydra-gates/checker` + `npm ci`. Needs gitleaks on PATH; lizard comes from `~/.cache/hydra-gates/tools/lizard-1.24.3`.
- **Enforcement:** hydra `scripts/diff-check.py` `checker` row (hydra#784); `~/memcap-work/sig/fleet/tools/fv-merge.py` `checker_check`; openregister state-branch `bin/integrate.sh` `checker_gate` (auto-parks, NORESULT on exit 2); quality.yml `enable-checker-floor` job "Checker floor". Local consumers take checker_floor.py from .github main, or from branch `feat/checker-floor` until #933 merges.

**Traps (cost time 2026-11-12):**
- The fork's DB (`localhost:3918/api/repo-history`) scans the GitHub DEFAULT branch (often main) with an older checker: its statuses disagree with a local scan of development (pipelinq: 8 criteria differed). Record floors with the same CLI the gate runs, never from the DB.
- A scan batch ran from a checker checkout whose branch I then switched: later scans silently used the other build (visible only in `toolVersion`). Scan from a separate, stable clone.

Related: [[the-instrument-answers-about-something-adjacent]]
