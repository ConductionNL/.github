---
name: the-coverage-guard-judges-changed-files-against-a-100-percent-base
description: "dossiq's Guard coverage baseline step measures the code a PR KEEPS or ADDS in the files it touches, against those same files' base coverage. When the base is 100% (28/28 statements), every untested line in the new code fails the build: 83.52% then 93.58% then 96.37% then 99.72% all read FAIL. Download the run's coverage-report artifact and read clover.xml for the uncovered line numbers instead of guessing; three CI rounds were lost guessing"
metadata:
  type: reference
  node_type: memory
  originSessionId: ed8de7fd-8775-4fc4-a96a-4bed77928131
  modified: 2026-09-13T20:43:05.162Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Learned 2026-09-13 on dossiq#2683 (people on the case).

**What the guard measures.** The `Guard coverage baseline` step of the PHPUnit
job runs `scripts/coverage-guard.php coverage/clover.xml --against=<base>`.
It reports two numbers, and only the second one blocks:

    Coverage current:       60.50%  (8303/13723 statements)   <- whole project, advisory
    Surviving code, head:   96.37%  (345/358 statements)      <- the files this PR touches
    Surviving code, base:  100.00%  (28/28 statements)
    FAIL: coverage of the code this change KEEPS or ADDS dropped by 3.63%.

The base is those same files *before* the change. A new service in a new file
has a base of nothing; but the moment the PR also touches a small, fully
covered file, the base becomes 100% and **any** uncovered line in the 330 new
statements fails. There is no tolerance band, on purpose.

**How to find the uncovered lines.** Not by reading the code and guessing
which branch the tests missed: that took three rounds (83.52 → 93.58 → 96.37
→ 99.72, each a full pipeline). The run uploads its clover report:

```bash
rid=$(gh pr view <n> --json statusCheckRollup \
  --jq '.statusCheckRollup[]|select(.name|test("PHPUnit"))|.detailsUrl' \
  | grep -oE 'runs/[0-9]+' | cut -d/ -f2 | head -1)
aid=$(gh api "repos/<owner>/<repo>/actions/runs/$rid/artifacts" \
  --jq '.artifacts[]|select(.name=="coverage-report")|.id')
gh api "repos/<owner>/<repo>/actions/artifacts/$aid/zip" > cov.zip
python3 - <<'PY'
import zipfile, io, xml.etree.ElementTree as ET
z=zipfile.ZipFile('cov.zip'); n=[x for x in z.namelist() if x.endswith('clover.xml')][0]
for f in ET.parse(io.BytesIO(z.read(n))).getroot().iter('file'):
    unc=[l.get('num') for l in f.iter('line') if l.get('count')=='0']
    if unc and 'People' in f.get('name',''): print(f.get('name'), unc)
PY
```

No `unzip` on this box; python's `zipfile` is the way. There is no local
coverage driver either (no xdebug, no pcov), which is also why OpenRegister's
`composer check:strict` exits 1 on "No code coverage driver available" with
every test passing.

**What was uncovered, every time.** The fail-closed branches: a 401 for an
anonymous caller, "OpenRegister is not available", "schema not configured",
an early `return null` for an empty id, an entity answer where the double
returns arrays. They are the paths that matter most in production and the
ones a happy-path test suite never touches.

🔑 **Write the refusal tests with the feature**, not after the guard names
them. And when the guard does name them, read the artifact.

Related: [[a-double-that-adds-a-method-the-real-class-lacks-can-only-pass]],
[[hub_ci-lies]], [[a-debt-ratchet-must-fail-when-the-number-goes-down]].

**The guard measures the merge with development's TIP, not your base (2026-10-03/04, learniq#1647, portaliq#1169):** CI checks out the PR merged into current development, so code development gained after your last merge counts as "added by this change". learniq#1647 failed on 2 uncovered statements in `PlanninqTimetableSource.php` that came from development after the branch's merge; a test-only portaliq PR failed with "adds 126 statements". Merging development into the branch put the comparison back on the right base and the guard went green without new tests. Check the clover report's uncovered lines against `git diff origin/development...HEAD --name-only` before writing tests.

Addendum (c16bbb9a, openregister #4177, 2026-09-29): the PHPUnit job runs on the PR merge ref and again on the merge-base for baseline coverage; errors in the base run look like the PR's own. The ratchet takes BASE_SHA from the earlier base while GitHub may rebuild the merge ref on a newer development tip, so it counted other PRs' files (14 files where the PR changed 3, -0.67%). Fix: merge development again; before blaming your code, compare the scoped file count with your diff.
