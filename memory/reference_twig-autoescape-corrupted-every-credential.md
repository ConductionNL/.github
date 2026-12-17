---
name: twig-autoescape-corrupted-every-credential
description: "openconnector's CallService rendered header/config values through a Twig Environment with default HTML autoescape — any secret containing & < > \" ' went out corrupted; misread for a full session as an xxllnc server-side Digest requirement"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-15T17:56:49.366Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

2026-08-15. A weekend-long investigation into "openwoo.zaaksysteem.net demands
HTTP Digest, not our API-KEY" turned out to be chasing our own bug. Real xxllnc
sync now returns `200` with real data, same host, same interface ID, same
credential.

## The actual defect

`CallService.php`'s `$this->twig` — the `Environment` used by
`renderValue()`/`renderConfiguration()` for EVERY header/query/body
substitution — was built as `new Environment($loader)`, no options, which
inherits Twig's **default HTML autoescape**. Any resolved secret containing
`&`, `<`, `>`, `"` or `'` left the process HTML-entity-encoded: `&` → `&amp;`.

🔑 **The fix was three lines away the whole time.** `$this->pathTwig`, built
right after in the same constructor, already has `'autoescape' => false` with a
comment explaining exactly why a URL-path renderer must not HTML-escape — the
identical reasoning was simply never applied to the header/config renderer.

## Why the WRONG diagnosis was internally consistent

Real key has one `&`. Every comparison I ran — no auth header, a deliberately
bogus key, "our real key" — sent three DIFFERENT BYTES, but none of the three
was ever the correct key, because the corruption applied unconditionally
upstream of every test. Comparing three broken values and finding them
indistinguishable proves nothing about the receiving server's key handling.

🔑🔥🔥 **AN INSTRUMENT BUILT DOWNSTREAM OF THE BUG CANNOT SEE THE BUG.** I built
careful control pairs, a character-shape prober, a neighbouring-interface-ID
sweep (40–46, 50 — real, and still informative: 44 IS a distinct, provisioned
interface) — every instrument was sound and every one faithfully reported on a
value already corrupted before the instrument ever touched it.

## How it was actually found

Instrumented (temporarily, logged length+md5 only, never the value) every hop:
`getParam()` → `put()` → ciphertext → `decryptRow()` → `resolveInjectable()`.
Every hop through the CREDENTIAL BROKER was byte-identical and correct — the
broker was never the bug, despite a full session spent suspecting it (rotation
endpoint, Redis, APCu, a container restart, read-after-write races — none of it
was real). The value only diverged between `resolveInjectable()` returning it
correctly and Guzzle actually sending it — exactly the span the Twig
`Environment` covers. The math nailed it: an 18-char test value with one `&`
came back as 22 chars, +3 letters, +1 "other" — exactly what `&`→`&amp;`
produces.

⚠️ Chased several dead ends first, each a known trap already in memory but not
applied here in time: read-after-write via a reused Docker container name
(genuinely fixed by using a fresh name + settle time, but was NOT the real bug);
a full `docker restart` to rule out APCu (correct instinct, wrong target);
`memcache.distributed = Redis` searched with no relevant keys found (correct
instinct, wrong target). ⚠️ **Mutation-tested through the bind mount AGAIN** —
`sed -i` inside the container rewrote the HOST checkout a second time this
session (see [[mutation-test-through-a-bind-mount-shipped]]); caught
by `git diff`/`git checkout --` before it shipped.

⚠️ **Pushed to the WRONG local branch for most of a session without noticing.**
`chore/nc-vue-2.3` was checked out (not `development`) while a DIFFERENT, stale
local branch literally named `development` sat untouched at an old SHA.
`git push origin development` doesn't error in this shape — it resolves
"development" as a local ref name and pushes THAT stale branch, reporting
"Everything up-to-date" once it matches remote, while the real work sits
unpushed on the checked-out branch. Caught by `git rev-parse HEAD
origin/development` disagreeing after a push claimed success.
✅ **`git push origin HEAD:development` is unambiguous — use it in any repo with
many stale local branches tracking `origin/development`.**

Related: [[a-running-sync-is-invisible]] ·
[[mutation-test-through-a-bind-mount-shipped]]
