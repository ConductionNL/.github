---
name: never-predict-the-next-release-number-read-npm
description: I announced a version twice from the commit type; the registry had already moved both times
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

# Never predict the next release number — read the registry

**Happened 2026-08-29** in nextcloud-vue, twice in one session.

1. Early on I predicted `2.22.0-beta.1` for a beta promotion. semantic-release cut **`2.21.0-beta.3`** — the beta channel continues its OWN prerelease line, which is numerically *lower* than `latest`.
2. Later I told the user a merge would publish **2.23.0**, reasoning "latest lockfile says ^2.22.0, my commit is a `feat`, so 2.23.0". `npm view @conduction/nextcloud-vue version` said **2.23.0 was already published** — an unrelated release had landed hours earlier the same day. Mine would be 2.24.0.

Both times the arithmetic was right and the *premise* was stale.

## The rule

Before naming a version anywhere a human will act on it — a PR body, a lockfile bump, a status message:

```sh
npm view <pkg> version              # what `latest` actually is right now
npm view <pkg> versions --json      # the tail tells you the real sequence
```

The lockfile in a CONSUMER is not the answer either: it says what that consumer last resolved, which can be several releases behind. openregister was pinned at 2.22.0 while npm was at 2.23.0.

## Why it matters beyond embarrassment

The number goes into a lockfile bump. Bumping to a version that already exists and contains *someone else's* work — while believing it contains yours — is a silent no-op that looks like a successful integration. The consumer installs, CI is green, and the feature is simply absent.

Related: [[the-app-store-accepts-a-downgrade-with-a-200]] — the same family of "the registry is the authority, not your model of it".
