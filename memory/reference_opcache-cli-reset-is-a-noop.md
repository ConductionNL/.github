---
name: opcache-cli-reset-is-a-noop
description: "docker exec php -r 'opcache_reset()' is a complete no-op for the web SAPI on :8080 — opcache.enable_cli is Off; the web opcache revalidates on mtime every 60s"
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T08:44:31.590Z
  hub: evergreen-refs
  visibility: public
---

🔴 **`docker exec nextcloud php -r 'opcache_reset();'` DOES NOTHING.**

Measured 2026-08-19 on the :8080 dev instance:

```
opcache.enable            => On
opcache.enable_cli        => Off      <-- the CLI has no opcache to reset
opcache.validate_timestamps => On
opcache.revalidate_freq   => 60
```

CLI and web are **separate SAPIs with separate opcaches**, and the CLI's is
disabled outright — so the reset call succeeds, prints nothing, and clears
nothing the web request will ever read. Apache runs as PID 1 (`apache2
-DFOREGROUND`, mod_php — there is no php-fpm to signal), so `kill -USR2` does
not help either.

🔑 **The web opcache picks changes up on its own, after `revalidate_freq` = 60
seconds.** So the correct move after editing PHP is simply to WAIT ~60s (or
poll until the endpoint reports the expected value), not to "reset" anything.

⚠️ **Why this is so easy to miss:** the reset-then-measure cycle APPEARS to
work most of the time, because enough wall-clock passes between the edit and
the measurement for the 60s revalidation to fire anyway. The no-op only shows
itself when you measure quickly — or when a `git switch` changes several files
and you check immediately. I chased a phantom "the bridge drops the keys" bug
for several steps on exactly this.

🔑 **The instrument that settled it: call the class DIRECTLY via CLI.**
`php -r 'require "/var/www/html/lib/base.php"; $p = \OC::$server->get(Provider::class); ...'`
returned all 24 tools correct while the HTTP endpoint still reported 24 broken.
**CLI-right + web-wrong is the signature of a stale web opcache**, and it
separates "my code is wrong" from "my code has not been loaded yet" in one
call.

See [[reference_a-stale-baseline-invents-a-regression]]-style reasoning: the
bytes that answer the request are the only bytes that count.
