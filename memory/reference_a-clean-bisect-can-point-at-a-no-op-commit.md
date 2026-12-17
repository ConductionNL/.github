---
name: a-clean-bisect-can-point-at-a-no-op-commit
description: "A textbook bisect — green on the parent, red on the child, one commit between — implicated a dependency bump whose JS bundle was byte-identical to the version it replaced; the failure was a flake"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-stale-world
  visibility: public
---

🔴🔥**A PERFECT BISECT IS NOT A CAUSE.** dossiq, 2026-08-29:

- run on `bdfff80e` — `editing a case persists the change` ✓, 140 passed
- run on `d0e021e4` — same test ✘ twice (including the retry), 138 passed
- `compare bdfff80e...d0e021e4` → **exactly one commit**:
  `chore(deps): @conduction/nextcloud-vue 2.24.1 -> 2.24.2`

Every signal said the bump broke saving, and the failure was semantically
perfect for it — the edit was typed and saved, and the object store still held
the old title. I was one step from filing a library regression.

```
2.24.1 sha256 = 9aef16ac364934fb530ce08576e668331182c0ca9a0c21afcdfb6d566fe47e7b
2.24.2 sha256 = 9aef16ac364934fb530ce08576e668331182c0ca9a0c21afcdfb6d566fe47e7b
```

**The dist bundle is BYTE-IDENTICAL.** `diff -rq` over the two packages: four
files, all of them CSS plus `package.json`. There is no JavaScript difference,
so the bump cannot break a save path. A fresh run of the SAME commit then
passed 140/140 — a flake, surviving one retry.

🔑 **Before blaming a version bump, diff the artefact, not the version
number:**

```bash
npm pack "<pkg>@<old>" && npm pack "<pkg>@<new>"   # extract both
sha256sum v<old>/dist/<bundle> v<new>/dist/<bundle>
diff -rq v<old> v<new>
```

Two minutes, and it converts "the only commit in range" into a fact about
whether that commit could possibly do it.

⚠️ **A patch release is often CSS-only, docs-only, or a re-publish.** Its
version number moves; its behaviour does not. "The only thing that changed"
is a statement about the RANGE, never about the DIFF.

⚠️ **Two failures are not two independent observations** when the second is
Playwright's own retry: same worker, same seeded row, same run. It looks like
reproduction and is closer to one event.

Related: [[i-measured-the-wrong-version-three-times]] ·
[[would-the-instrument-say-the-same-thing-if-it-were-broken]] ·
[[a-long-red-suite-trains-you-to-dismiss-real-defects]]
