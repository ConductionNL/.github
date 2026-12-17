---
name: two-forms-of-publicpage
description: "Nextcloud honours BOTH #[PublicPage] and the legacy @PublicPage annotation; a sweep that counts one reports zero for the other and reads as a clean fleet"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-14T19:16:14.896Z
  hub: hub_gates-detection-logic
  visibility: public
---

Measured 2026-08-14. There are **two** ways to declare a public endpoint and
Nextcloud honours both:

```
#[PublicPage]      the attribute form
@PublicPage        the legacy docblock annotation
```

**A sweep that counts one reports ZERO for the other, and zero reads as done.**
The sweep behind "161/161 endpoints throttled" line-anchored the ATTRIBUTE and
excluded docblock matches. That exclusion was made for a good reason — an
earlier figure of 223 had matched the attribute name where it appeared inside
docblock *prose*, a ~30% overcount all in the alarming direction. The fix was
right about mentions and **wrong about the annotation, which is not a mention
of anything.** Counting both forms: 361 public methods, 161 throttled,
**200 unthrottled** — 199 in the invisible form.

🔑 **Proof came from curl, not from reading.** `openregister
GraphQLController::execute` and `opencatalogi CatalogiController::index` are
public by annotation ONLY and each answer `200` to an unauthenticated caller.

## The measurement traps hit on the way (four, all silent)

- 🔴 **The first checker used a block regex and did not flag the endpoint
  already proven vulnerable** — an instrument built like the thing it checks.
  Fixed by a backward line scan from the `function` line.
- 🔴🔥 **The second crashed at import** (`list[str]` in a signature under Python
  3.8) and, with `2>/dev/null`, printed nothing — **which read as a clean
  sweep.** Always capture stderr and check the exit code.
- 🔴 **My control's grep was wrong, not the tool** — output is `path::method`
  (`GraphQLController.php::execute`), so `grep 'GraphQLController::execute'`
  could never match. I nearly "fixed" a working instrument.
- 🔴🔥 **I measured the working tree, not what shipped.** Every local checkout
  was 1–9 commits behind `origin/development`; the stale bytes inflated the
  count by 49. Measure with `git archive origin/development | tar -x`.

## Severity needs its own control

Anonymous reachability ≠ data exposure. Anon `totalCount` returned `0` where
admin saw `1/2/10/221`, and `FilesController::delete` calls
`ensureObjectAccess()`. **`totalCount: 0` alone reads equally well as "empty
register" and as "correctly filtered"** — only the anon-vs-admin comparison
separates them. Real exposure was schema disclosure + an unmetered engine.

## Choice of control

`#[AnonRateLimit]` for endpoints with no credential.
`#[BruteForceProtection]` without a paired `registerAttempt()` is the **inert
half** of a two-half mechanism → [[bruteforce-disable-flag-is-not-a-kill-switch]].
`AnonRateLimit` also leaves authenticated traffic untouched, so integrations
cannot be throttled by adding it.

⚠️ **Endpoints that already had app-level protection must be described as
such**: openregister `SecurityService::checkLoginRateLimit()` and pipelinq
`PortalAuthService`'s sliding-window lockout both exist. An account-scoped
lockout still cannot see **password spraying** across many accounts from one
IP — that is what the IP-scoped ceiling adds. Saying "login was unprotected"
would repeat the openconnector#1251 correction.

## Durable fix

**gate-82 `public-endpoint-throttling`** (`.github#460`, merged) counts both
forms. An `@PublicPage` on an unrouted class is reported `inert`, not counted
(found in opencatalogi `PublicationService`). CI's package invariant then
caught two things review would not: the gate had **no acceptance fixture**, and
the empty-scope fixture itself carried a real unthrottled endpoint.

Outcome: 7 PRs merged, fleet at **358 public, 0 unthrottled**.
Canonical write-up: `hydra/openspec/architecture/adr-082-public-endpoint-throttling.md`.

- Same for CSRF (7 Oct 2026, buildiq #1050): removing `#[NoCSRFRequired]` is not enough, because SecurityMiddleware still honours a leftover `@NoCSRFRequired` docblock line. `tests/Unit/Controller/SettingsControllerCsrfTest.php` uses reflection to assert both forms are absent, with `index` as the control.
