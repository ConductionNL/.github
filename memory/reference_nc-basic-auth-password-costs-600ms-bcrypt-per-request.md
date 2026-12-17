---
name: nc-basic-auth-password-costs-600ms-bcrypt-per-request
description: Benchmarking Nextcloud with Basic auth + the ACCOUNT PASSWORD adds ~600ms of bcrypt per request; use an app token or you measure hashing and blame the app
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-29T17:00:04.377Z
  hub: evergreen-refs
  visibility: public
---

Nextcloud **bcrypt-verifies a Basic-auth password on every single request**.
Measured 2026-07-29, same endpoint (`/ocs/v2.php/cloud/capabilities`), same
instance, back to back:

| credential | min | median |
|---|---|---|
| account password (`-u admin:admin`) | 985 ms | **1,058 ms** |
| app token | 335 ms | **456 ms** |

🔑🔥 **~600 ms per request is pure password hashing.** No real client pays it —
browsers carry a session cookie, integrations use app tokens.

Get a token:

```bash
TOKEN=$(docker exec -u www-data -e OC_PASS=<pw> nextcloud \
  php occ user:add-app-password admin --password-from-env \
  | grep -oE '[A-Za-z0-9]{29,}')
curl -u "admin:$TOKEN" ...
```

## Why this matters beyond the number

It cost me most of a session. Chasing object-create latency
([[or-object-create-schema-fanout-and-union-planning]]) I measured an
"instance floor" of 864-1,099 ms, attributed it to Nextcloud booting 92 apps,
and concluded wall-clock <500 ms was **unreachable**. I then, in good faith:

- disabled 8 apps and restored them to derive a ~16 ms/app slope
- verified opcache was healthy (0 OOM/hash restarts, 91 % hit rate)
- verified APCu was adequate (128 entries, 21 MB free)
- stamped the entire request timeline to prove our `register()` was 0 ms
- shipped a real ~140 ms JIT fix found along the way

All genuine work. All answering the wrong question, because **the instrument
was never on trial**. Switching to a token moved the floor from ~950 ms to
~285 ms and the create went from "impossible" to **p95 469-480 ms**.

🔑 **A floor you assume is structural deserves the same attribution discipline
as the code under test.** Before concluding "this is environmental and outside
my control", check how the measurement itself authenticates, connects and
warms up. Same failure family as
[[api-green-is-not-ui-green]]: confident conclusions from an unexamined
harness.

`tests/perf/object-create.sh` (openregister) now warns when `NC_AUTH` looks
like a password, and the spec makes token auth a precondition of the
measurement with its own scenario.

## k6 makes it worse: two logins per iteration (2026-12-09, checker benchmark)

The Common Ground Checker benchmark (k6, Basic auth `admin:admin`) rated
OpenRegister list 5.8 s / search 10.9 s p95 at 10 VUs. OpenRegister's own work
was ~100-150 ms per request. Cause, measured:

- **k6 clears each VU's cookie jar at the start of every iteration**, so the
  first request of each iteration (list) does a full Basic-auth login.
- **Nextcloud invalidates that first Basic-auth session on the next request**
  (`Set-Cookie: nc_session_id=deleted`) and logs in AGAIN, so the second
  request (search) pays ~1.7x. Third and later requests reuse the session.
  Same on core `/ocs/v2.php/cloud/capabilities`, same with the app disabled.
- Same scenario with an **app password** instead: list@10 687 ms, search@10
  590 ms. 🔑 position in the iteration, not the endpoint, decided the cost:
  before optimising an op, check whether it is the 1st or 2nd request of a
  k6 iteration.
