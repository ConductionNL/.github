---
name: verify-harness-mixes-branches
description: "My copy-into-the-shared-checkout test harness silently runs ONE branch's controllers against ANOTHER branch's services and tests. It invented a 'semantic merge conflict' that did not exist, and `cp -r` leaves the previous branch's files behind so the next baseline is polluted too."
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-14T15:06:07.676Z
  hub: hub_gates-measurement-errors
  visibility: public
---

🔴🔥🔥🔥 **I verify by copying files into the shared dev checkout and running
PHPUnit in the container. That harness will happily run one branch's
controllers against another branch's services and tests, and say nothing.**

2026-08-14, pipelinq CRM branch. I copied only `lib/Controller/` and
`tests/Unit/Controller/`, so the container ran MY controllers against
**development's** services. Result: `Unknown named parameter
$gekoppeldRequest`.

I diagnosed a **semantic merge conflict** — "the english-vocabulary migration
renamed it, git merged cleanly into a broken state" — and wrote that into a
commit message. Then "corrected" it to a knock-on from a missed constructor.
**Both wrong.** The truth was the reverse: *my branch was AHEAD* on the
migration (`$action`/`$gekoppeldRequest`/`$actorRole`) while development still
had (`$actie`/`$gekoppeldVerzoek`/`$actorRol`).

✅ **`cp -r lib/. tests/.` — copy the trees WHOLE.** 21 failures → 0 with no
production change.

⚠️ **`cp -r` only overwrites; it does NOT delete.** Files from a previous
branch's copy survive and pollute the next baseline — a "2200-test baseline"
read 2210 because leftovers were still there. Restore with
`git checkout -- lib/ tests/` **and** remove the untracked leftovers **by
name** (`git clean -fd` is blocked by the fleet guard, correctly — shared
checkout).

⚠️ **The shared checkouts sit on feature branches and drift.** portaliq was
**82 behind**, shillinq 69, openconnector 24, decidesk 22. Copying a
development-based worktree file into a feature-branch checkout produced 71
errors from an upstream constructor change — a mismatch, not a defect. It
failed LOUDLY there; on four other apps the same technique passed, which is
luck, not method. **Check `git rev-list --count HEAD..origin/development`
before trusting any copy-based run.**

🔑 **A count that differs from the checkout's is branch content, not a
regression** — read *zero failures*, not the total.
