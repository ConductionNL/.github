---
name: verify-a-fix-against-the-shared-container-without-touching-it
description: "Serve your own built chunks to your Playwright browser with page.route, so a fix can be proven at runtime without writing into a shared checkout another session owns"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-09-01T17:29:39.373Z
  hub: dev-environment
  visibility: public
---

The dev container bind-mounts app source from the shared workspace checkouts,
which other sessions have on their own branches with uncommitted work. Copying
a build in to test it risks clobbering them ([[a-parallel-session-orphaned-my-commit-in-a-shared-checkout]]),
and their branch may differ enough that your bundle visibly changes the app for
them.

**Intercept the bundle instead.** Only your browser sees it:

```ts
test.beforeEach(async ({ page }) => {
  await page.route('**/custom_apps/<app>/js/*.js', async (route) => {
    const name = new URL(route.request().url()).pathname.split('/').pop() as string
    const local = path.join(__dirname, '../../js', name)   // depth varies per spec dir
    if (fs.existsSync(local)) {
      await route.fulfill({ status: 200, contentType: 'application/javascript',
                            body: fs.readFileSync(local) })
      return
    }
    await route.continue()                                  // chunk names differ; fall through
  })
})
```

Used on 2026-09-01 to prove three pipelinq fixes: run the spec WITH the override
(passes on your build) and WITHOUT it (fails on the deployed one). That
before/after pair is stronger evidence than a green run alone — see
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

**Rebuild first.** `npm run build` during global-setup runs BEFORE your source
edit if you edited after the last run; grep the built chunk for the changed
symbol before trusting the result.

**PHP cannot be done this way** — it runs server-side. For a server change,
copy the files in, restart the container (the route cache is APCu-backed, so
`occ app:disable/enable` is not enough), probe, then restore with
`git checkout -- <paths>` and confirm `git status --porcelain` is empty and the
branch is unchanged. Back up any gitignored build output first and diff its
checksum after restoring.

⚠️ **The shared container drops into maintenance mode intermittently.** It fails
global-setup at `input[name="user"]` and reads exactly like a stale selector or
a routing break — three false failures in one session. Check
`status.php` for `"maintenance":true`, clear with `occ maintenance:mode --off`,
and wait for THREE consecutive healthy reads before believing any result; a
single read caught the flap mid-flight and reported healthy while the next call
said otherwise. Related: [[a-pending-app-upgrade-fails-e2e-at-the-login-selector]].
