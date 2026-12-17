---
name: npm-run-and-bare-node-give-different-verdicts
description: "The same check script exits 0 via `npm run` and 1 via bare `node`, because npm injects npm_package_* env vars that a probe build reads; the bare run is the one that lies."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5a10ff28-2812-4391-a2ff-66cc26a33b93
  modified: 2026-09-07T18:49:25.872Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Measured on humaniq 2026-09-07, same commit, same machine, seconds apart:

```
npm run check:widget-keys            -> exit 0
node tests/validate-widget-keys.js   -> exit 1
```

`package.json` defines the script as **exactly** `node tests/validate-widget-keys.js`,
so the command is identical. The difference is the environment: `npm run` exports
`npm_package_name`, `npm_package_version` and friends. The script builds a
throwaway probe bundle, and `@nextcloud/webpack-vue-config` reads those to name
its output. Run bare they are `undefined`, so the config throws:

```
Building undefined undefined
TypeError [ERR_INVALID_ARG_TYPE]: The "path" argument must be of type string. Received undefined
[validate-widget-keys] layer 3 check could not complete — treating all pending keys as UNRESOLVED.
```

🔑 **The bare run is the one that lies, and it lies in the alarming direction**:
it reports real widget keys as unresolved. An openspec task had recorded that
failure as a defect ("currently FAILS with two unresolved") and it sat in the
backlog for weeks as work that did not exist.

🔑 **Invoke repo checks through `npm run`.** When a bare invocation disagrees
with the npm one, suspect the environment before the code, and diff
`env | grep npm_` rather than reading the script.

⚠️ Related trap in the same family: this repo's `phpmd` is OOM-killed and calls
it a pass ([[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]]), and eslint prints `0 errors` while exiting 2
([[read-the-exit-code-not-the-summary-line]]). The general rule holds: a checker that cannot reach its subject
must say so, and several here instead invent a verdict.

Related: [[read-the-exit-code-not-the-summary-line]], [[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]], [[a-committed-generated-blob-goes-stale-on-the-branch]].
