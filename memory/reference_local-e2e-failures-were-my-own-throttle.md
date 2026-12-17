---
name: local-e2e-failures-were-my-own-throttle
description: "Repeated local e2e runs trip Nextcloud's brute-force throttle (429) and the failures read as product debt — reset the throttle for the HOST's IP before believing any local red"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T22:58:41.782Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

Six portal e2e tests failed locally with
`dev-login must be enabled on the target instance (system config debug: true)`.
The message names a CONFIG problem, so I enabled `dev_login_enabled=yes` — and
they still failed. Curling the endpoint directly showed the truth:

```
dev-login HTTP 429   <div class="body-login-container update"><h2>Too many requests</h2>
```

🔴🔥🔥 **My own repeated e2e runs had tripped the brute-force protector.**
`dev-login` carries the tightest anon rate limit of any session endpoint
precisely because it is a password-less mint. Five of eight "pre-existing
failures" were this, and they had already been baselined against
`origin/development` — where they failed for the same reason, which made them
look convincingly like product debt.

🔑 **Before believing any local e2e red, check for 429.** The test's own error
message will describe something else entirely — a missing config, a falsy
token, an unauthenticated caller.

✅ Reset it for the right IP:

```bash
docker exec -u www-data <nc> php occ security:bruteforce:reset <ip>
```

⚠️ **It is keyed to the HOST's address as the container sees it**, not
`127.0.0.1`. Find it — guessing the usual docker gateways reset nothing:

```bash
docker exec <nc> tail -c 30000 /var/www/html/data/nextcloud.log \
  | grep -o '"remoteAddr":"[^"]*"' | sort | uniq -c | sort -rn
```

🔑 **The decisive control**: run the same request from INSIDE the container
(`docker exec <nc> php -r 'curl…localhost…'`). A 200 there and a 429 from the
host proves the endpoint is fine and the throttle is client-scoped.

After the reset: 6 failures → 1, and the survivor was a genuine finding.

Related: [[playwright-skips-are-invisible-passes]] ·
[[verification-instruments-that-truncate]].
