---
name: read-uncovered-lines-from-the-ci-artifact
description: Download CI's clover.xml to find uncovered lines and to disprove a coverage guard's claim — both paid off in one session
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-coverage-and-tests
  visibility: public
---

`gh api repos/<o>/<r>/actions/artifacts/<id>/zip > cov.zip` → `clover.xml`, then
parse `<file>`/`<line type="stmt" count="0">`. Two distinct wins, same artifact:

**1. It finds the branch nobody tested.** A contiguous block of 12 unexecuted
statements in `ObjectEntity::lock()` was the already-locked path — extend vs
refuse, i.e. the half a lock exists for. Writing that test found
[[named-args-to-magic-setters-are-no-ops]].

**2. It disproves a guard.** openregister's coverage ratchet failed a PR with
"This change adds 276 statements. Adding code without tests drops coverage."
The artifact showed `lib/Contract/` **absent from the report entirely** (an
interface has no executable body → 0 statements) and the touched files
accounting for ~4. The guard's merge-base leg measured **16,395 tests /
144,872 statements** where `development`'s own run of the SAME commit measured
**16,449 / 145,144** — 54 tests and 272 statements short. Its base command ends
in `|| true` and is validated only by `test -s`, so a base run that loaded fewer
test files still becomes the floor. → .github#464.

🔑 **A guard's prose is a conclusion it has not verified.** "This change adds N
statements" was wrong by two orders of magnitude.
🔑 Compare the base leg against the base branch's OWN CI run of the same commit.
