---
name: security-fix-commit-messages-in-public-repos-must-be-neutral
description: "1 Nov 2026: I told a lane to say in its commit that a fix also closed an existing access hole; the public openregister commit then described the exploit in detail and could not be rewritten without a force-push"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-11-01T23:53:54.723Z
  visibility: public
---

1 Nov 2026, screens programme: an independent review of the new OpenRegister grants endpoint found that a schema with `"public": true` let every reader pass the access-review gate, a hole that also existed in the live `/permissions` endpoint. I briefed the fixing lane to "say in the commit message that this also closes the pre-existing /permissions hole". Commit 1c4bd618 on public branch feat/object-grants-list then spelled out the exposure (which block, which verbs, who got in). It was merged via or-b1 #5329; rewriting it would need a force-push, which is forbidden, so the issue had to be treated as publicly disclosed and Ruben asked to decide on a release.

**Why:** ConductionNL repos are public; commit messages, PR bodies and branch names are visible the moment they are pushed, before any merge or release. A detailed "what was exploitable" message is a disclosure.

**How to apply:**
- In every brief for a security fix, say explicitly: commit messages and PR bodies describe the fix neutrally ("the gate only admits through the verb's own written list"), never the exploit scenario, the affected input, or "closes the hole that let X do Y".
- Keep the exploit description in local files only (lane notes, R20/DECISIONS-FOR-RUBEN.md) and in the report to Ruben.
- Check a security branch's commit messages BEFORE it is pushed if possible, and before merging always.
- Never ask for a force-push to clean it up; tell Ruben it is disclosed and let him decide on a release.
- Related: [[a-denied-command-may-have-run]], [[hub_git-safety]].

**Repeated 2 Nov 2026 by a SPEC lane:** PQ-SPEC wrote a pipelinq openspec change whose proposal, design and PR body said "create() has no privilege check, any signed-in user can …" (pipelinq#3013, commit eca4990). I had added the neutral-wording rule to code-fix briefs only. **How to apply: the rule goes into EVERY brief that may touch access control: spec, review, triage and integration lanes too.** A spec states the intended rule ("every endpoint requires X"), never the current gap. A lane that finds a live gap reports it to the coordinator only.
