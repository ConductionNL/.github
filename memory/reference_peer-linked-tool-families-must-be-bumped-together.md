---
name: peer-linked-tool-families-must-be-bumped-together
description: "A dependabot PR that bumps ONE member of a peer-linked tool family always fails, and never on the thing it changed — stylelint aborted with exit 78 before linting a file. Bump the family in one PR. Also: vue-router 5 peer-requires VITE, so it is unadoptable on webpack apps."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-20T09:35:21.973Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

Measured 2026-08-20 across the fleet: **16 red dependabot PRs** in one family,
none of them failing on anything they changed.

## The shape

`stylelint`, `@nextcloud/stylelint-config`, `stylelint-config-recommended-scss`
and `stylelint-config-recommended-vue` peer-require each other (`stylelint
>=16`). Bump any ONE and npm cannot resolve the tree, so the package is
**omitted** and the tool dies before doing work:

```
Error: Could not find "stylelint-config-recommended-scss".
##[error]Process completed with exit code 78
```

🔑 **Read the exit code before assuming a lint failure.** Exit 78 is a
configuration abort — zero files were linted. A "stylelint failed" PR that
never ran stylelint is a dependency-resolution bug, not CSS debt.

✅ **One PR bumps the whole family**, and declare peers the old tree only
*hoisted*: `stylelint-config-html` is a peer of `recommended-vue@2` that
nothing declared.

⚠️ **`npm install --save-dev` writes package.json BEFORE resolving.** Every
failed attempt leaves package.json ahead of package-lock.json, and the next
attempt fails differently on the drift it just created. Reset **both** files
between attempts or the errors become fiction.

⚠️ **A transitive pin will not move in place.** The lock pinned `stylelint-scss
5.3.2` (peer `stylelint ^14||^15`) and every incremental install ERESOLVE'd
against it. Only deleting `package-lock.json` and regenerating worked. Check
the blast radius afterwards — here 14 packages crossed a major and **all 14
were inside stylelint's own subtree**, which is what the upgrade is. Verify
that; do not assume it.

## Not every major is adoptable

**`vue-router@5` peer-requires `vite ^7||^8`.** These are webpack apps
(`@nextcloud/webpack-vue-config`), so npm omits vue-router entirely and the
build fails with `Can't resolve 'vue-router'` — including inside every
`@nextcloud/vue` chunk that imports it. Closed 4 PRs; the fix is a dependabot
ignore, not a migration.

🔑 **`npm view <pkg> peerDependencies` before spending an hour on the build
log.** It answers "can this land at all" in one call.

## Sibling findings

- **phpcs exit code is a BITMASK** — `1` errors `| 2` fixable = **3**. Exit 3
  is NOT "warnings". Chasing 222 warnings wasted time; the real cause was 2
  errors from ONE malformed comment. The shared ruleset already set
  `ignore_warnings_on_exit`.
- **phpstan 2** fails fleet-wide on two migration classes, not defects:
  `treatPhpDocTypesAsCertain` (2.x narrows types declared only in a docblock)
  and `@SuppressWarnings` (PHPMD's tag, which 2.x parses as its own). decidesk
  60 → 22 errors from those two settings. Fix belongs in the shared
  `hydra-gates/quality-config/phpstan-base.neon`, and **must be verified on
  BOTH majors** — 17 of 18 apps still run 1.12.33.

Related: [[ci-pinned-a-dependency-the-app-is-not-built-on]] ·
[[npm10-cannot-ci-an-npm11-lock-and-setup-node-ships-npm10]] ·
[[stale-node-modules-green-build-broken-app]] ·
[[pr-merge-gate-reads-stale-and-uncomputed-state]]
