---
name: porting-a-file-between-repos-inherits-the-target-repos-checks
description: A file that passes every check in the repo it was written in can still fail the next repo's, because the fleet's repos do not run the same checks.
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  visibility: public
---

🔴 **THE FLEET'S REPOS DO NOT RUN THE SAME CHECKS, SO A PORTED FILE IS UNVERIFIED UNTIL THE TARGET REPO'S CHECKS RUN.**

2026-09-19: `scripts/check-single-dexie.js` was written in hermiq, linted clean there (`eslint` exit 0), and copied to buildiq with the wording adapted. buildiq's CI failed on `quality / Frontend Check (format)`: buildiq runs `prettier --check "**/*.{js,ts,vue,css,scss}"` as a gating job and the file had never been through prettier. hermiq runs the *same* `format` script, but its job was **already red on 15 inherited files**, so the new file's warning was invisible there: it just became the 16th line of an existing failure.

🔑 **Two separate traps, and the second is the nastier one:**
1. The target repo may run a check the source repo does not. Run the target's own `package.json` scripts, not the ones you remember.
2. An **already-red job cannot tell you that you made it worse.** Red stayed red. The only way to see your contribution was to read WHICH FILES the job named and find yours among the inherited ones. Diff the failing job's *contents*, not its conclusion.

🔑 To prove a merge introduced nothing new, diff the failing job NAMES before and after on the same branch (`gh run view <id> --json jobs -q '.jobs[]|select(.conclusion=="failure")|.name' | sort`, then `comm -13`). For hermiq#912 that set was byte-identical across the merge, 14 both times, which is what "no new red" actually looks like.

⚠️ Reformatting a verified file un-verifies it. After `prettier --write`, the guard's failure paths were re-driven rather than assumed: reformatting a script that decides pass/fail is a behaviour risk until the exit codes are watched again.

Related: [[a-continue-on-error-step-reports-success-while-failing]], [[the-instrument-answers-about-something-adjacent]].
