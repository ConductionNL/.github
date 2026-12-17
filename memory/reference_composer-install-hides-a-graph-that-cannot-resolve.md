---
name: composer-install-hides-a-graph-that-cannot-resolve
description: "CI runs composer install from the lock and never re-resolves, so an unresolvable composer graph stays green in CI while Dependabot, which does re-resolve, fails silently on every run."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-31T10:15:37.340Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

launchpad's `Dependabot` check was red while every other check was green.
The cause was ours, not Dependabot's:

```
Your requirements could not be resolved to an installable set of packages.
  - edgedesign/phpqa[v1.27.0, ..., v1.27.2] require ext-xsl * ->
    it is missing from your system. Install or enable PHP's xsl extension.
```

🔴 **`composer install` CANNOT CATCH THIS.** It replays the committed
`composer.lock` and never re-resolves, so the pipeline stays green on a graph
that cannot be solved from scratch. **Dependabot re-resolves**, so it fails on
every run — and it fails *before computing any bump*, which means PHP
dependency updates (security ones included) silently stop arriving.

**`config.platform` pins the PHP VERSION but says nothing about EXTENSIONS.**
All 21 fleet apps pin `"php": "8.3"`; none declared `ext-xsl`. The shared
`quality.yml` installs no `xsl` extension anywhere **and never invokes phpqa**,
so nothing on the CI path ever needed it. Fix is one line beside the php pin:

```json
"platform": { "php": "8.3", "ext-xsl": "1" }
```

That makes resolution assume exactly what the committed lockfile already
assumes. Rolled out 2026-08-31 to the **18** apps carrying
`edgedesign/phpqa` (versioniq, zaakafhandelapp and integriq do not).

🔑 **Scope the class by SURVEYING, not sampling.** A 10-app sample said "up to
9 affected"; the full 21-app survey said 18. Sampling a fleet-wide config gap
understates it, and the number was already in a message to the user.

🔑 **Two probes lied on the way, both reading as "fine":**
- A container resolve of openregister died on an unrelated SSH clone of
  `theodo-group/LLPhant` (`Host key verification failed`). My check tested for
  the string `ext-xsl` in the output, found none, and reported **"resolves"** —
  an empty/failed run scored as a pass. Test the EXIT CODE and the byte count,
  not just for the error string you expect.
- `--ignore-platform-reqs` makes the whole failure disappear. A resolve run
  with it proves nothing about a resolver that does not use it.

Do not "fix" this by editing the JSON through `json.dump`: it reformats the
whole file into a noisy diff. Anchor a regex on the `"php"` line and insert one
line. Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[fixing-one-instance-of-a-defect-class]].
