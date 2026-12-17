---
name: a-check-not-listed-in-frontend-checks-runs-nowhere
description: "hermiq's companion bundle-budget guard was written, committed and never added to `frontend-checks:` in code-quality.yml, so its budget was blown by 33% with every gate green."
metadata:
  node_type: memory
  type: reference
  originSessionId: cca4decf-4691-4f3d-b405-8aa0e0c27b06
  modified: 2026-09-06T09:40:51.693Z
  hub: hub_gates-workflow-wiring
  visibility: public
---

`tests/companion-bundle.spec.js` and its `check:companion-bundle` script existed, were
correct, and **were not in the `frontend-checks:` JSON array** in
`.github/workflows/code-quality.yml`. Nothing ran it. Measured when I finally did:

```
total per page load: 531.1 KB (budget 400.0 KB)   FAIL
eager bundle:        356.4 KB (budget 100.0 KB)   FAIL
```

A check that exists, is red, and runs nowhere is **worse than no check**, because the
file's presence reads as coverage to anyone auditing the repo.

**🔑 GREP `frontend-checks:` AND DIFF IT AGAINST `package.json`'s `check:*` SCRIPTS.**
An unlisted one is invisible. `frontend-checks` defaulting to `[]` also means the shared
workflow emits **no "Frontend Check" job at all** while the run still looks complete.

**Each leg is a fresh checkout + `npm ci` and NOTHING ELSE.** A check that reads built
output must build it in the same script:

```json
"check:bundle-budget": "npm run build && node tests/companion-bundle.spec.js"
```

Listing the bare check would fail on a missing `js/` every run. The shared workflow
documents this ("bundle order-dependent steps into one script").

Same family as [[the-config-you-raised-is-not-the-one-ci-reads]] and the hollow-green
entries in [[hub_ci-lies]]: the instrument was fine, it just was not wired to anything.

Found alongside [[style-loader-inlines-a-stylesheet-into-an-always-loaded-script]], which
is what blew the budget.
