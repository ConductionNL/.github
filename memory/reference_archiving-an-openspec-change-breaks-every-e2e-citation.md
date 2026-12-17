---
name: archiving-an-openspec-change-breaks-every-e2e-citation
description: Archiving an openspec change moves its spec files under openspec/changes/archive/, so every @e2e citation naming the pre-archive path resolves to nothing while still reading as verified
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

dossiq #2057 archived 44 changes on 2026-09-09, moving each
`openspec/changes/<change>/specs/<cap>/spec.md` to
`openspec/changes/archive/<date>-<change>/specs/<cap>/spec.md`. It repointed
nothing. Measured straight after the merge:

```
27 spec paths, across 17 e2e files, in 119 @e2e citations -> file does not exist
```

🔑 **A citation that resolves to nothing reads exactly like a verified one.**
Same family as gate-113 exclusion-evidence and
[[an-exclusion-can-hide-a-feature-that-was-never-built]]: the text asserts
coverage and nothing checks that the target is there.

🔑 **The repair rule, in order.** The archived copy is content-identical, so it
is always a safe target and no anchor can break. But the LIVE requirement after
an archive is the canonical `openspec/specs/<cap>/spec.md`, because archiving
folds the delta into it. So: use canonical when the anchor verifiably exists
there, archive otherwise. Verify the anchor, do not assume it survived, because
the canonical wording can have moved on. In dossiq's case
`#the-five-work-tabs-come-first-in-order` had become
`#the-strip-holds-six-tabs-and-no-more`.

⚠️ **`git merge` will follow the rename and silently apply your edits INTO the
archive.** I had edited three pre-archive spec files on a branch; #2057 landed
underneath; the merge reported no conflict and put my wording in
`openspec/changes/archive/2026-09-09-case-header/`. An archive is a historical
record. Check where your edits landed after any merge that archived anything:

```bash
git diff origin/development --stat | grep archive/    # should be empty
```

🔑 **Separate the fresh breakage from the old.** Four dossiq citations named
`bezwaar-management`, `case-map`, `subsidy-intake` and `workflow-board`.
`git log --all -- <path>` found no commit that ever added them, so those tests
cite a spec that was never written. That is a different problem and needs a
decision, not a repoint. Run `git log --all` before calling anything a
regression.

Related: [[an-exclusion-outlives-the-code-it-cites]] · [[hub_tests-that-cannot-fail]]

## WHY NOTHING CAUGHT IT: gate 46 does not read `@e2e`

The 119 broken citations survived **49 green checks, twice**. The spec-anchor
gate reads `@spec`, not `@e2e`, so an `@e2e` line can name a file that does not
exist and no gate looks. Filed as ConductionNL/.github#726.

🔑 **So `@e2e` citations are unverified by construction. Check them by hand:**

```bash
for p in $(grep -rhoP '@e2e\s+\Kopenspec/\S+' tests/ | sed 's/#.*//' | sort -u); do
  [ -f "$p" ] || echo "MISSING $p"
done
```

⚠️ **An archive can also RENUMBER, not just move.** #2057 renumbered the kanban
delta's scenarios from `DASH-V1-006d/e` to `006f/g` to clear a collision with the
`dashboard` spec. Pointing those citations at the archived copy is valid, because
the archive still holds the old numbers, but the LIVE spec is the better target
and its numbers moved. So verify the anchor at the target you pick, and prefer
the canonical spec's current numbering (dossiq #2123).
