---
name: the-docusaurus-dev-server-serves-a-cached-static-file
description: "Editing a preset file under node_modules and restarting docusaurus start still served the OLD static asset from node_modules/.cache, so a correct fix read as not applied"
metadata:
  node_type: memory
  type: reference
  originSessionId: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752
  modified: 2026-09-19T05:40:11.196Z
  hub: dev-environment
  visibility: public
---

Testing a `@conduction/docusaurus-preset` change against conduction.nl means
copying the changed file into
`conduction-website/node_modules/@conduction/docusaurus-preset/` and restarting
`docusaurus start`. On 2026-09-19 that was not enough.

`static/lib/canal-footer.css` picked up its edit. `static/lib/platform-diagram.css`,
**in the same directory, synced by the same `cp`, with an mtime older than the
server start**, kept serving the previous bytes. `curl` (not the browser, so not a
browser cache) returned exactly the source file minus the appended block, and its
md5 matched a stale copy in `build/`.

I twice concluded my CSS was wrong and went looking for a specificity problem
that did not exist.

🔑 **`node_modules/.cache` (160 MB here) survives a restart and can serve a stale
static asset.** `rm -rf node_modules/.cache .docusaurus` and restart. Deleting
`build/` alone did not do it.

🔑 **Diff what the SERVER returns against the file on disk before debugging the
CSS**: `diff <(cat node_modules/.../file.css) <(curl -s localhost:PORT/lib/file.css)`.
One command separates "my rule is wrong" from "my rule never arrived".

🔑 **The dev server does not watch `node_modules` at all**, so an edit there needs
a restart even in the normal case; only the site's own `src/` hot-reloads. Batch
preset edits and restart once, rather than editing and expecting a reload.

## The same day, the same shape: Playwright tested a different site entirely

`playwright.config.js` had `const PORT = 4173` and
`reuseExistingServer: !process.env.CI`. A `docusaurus serve` from an unrelated
project (`~/memcap-work/franken-site/`) was already on 4173. Playwright took it,
and **20 tests failed with confident, specific, plausible messages** naming the
exact controls the fix had just repaired. The failures were real; they were about
somebody else's site.

🔑 **`reuseExistingServer` cannot tell your server from anyone else's.** A port is
not an identity.

🔑 **Before believing a suite, prove the server is serving YOUR build:** curl the
served page for a string only the new build has (`aria-controls="navbar-drawer"`),
and compare the hashed asset name against `build/assets/`. Ours served
`styles.7bd8b0b3.css` while the build on disk was `styles.891e0b46.css`.

🔑 **Do not kill the squatting process**, it may be another session's. Move
yourself: make the port an env var (`E2E_PORT`) and run on a free one.

## And once more: a wait keyed on the wrong element

`canal-footer.css` is injected lazily, so `networkidle` is reached while the
footer is still unstyled: every link 19px tall, the social row 390px wide, and
the game-over panel VISIBLE because its `display: none` lives in that
stylesheet. Twelve phantom target-size findings, including a "Play again"
button that is never on screen in practice.

The first fix was wrong in an instructive way. It waited for
`link[href*=canal-footer]`, and returned `true` when no link was found, meaning
"this page has no canal footer". But **"the link has not been injected yet"
looks exactly like "this page has no footer"**, so the wait passed instantly on
the very pages it was written for.

🔑 **Key the wait on the thing that is always there (`.canal-footer`), then on
the thing that arrives late (the stylesheet).** Absence of the late thing must
mean KEEP WAITING, never PROCEED.

🔑 **Then confirm the rules took effect, not just parsed:** assert a property
only that stylesheet sets (`.game-over` computing to `display: none`). Parsed is
not applied.

🔑 **Prove a timing fix by repetition.** Three consecutive green runs, not one.

Worth knowing too: the same run's `npm install` modified `package-lock.json` as a
side effect. That is an artefact of the local install, not a change to commit.
And `devices['iPhone 13']` carries `defaultBrowserType: 'webkit'`, so a mobile
project fails on a missing WebKit binary unless the repo installs it; override
`browserName` when the assertions are engine-agnostic.

Related: [[the-shared-checkouts-are-stale-and-tools-read-from-them-lie]], and the wider class in [[hub_ci-lies]].
