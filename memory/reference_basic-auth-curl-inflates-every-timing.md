---
name: basic-auth-curl-inflates-every-timing
description: "curl with Basic auth makes Nextcloud bcrypt-verify the password on EVERY request — ~690ms a browser never pays. It inflated an app-bootstrap measurement 6x and produced a fabricated 'framework floor'."
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-16T20:37:19.506Z
  hub: hub_ci-probe-design
  visibility: public
---

🔴🔥🔥🔥 **`curl -H "Authorization: Basic ..."` MEASURES NEXTCLOUD'S PASSWORD
HASHING, NOT YOUR ENDPOINT.** Every Basic-auth request re-verifies the password
(bcrypt). A browser logs in once and rides a session cookie, so it never pays it.

Measured 2026-08-16, **same endpoint, interleaved, load ~4.7**
(`/apps/openregister/api/objects/hermiq/agent?_limit=5`):

| auth | median |
|---|---|
| Basic auth | **~820 ms** (0.74–1.61) |
| session cookie | **~133 ms** (0.115–0.311) |

**~690 ms of pure instrument overhead, ~6×.**

## What it cost

I reported a **"~790 ms Nextcloud app-bootstrap floor"** and blamed it on 95
enabled apps — with a control that seemed airtight: Nextcloud's OWN core OCS
endpoint was "just as slow", so it looked like framework cost rather than app
cost. **The control was contaminated too, because I authenticated it the same
way.** A shared artefact hides in every arm of a comparison; the arms agreeing
proves only that they share the bug.

The user disproved it with a DevTools screenshot: real page requests were
305–405 ms, and `/api/objects/hermiq/agent` came back in **371 ms**.

Re-measured with a session cookie, the truth is unremarkable:

```
status.php (no app framework)   ~49 ms
core OCS capabilities          ~129 ms
openregister objects/agent     ~118 ms
openregister registers         ~114 ms
hermiq chat/health             ~110 ms
```

App-framework bootstrap is **~65 ms**, not 740. **hermiq has NO bootstrap
penalty** — it is level with OpenRegister and with Nextcloud core.

## Getting a browser-equivalent session in curl

```bash
TOKEN=$(curl -s -c cj.txt http://host/login | grep -oP 'data-requesttoken="\K[^"]+' | head -1)
curl -s -b cj.txt -c cj.txt -X POST http://host/login \
  --data-urlencode user=admin --data-urlencode password=admin \
  --data-urlencode "requesttoken=$TOKEN"          # -> 303
# then, per request:
curl -b cj.txt -H "requesttoken: $TOKEN" -H 'OCS-APIRequest: true' <url>
```

Re-read the requesttoken from a page fetched WITH the cookie jar — the login-page
token is bound to the pre-login session.

## The general rule

🔑 **Name what your instrument adds before quoting what it measured.** Basic auth
adds a bcrypt; `docker exec` adds container startup; a cold opcache adds
compilation. Any of them can exceed the thing under test.

🔑 **A control that shares your instrument is not a control.** Only a control that
varies the SUSPECTED ARTEFACT — here, the auth mode on the same endpoint — can
separate instrument from subject.

⚠️ Third measurement artefact in one session, all reported confidently before
being caught: [[measure-the-entrypoint-not-the-chunk]] (one chunk of a
three-chunk entrypoint, 8× low), load contamination from another agent's fleet
sweep (load 73–101 → a 5 s call took 525 s), and this one. **When a number
surprises you, suspect the instrument before the system.**

See [[a-cooldown-of-zero-is-not-a-cooldown]],
[[my-own-merge-guard-read-empty-as-pass]].
