---
name: bruteforce-disable-flag-is-not-a-kill-switch
description: "Disabling auth.bruteforce.protection.enabled does NOT clear existing lockouts, and resetDelayForIP is a no-op while disabled — how to actually restore a shared instance after a 429 control"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-14T17:30:35.098Z
  hub: dev-environment
  visibility: public
---

Measured 2026-08-14 while running the `429` positive control for ADR-082
against docudesk's portal signing receiver on the shared dev instance.

**Setting `auth.bruteforce.protection.enabled=false` does not end a lockout.**
`Throttler::sleepDelayOrThrowOnMax()` reads `auth.bruteforce.max-attempts` and
the recorded attempts; it **never consults the enabled flag**. Only
`registerAttempt()` and the two `resetDelay*()` methods do. So disabling stops
new attempts being *recorded* while every existing block stays live — up to 12
hours, or 30 minutes on the hard `MaxDelayReached` path.

**The trap closes on itself:** `resetDelayForIP()` also returns early when the
flag is `false`, so once disabled the flag cannot clear its own leftovers. I
"restored" the instance, re-read both flags as `false`, and the endpoint still
returned `429` for every request. **A flag that reads `false` while the box is
still blocking is the state you hand to the next person.**

Working order:

```
occ config:system:set auth.bruteforce.protection.enabled --value=true  --type=boolean
occ security:bruteforce:reset <ip>
occ config:system:set auth.bruteforce.protection.enabled --value=false --type=boolean
```

The IP is the container's `remoteAddr` (here `172.24.0.1`, the docker
gateway) — take it from the app log, not `localhost`. `occ` rejects an empty
argument rather than defaulting, which is the one merciful part. Finish with a
**positive restore check**: flags read `false` AND the endpoint answers `401`,
not `429`.

Two more readings that each look like solid evidence and are not:

- **`oc_bruteforce_attempts` empty ≠ brute force never fired.** This instance
  sets `memcache.distributed = \OC\Memcache\Redis`, so attempts live in Redis
  and the table stays at zero rows.
- **A shared `action:` is a shared bucket, by design.** `RateLimitingMiddleware`
  keys on `get_class($controller) . '::' . $methodName`, but the throttler keys
  on **action + IP**. Two methods declaring the same `action:` throttle
  together — so a second endpoint 429ing on its *first* request is brute force
  working, not a bug.

Discriminating controls a 429 test needs, or it proves nothing: an
**unannotated** endpoint under the same volume (`status.php` → 30×200, rules
out a global clamp) and a **different action from the same IP at the same
moment** (openregister `401` while docudesk `429`, rules out a per-IP block).

Canonical write-up: `hydra/openspec/architecture/adr-082-public-endpoint-throttling.md`.
See also [[no-deploy-to-shared-dev-instance]] — this is the same
hazard class: leaving shared state changed behind you.

---

## The lockout reports itself as WRONG CREDENTIALS (2026-08-27)

Running dossiq's Playwright suite repeatedly, `globalSetup` failed with:

> `Login appears to have failed — still on /login. Check ADMIN_USER /
> ADMIN_PASSWORD (defaults admin/admin).`

The credentials were correct. `occ security:bruteforce:attempts 172.18.0.1`
showed **11 attempts, 25000ms delay** — accumulated by my own repeated e2e
logins against the shared dev instance.

🔑 **The message names the one cause that is not true.** A throttled login and a
wrong password both leave you on `/login`, and the harness cannot tell them
apart, so it guesses — and guesses the wrong one. Before re-checking
credentials, run `occ security:bruteforce:attempts <ip>`.

Recovery on a dev box: `occ security:bruteforce:reset <ip>` (this DOES work —
unlike the disable flag above, which does not clear an existing lockout).

⚠️ Repeated local e2e runs will re-trigger it. Expect to reset between runs.
