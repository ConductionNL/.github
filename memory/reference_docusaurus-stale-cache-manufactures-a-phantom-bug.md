---
name: docusaurus-stale-cache-manufactures-a-phantom-bug
description: Editing a package under node_modules and rebuilding Docusaurus silently ships the OLD code unless node_modules/.cache is cleared too — the stale build looks exactly like a bug in the new code
metadata:
  node_type: memory
  type: reference
  originSessionId: 3013ccf0-4be7-4736-be12-48a4ca04d622
  modified: 2026-08-05T17:59:15.207Z
  hub: hub_build-deps-e2e
  visibility: public
---

Editing files under `node_modules/` to test a library change and running
`npx docusaurus build` can rebuild **green while shipping the previous
code**. `rm -rf .docusaurus` is NOT enough: webpack's persistent cache in
`node_modules/.cache` also has to go.

```bash
rm -rf .docusaurus node_modules/.cache && npx docusaurus build
```

**Why it is dangerous rather than merely annoying.** The stale build is
indistinguishable from a real defect in the new code, and it invents a
plausible false story. Testing a ported terminal shell in the cookie
banner, typing `ls` closed the banner and saved consent. That is exactly
what a keybinding bug would look like, and I nearly started fixing one.
The truth was that the OLD component was still in the bundle, where `s`
was the save accelerator and `l` did nothing. Hit twice in one session:
the second time only `.docusaurus` was cleared, and the CSS regressed the
same way while the JS was current.

🔑🔥 **Prove the new code is in the artifact before believing anything the
browser tells you.** Grep the build output for a string that can only
exist in the new version:

```bash
grep -rl "CONDUCTION SPACE INVADERS" build/assets/js/ | wc -l   # 0 = stale build
```

A changed CSS filename hash (`styles.b1c31f2d.css` → `styles.aa2bfdb2.css`)
is the same evidence for stylesheets. An unchanged hash after a real CSS
edit means the edit is not in there.

The same grep is the way to prove a *vendored* copy is what ships: restore
the package's own copy to the published version, rebuild, and if the
string is still present it can only have come from the local file.

Related: [[api-green-is-not-ui-green]] — `docker cp`-ing JS into
Nextcloud does not bust its `?v=` either, so the browser runs the pre-fix
bundle. Same shape of lie, different cache.
