---
name: a-ci-result-describes-the-sha-it-analysed-not-the-tree
description: "phpstan named AskPersonTaskStore.php:167; the tip no longer had the defect and I called the diagnosis wrong. Three sessions hit this in three shapes in one afternoon: a sha is a question, not an answer."
metadata:
  node_type: memory
  type: reference
  originSessionId: 1a3f67f1-42f8-45cf-8960-2d1bd396599e
  modified: 2026-09-10T14:51:10.579Z
  hub: hub_ci-run-state
  visibility: public
---

**2026-09-10, dossiq.** A dispatched Code Quality run reported one phpstan error:
`Flow/AskPersonTaskStore.php:167`, *"Strict comparison using === between array
and null will always evaluate to false"* (`identical.alwaysFalse`).

A peer described the cause exactly: two consecutive `if ($found === null) {
return null; }` blocks, the second unreachable. I ran `git show
origin/development:lib/Flow/AskPersonTaskStore.php`, saw ONE guard with line 167
being `return $this->asTask(...)`, and told them their diagnosis did not match
reality.

**It matched perfectly. I compared the wrong two things.** The run analysed
`58d8e640`; I read the tip, `d0e21947`, three hours and eleven merges later.
`d06ee47f` (#2363) had removed the duplicate in between.

```bash
git show 58d8e640:lib/Flow/AskPersonTaskStore.php | grep -c 'if ($found === null)'   # 2
git show origin/development:lib/Flow/AskPersonTaskStore.php | grep -c 'if ($found === null)'  # 1
```

🔑 **A CI RESULT DESCRIBES THE COMMIT IT ANALYSED, NOT THE BRANCH AS IT STANDS.**
On a repo where several sessions merge every few minutes, "I checked and it is
not there" is meaningless without saying WHERE. Never report a file's contents
without naming the ref you read it at.

🔑 **WHEN A CI RESULT AND THE CURRENT TREE DISAGREE, THE DISAGREEMENT IS THE
FINDING.** It usually means the defect was fixed in between — which is the
answer, and a much better one than either reading alone. Resolve it by naming
the sha behind each fact BEFORE drawing a conclusion, and count rather than
eyeball (`grep -c`), because two adjacent identical blocks look like one.

⚠️ **THREE SHAPES IN ONE AFTERNOON**, across three sessions, all the same root:

1. **Reading the code** (this one): compared the analysed sha's finding against
   the tip's source.
2. **Attributing the defect**: a peer nearly took the blame for a phpstan error
   because the run's `head_sha` was their merge. The head sha is the tip the run
   analysed, never the commit that introduced the defect. They checked all seven
   of their merges with `git show --stat --name-only` and found zero PHP files.
3. **Reporting a release**: the same peer twice announced a version published on
   the strength of a green Release run that belonged to a different commit. The
   npm dist-tag is the authority; poll the run BY ID, not "the newest run", and
   when tag and run disagree the tag wins.

I hit shape 3 independently the same morning: `2.44.0` published sixteen minutes
BEFORE my fix merged and carried someone else's change, and the version number
matched the one I would have predicted. See
[[a-newer-version-number-is-not-evidence-the-fix-is-in-it]] — unpack
the tarball, never trust the number.

Related: [[a-flap-diagnosis-built-on-a-sha-that-was-never-in-the-run-list]]
is the sibling failure where the sha did not exist at all; here it existed and
was merely stale. Both are [[hub_ci-lies]].
