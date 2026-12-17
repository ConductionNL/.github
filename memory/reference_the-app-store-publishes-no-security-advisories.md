---
name: the-app-store-publishes-no-security-advisories
description: "app-versions correlated 87 of 88 apps against the Nextcloud App Store, which publishes no advisory data at all — and recorded the silence as \"checked, clean\"."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-21T12:54:47.748Z
  hub: hub_ci-probe-design
  visibility: public
---

# THE SOURCE PUBLISHES NOTHING, AND THE ABSENCE READ AS REASSURANCE

app-versions' advisory feature correlated every enabled app against its bound
source. Measured 2026-08-21 against the endpoint the code actually calls:

```
garm3.nextcloud.com/api/v1/apps.json  ->  200, 755 entries, 31,701,904 bytes
grep securityAdvisories | security_advisories  ->  0 matches
```

**The App Store publishes no advisory field at all.** `AppStoreSource::listAdvisories()`
takes the `!is_array($raw)` branch and returns

```php
['advisories' => [], 'error' => null]     // indistinguishable from "clean"
```

So 87 of 88 apps were asked a question their source cannot answer, and the
silence was stored as a clean result. Real coverage was **1 app** (the single
forge-bound one). The UI rendered 88 apps with no badge, which an admin
reasonably reads as 88 apps checked.

🔑 **A source that cannot answer must say so.** `error: null` is a claim.

## Where the data actually is

`nextcloud/security-advisories` publishes GHSA records: **277 advisories, 389
vulnerability entries, 53 packages** — Mail, Talk, Calendar, Deck, Tables,
Forms, Groupfolders, Contacts, Notes, Photos, User OIDC, and the server.

⚠️ **That endpoint IGNORES `?page=`** — pages 1 and 2 return identical bodies.
It paginates by an opaque cursor in the `Link` header. My first capture used
page numbers, re-read the same 100 records, and I described them as "the
corpus". Following the cursor gives 277. Same ignored-parameter trap as the
App Store's `?filter=`, in a second API — see [[an-ignored-query-parameter-truncates-silently]].

## Two traps in the data itself

**66.5% of entries are multiple lower bounds with no upper bound**, e.g. Mail
`>= 3.5.0, >= 3.7.0, >= 4.1.0, >= 4.3.0` patched `3.7.25, 5.5.16, 5.6.20,
5.7.13`. Neither boolean reading is right:

- **AND** (what `isAffected()` did) collapses it to `>= 4.3.0`, so 3.6.0 is
  reported SAFE — a false negative on two thirds of real advisories;
- **OR** turns Talk's `< 21.1.10, < 22.0.11, < 23.0.3` into `< 23.0.3`, so a
  correctly-patched 22.0.11 is reported VULNERABLE.

The data's real structure is **one patch per release branch**. Branch =
`major.minor`; a branch with a listed patch is judged only against that patch;
a branch with none falls through to the nearest higher patch on the same
major; a version below EVERY patch is affected even when the only exit is a
major upgrade. Validated over the whole corpus: 0 false positives in 458
probes, 0 misses in 412.

**Package names are display names, not app ids** — `Talk` → `spreed`,
`Team Folders` → `groupfolders`, and both `User OIDC` and `user_oidc` appear
in the same feed. Matching normalised ids AND names resolves 19 of 27 from the
App Store catalogue; indexing INSTALLED apps too is what catches bundled apps
(`Photos`, `Flow`), which are absent from that catalogue entirely.

## Measured outcome on a live instance (88 enabled apps)

```
resolved to an installed app  48 entries across 10 apps
the server itself            203
clients (correctly dropped)   20
not installed here           118
```

251 of 389 actionable, against 1 app before. Shipped in app-versions #167
(catalogue indexed once), #168 (branch-aware evaluation), #169 (the feed),
#171 (configurable interval + weekly digest).
