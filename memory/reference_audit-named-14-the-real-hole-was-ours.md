---
name: audit-named-14-the-real-hole-was-ours
description: "yarn audit listed 14 \"vulnerabilities\" of which 9 were deprecation notices — and the one genuinely exploitable flaw was our own unvalidated redirect, which no scanner flagged"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-14T18:19:59.447Z
  hub: working-style
  visibility: public
---

tilburg-woo-ui, 2026-08-14. Chasing the dependency backlog to production-ready.

## The scanner's list was 64% noise, and missed the real thing

`yarn npm audit --environment production --recursive` reported **14 advisories**.
Splitting them by what they actually said:

- **9 were deprecation notices** — "Package no longer supported", "Deprecated.
  Replaced by @utrecht/action-group-css". Not vulnerabilities at all. yarn
  reports them through the same channel, with the same `moderate` severity, as
  real CVEs.
- **1 was fixable** (`@babel/runtime` ReDoS, `<7.26.10`) → resolution, done.
- **3 were react-router**, with no patch below a **major** migration (v6 → v7).
- **1 (`deserializeErrors`) applies only to SSR hydration** — this is a
  client-only SPA, so not exploitable here at all.

🔑 **Read the `Issue` text, not the count.** "14 moderate vulnerabilities" and
"1 fixable CVE + 3 needing a major upgrade + 9 deprecations" are the same number
and completely different work.

## The exploitable flaw was in our code, and nothing flagged it

While assessing whether the react-router open-redirect CVE was reachable, I
grepped for user-controlled navigation targets and found:

```js
const redirectUrl = searchParams.get('redirect_url');   // attacker-controlled
navigate(redirectUrl || user.getOrganizationDashboardUrl());
```

`/login?redirect_url=https://evil.example` → after authenticating, the user is
handed to another site at the moment they most trust the destination. A public
sector login page. **CodeQL was green, the linter was green, the audit never
mentioned it** — it was our own five lines, not a dependency.

🔑 **The CVE was worth chasing not because the dependency was the risk, but
because reading it told me what shape of bug to look for in my own code.**

## Verify a security fix with a CONTROL PAIR

"The user did not end up on evil.example" is also what a *broken* redirect looks
like. So:

```
/login?redirect_url=/beheer/diensten     -> /beheer/diensten   ← positive control
/login?redirect_url=https://example.com  -> /beheer            ← blocked
/login?redirect_url=/\example.com        -> /beheer            ← CVE bypass form, blocked
```

Without the first line the other two prove nothing.

## Validate by SHAPE, and strip control characters first

Allow only same-site paths; reject `https://`, `//host`, `/\host`, `\\host`,
`javascript:`. Match on shape rather than comparing hosts — the forms that slip
past a naive host check are exactly the dangerous ones. **Strip chars <= U+0020
before inspecting**: browsers drop them while resolving, so `java<TAB>script:`
becomes an executable scheme after your check has already passed it.

Fixing it in *our* code closed the hole independently of the router version —
which matters, since the router fix is a major migration nobody had scheduled.

## Related

[[nginx-add-header-replaces-inherited]] — same session, same theme: the
security control was absent from exactly the responses that mattered.
