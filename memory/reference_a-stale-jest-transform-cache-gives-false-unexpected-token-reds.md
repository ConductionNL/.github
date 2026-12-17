---
name: a-stale-jest-transform-cache-gives-false-unexpected-token-reds
description: "A lane on 10 Nov 2026 saw jest suites fail with `Unexpected token 'export'` that came from a stale jest transform cache under /tmp, not from the code; a `--no-cache` run cleared them"
metadata:
  node_type: memory
  type: reference
  hub: hub_build-deps-e2e
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-10T05:46:09.351Z
  visibility: public
---

On 10 Nov 2026 the fl-enable lane bumped apps to nextcloud-vue 2.180.0. Several jest suites then failed with `SyntaxError: Unexpected token 'export'`. Part of that red came from jest's transform cache under `/tmp`: shared across clones and runs, it held output transformed for an older dependency tree. A `--no-cache` run turned those suites green.

Real failures of the same shape exist too. openregister `main` fails 5 suites with this error on `vue-material-design-icons`, because the package isn't in `transformIgnorePatterns`. So the error message alone doesn't tell you which kind you have.

**Why:** jest keys its cache on file content and config, but a clone that reuses `/tmp` across dependency bumps can still hit stale entries. That's the same family as a stale `node_modules` ([[a-reused-clone-tests-against-a-stale-node-modules]]).

**How to apply:** before calling an `Unexpected token` failure real or inherited, rerun the failing suite with `--no-cache`, and compare against a clean base run with `--no-cache` too. Call it a transform config problem only if it survives that.
