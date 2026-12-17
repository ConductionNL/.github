---
name: ncvue-vue3-lineage-and-new-component-gates
description: "nc-vue's vue3 line is branch feat/vue-3 (NOT a vue3 branch, NOT beta) — plus the four gates a NEW Cn* component must clear before CI goes green"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-03T11:47:22.456Z
  hub: evergreen-refs
  visibility: public
---

> ⚠️ **SUPERSEDED 2026-08-15 for the branch half.** `feat/vue-3` no longer
> exists on the remote — `git ls-remote --heads` finds zero. The vue3 branches
> were folded (`chore/fold-vue3-branches`, `chore/sync-vue3-645`) and
> `development` is now the active line, last commit 2026-08-14. Base PRs on
> `development`. The GATES half below still holds.

**The `vue3` line WAS the branch `feat/vue-3`.** There is no `vue3` branch on either
remote. `.releaserc.json` maps `feat/vue-3` → `{channel: 'vue3', prerelease: 'vue3'}`,
and it IS in the release workflow's `push` trigger, so the
[[semrel-green-release-publishes-nothing]] trap does not apply there.

🔑🔥 **Two lineages, and building on the wrong one produces a component no app ever
receives.** `main` = 0.1.0-beta.10, `development` = 1.0.0-beta.217,
`beta` = 1.0.0-beta.219 — while consumers pin the **2.x vue3** line (launchpad on
`2.1.0-vue3.16`). `package.json` on `feat/vue-3` reads `2.0.5`; semantic-release
owns the real version, so a lagging package.json is normal and NOT the signal.
The signal is `npm view @conduction/nextcloud-vue dist-tags`.

**Four gates a NEW `Cn*` component must clear** (each one failed for me first):

1. **`scripts/check-docs.js`** — every public named export needs
   `docs/components/<kebab-name>.md`, hand-written.
2. **`docs/components/_generated/<Name>.md`** — CI gate G1 runs
   `cd docusaurus && npm run prebuild:docs` and fails on any diff. Regenerate and
   commit. (A pre-commit hook does it when docusaurus deps are installed.)
3. **`scripts/check-jsdoc.js`** — a NEW component **MUST score 100%**.
   🔑🔥 An `@event` block placed above `emits: [...]` scores ZERO — vue-docgen-api
   binds `@event` to the **`$emit` CALL SITE**. Put the doc block directly above
   each `this.$emit(...)`, as `CnFolderSidebar` does.
4. **eslint** — `jsdoc/require-param` applies to test helpers too.

⚠️ Import conventions, all three of which I guessed wrong: `translate as t` from
`@nextcloud/l10n`; **named** imports from `@nextcloud/vue` (not
`@nextcloud/vue/components/X`); and `prefixUrl` from `utils/headers.js` — it is NOT
re-exported by the `utils/index.js` barrel (only `buildHeaders`/`buildQueryString`
are). **Always route fetches through `buildHeaders()`** — it carries the CSRF
token, without which every write is rejected.

⚠️ `npm install` in this repo (and in `docusaurus/`) **rewrites the lockfile
destructively** — it stripped 1416 lines in launchpad and 82 in docusaurus. Use
`npm ci`, and read `git status` before `git add -A`.

⚠️ Name collisions are real: `CnSharesTab` already exists in
`src/integrations/builtin/shares/` for the FILE-share integration leaf. Object
*access* is a different feature → `CnObjectAccessTab` (shipped 2.1.0-vue3.18).

Related: [[ncvue-published-dist-vue-runtime-bug]],
[[ncvue-semrel-publish-and-manual-fallback]].
