---
name: roave-security-advisories-pinned-stale
description: "roave/security-advisories is `dev-latest` in composer.json but the LOCKFILE pins a commit — fleet was 3-5 months stale, so the guard silently stopped guarding and live CVEs got in"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-03T09:06:53.412Z
  hub: hub_ci-stale-world
  visibility: public
---

`roave/security-advisories` is a metapackage that **conflicts** with known-vulnerable package
versions, blocking their install. Every fleet repo declares it as `dev-latest`.

🔑🔥 **`dev-latest` is only the CONSTRAINT. `composer.lock` pins a specific commit** — and the
guard only knows about CVEs published *before that commit*. Checking `package.json`, or even
the version string in the lock, shows a uniform `dev-latest` and tells you **nothing**. Read
`packages[].source.reference` / `.time` instead.

Measured 2026-08-03 across 20 repos — pins ranged **2026-03-02 to 2026-07-17**, i.e. up to
**5 months stale**:

```
pipelinq, procest        2026-03-02      opencatalogi     2026-03-31
softwarecatalog, oconn   2026-03-03      doriath          2026-04-02
app-template, shillinq   2026-03-20      openregister     2026-05-22
                                         docudesk         2026-07-17
```

**This is not theoretical — two repos were carrying live CVEs *with the guard installed*:**
- softwarecatalog: 9 advisories, `guzzlehttp/guzzle` **7.10.0** — incl. **CVE-2026-55568**
  (silent HTTPS proxy downgrade to cleartext) and **CVE-2026-55766** (CRLF in `psr7`)
- nextcloud-app-template: 6 `twig/twig` v3.26.0 sandbox escapes

🔑 The tell: the guard's `twig/twig` conflict rule **stopped at `<3.19`**. It simply did not
know. Both were fixed lockfile-only — `composer.json` constraints already admitted the patched
releases, so the locks were merely stale.

⚠️ Refreshing the guard can force *other* upgrades (it conflicts with vulnerable versions) —
that is the point, but resolution moves more than you expect.

## Related CI trap found the same day

A red **`Security (composer)`** makes the shared `E2E Tests (Playwright)` job report
**`skipped`, not `failure`** — guard is
`if: enable-playwright && !cancelled() && needs.security.result != 'failure'`. Nothing in the
run states a reason. Anything "measured" about such a suite came from a job that never ran.

🔑 Note **two** blocking terms: clearing `security` alone does **not** unblock a repo whose
`enable-playwright` is unset (shared default `false`). I got this wrong once — check both.

🔑🔥 Conversely `!cancelled()` **overrides the implicit `success()` on `needs`**, so a red
`php-quality` does **NOT** block E2E. Proven empirically on doriath + docudesk, whose E2E
genuinely ran and returned `failure` while php-quality was red.

See also [[vue3-apexcharts-proprietary-since-1-9]] — same family: a licence/security
property that is only visible from the **lockfile**, never from `package.json`.
