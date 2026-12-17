# ADR-082: Every Public Endpoint Is Throttled — And the Attribute Alone Does Nothing

## Status
Proposed

## Date
2026-08-14 (public-endpoint sweep)

## Context

The same sweep that produced ADR-081 counted throttling across the fleet's
**157 `#[PublicPage]` endpoints** (see ADR-081 — this figure was 223 until the
count was line-anchored; `grep -c` had been matching docblock prose).

As of this ADR's rollout, **81 of the 157 are throttled and 76 are not.**
Every remaining one is a protocol endpoint, a webhook receiver, reference
data, or a health probe: no endpoint whose only credential is a guessable
token is left unprotected.

**It took three passes to get this number right, and the first two were
wrong in opposite directions.** Both wrong answers are recorded here, because
the instrument error is the transferable part.

- *Pass 1* — counted `BruteForceProtection` per file: **9**. It counted
  `use ...\BruteForceProtection;` imports as attributes. Overstated.
- *Pass 2* — excluded imports, then counted `->throttle()` calls in the same
  file to find "orphaned" attributes. Concluded launchpad's
  `PublicShareController` had 2 attributes and 0 calls, and was therefore
  decorative. **Wrong.** `PublicShareService` calls
  `IThrottler::registerAttempt()` directly (×3) plus
  `sleepDelayOrThrowOnMax()`. The throttling is real and implemented one
  layer down — arguably better placed, since it records the attempt where
  the failure is known rather than relying on the response object.
- *Pass 3* — the right question is not "does the controller call
  `throttle()`" but **"is a failed attempt registered anywhere on the
  path"**, which includes `IThrottler` used directly in a service.

Measured on pass 3:

| app | public | `registerAttempt` | `sleepDelay` | `throttle()` | verdict |
|---|---|---|---|---|---|
| launchpad | 7 | 5 | 1 | 1 | service-level, real |
| doriath | 30 | 0 | 0 | 3 | controller-level |
| portaliq | 23 | 0 | 0 | 1 | controller-level |
| pipelinq | 28 | 0 | 0 | 1 | controller-level |
| decidesk | 9 | 0 | 0 | 1 | controller-level |
| **openconnector** | **40** | 0 | 0 | 0 | **none** |
| **openregister** | **23** | 0 | 0 | 0 | **none** |
| **shillinq** | **20** | 0 | 0 | 0 | **none** |
| **procest** | **14** | 0 | 0 | 0 | **none** |
| **hermiq** | **12** | 0 | 0 | 0 | **none** |
| docudesk / softwarecatalog / scholiq / openbuild / opencatalogi | 17 | 0 | 0 | 0 | **none** |

**Ten of fifteen apps, carrying ~126 public endpoints, have no brute-force
machinery of any kind.** That is the finding. It is not that existing
controls are fake — with one launchpad-shaped exception that turned out not
to be an exception — it is that most apps never had one.

(`#[AnonRateLimit]` is a separate, automatic mechanism and is more widely
present — openregister and openbuild carry 29 each. Rate limiting caps
volume; it does not make credential guessing expensive per source. The two
are not substitutes.)

### The mechanism trap — it cuts BOTH ways

Two halves are required, and **either one alone is inert**:

1. **The attribute** `#[BruteForceProtection(action: 'x')]` — this is what
   makes `BruteForceMiddleware` call `sleepDelayOrThrowOnMax()` on the way
   *in* (`lib/private/AppFramework/Middleware/Security/BruteForceMiddleware.php:55-64`).
   It is the half that **enforces**.
2. **A registration** on the failure path — `$response->throttle()`, or
   `IThrottler::registerAttempt()` from a service. It is the half that
   **counts**.

Attribute without registration = a limiter over a counter that never
increments. Registration without attribute = **a counter nobody ever reads**.

The second form is not hypothetical. The first draft of the openregister
federation fix (`fix/federation-token-throttle`) did exactly that: it added
`registerAttempt()` in the shared token resolver, added no attribute, and
carried a docblock asserting that omitting `sleepDelayOrThrowOnMax()` was
deliberate — a confident rationale for a bug. It was written by the same
author, in the same session, as this ADR. Reviewing one's own security fix
against the document one just wrote is not sufficient; **the behavioural test
is what caught it.**

No instance of the *attribute-without-registration* form survived pass 3. The
rule is stated in both directions because pass 2 predicted one and the
prediction did not hold; a gate written against the naive pattern would have
raised a false finding against working code.

### The exposure

20 public endpoints take a token as their **only** credential and carry
neither `#[BruteForceProtection]` nor a rate limit. Ranked by what a guessed
token buys:

- **`openregister/FederationController`** — `createObject`, `updateObject`,
  `deleteObject`, `object`, `objects`, `meta`. A guessed share token is an
  unauthenticated **write** to the foundation data layer. Six endpoints,
  no throttle of any kind.
- `openregister/CaseTokenController::resolve`, `ObjectShareLinkController::show`
- `shillinq/ConfirmationApiController::lookupByToken`
- `scholiq` — `CredentialVerifyController::verify`,
  `LearningRecordShareVerifyController::verify`
- `decidesk/OriController` — `show`, `preflightItem`; `ProjectionController::publicState`
- `procest/CaseFederationController` — `handleFederatedTransfer`,
  `listRemoteActivity`, `postRemoteActivity`
- `openconnector/EudiWalletController` — `resolveOffer`, `revoke`, `statusList`

Doriath is the counter-example worth copying: nearly every one of its token
endpoints carries `#[AnonRateLimit(limit: 30, period: 60)]`. The gap was
`ApplicationSecretsController` — `byName`, `create` and `update` had none
while their sibling `show` did. On a **secrets** controller, and `create` /
`update` are writes. Fixed 2026-08-14 by matching the sibling's limit; an
oversight inside the best-protected app, not a decision.

The same limit was applied to writes as to reads, which is not obviously
right — a write is worth more to an attacker than a read. It was chosen for
consistency with the existing sibling rather than from traffic data. Tighten
it when there is data to tighten it against.

## Decision

1. **Every `#[PublicPage]` endpoint carries a throttle.** Two mechanisms,
   chosen by what the endpoint is:
   - `#[AnonRateLimit(limit:, period:)]` — automatic, enforced by the
     framework with no handler cooperation. The default for any public
     endpoint. Blanket abuse ceiling.
   - `#[BruteForceProtection(action:)]` **plus `$response->throttle()` on
     every failure path** — for endpoints where a credential (token, code,
     secret) can be *guessed*. Rate limiting caps volume; brute-force
     protection makes guessing expensive per-source.

   Token-credential endpoints get **both**. The rate limit bounds a
   distributed attempt; the brute-force counter bounds a targeted one.

2. **An attribute without a reachable `throttle()` call is a defect**, not
   partial credit. It is worse than no attribute, because it reads as
   protection.

3. **`throttle()` goes on the failure path only.** Throttling successes
   punishes legitimate use and, on shared-link endpoints, is a self-inflicted
   denial of service.

4. **This is gateable, but only in the coarse direction.** A gate can flag a
   `#[PublicPage]` endpoint in an app with **no** throttling mechanism
   anywhere — that is the ~126-endpoint finding, and it is unambiguous.

   A gate must **not** pair `#[BruteForceProtection]` with a `throttle()`
   call in the same method and call the rest orphans. That check is exactly
   what pass 2 did, and it would have raised a false finding against
   launchpad's working service-level implementation. Any such gate must
   accept `IThrottler::registerAttempt()` reached through a service as
   satisfying the requirement — which in practice means it cannot be decided
   by reading one file.

   Neither form can verify the registration sits on the *failure* path rather
   than the success path. That stays a review question.

## Consequences

**Good.** The 20 unthrottled token endpoints get a floor. The orphaned
attributes stop reading as protection. The rule is mechanical enough to gate,
so it does not decay.

**Bad.** `AnonRateLimit` is per-source; a distributed attempt still gets
through, and the limit is a guess until there is traffic data to tune it.
Webhook receivers need limits set against provider retry storms — too tight
and a legitimate burst is dropped, which fails *closed* on someone else's
delivery guarantee. Provider bursts should be measured before the limit is
set, not after.

**Accepted.** Some endpoints will be throttled more tightly than they need to
be, because the alternative is leaving them at no limit while the right
number is debated.

## Verification

Textual checks confirm the attribute exists. They do not confirm it fires.
The control for this ADR is a **positive control**: on a representative
endpoint, issue attempts past the configured limit and confirm a `429`.
An endpoint that never returns `429` under a deliberate overrun has not been
shown to be protected, whatever its attributes say.

**Check the environment before believing the result.** On the shared dev
instance both mechanisms ship **disabled**:

```
ratelimit.protection.enabled          = false
auth.bruteforce.protection.enabled    = false
```

A first run of 70 requests against a `limit: 60` endpoint produced **zero
429s**. That measured the instance, not the code. Enable both, test, restore
both — and re-read them afterwards, because leaving brute-force protection on
a shared dev box will lock out whoever is using it next.

Executed 2026-08-14 against openregister federation:

| control | result |
|---|---|
| reflection on the live method | both attributes present, correct arguments |
| `AnonRateLimit` forced to `limit: 3` | `403 403 403 429 429 429 429` — flips exactly at 4 |
| brute force, bad tokens, `AnonRateLimit` at 60 | `403` for the first few, `429` from ~request 6 |

The middle row is the one that matters: the mechanism was made to **fail on
demand** before it was trusted to pass. A `429` that only ever appears is as
uninformative as one that never does.

### Second app, second mechanism (2026-08-14, docudesk)

One app is one data point. The control was repeated against
`PortalSigningReceiverController::signDocument`, which reaches the throttler by
a different route than openregister's federation endpoints:

| control | result | what it rules out |
|---|---|---|
| 30 requests, no assertion | `11 × 401` then `19 × 429` | — |
| 30 requests to `status.php` (no attribute) | `30 × 200` | that the box was throttling *everything* |
| a **different action** from the same IP, same moment | openregister federation `401`, docudesk `429` | that the block was a global per-IP clamp |

The second and third rows are the discriminating ones. A `429` that appears on
every URL, or that follows the IP rather than the action, would look identical
to protection working while proving nothing.

**A shared `action:` name is a shared bucket, and that is deliberate.**
`declineDocument` returned `429` on its *first* request. That is not the rate
limiter — `RateLimitingMiddleware` keys on
`get_class($controller) . '::' . $methodName`, so sign and decline have separate
rate-limit buckets. It is brute force: both methods declare
`#[BruteForceProtection(action: self::THROTTLE_ACTION)]`, and the throttler
keys on **action + IP**. An attacker cannot dodge a signing lockout by
switching to the decline endpoint.

**`oc_bruteforce_attempts` being empty is not evidence of nothing counting.**
This instance sets `memcache.distributed = \OC\Memcache\Redis`, so attempts
live in Redis and the table stays at zero rows. Reading that table as the
source of truth would have produced a confident, wrong "brute force never
fired".

### The disable flag is not a kill switch

Turning `auth.bruteforce.protection.enabled` back to `false` did **not** end
the lockout — the endpoint kept returning `429` for every subsequent request.
`Throttler::sleepDelayOrThrowOnMax()` checks `auth.bruteforce.max-attempts` and
the recorded attempts; it never consults
`auth.bruteforce.protection.enabled`. Only `registerAttempt()` and the two
`resetDelay*()` methods do. So disabling protection stops new attempts being
*recorded* while leaving every existing block in force — up to 12 hours, or 30
minutes for the hard `MaxDelayReached` path.

The trap closes on itself: `resetDelayForIP()` also returns early when the flag
is `false`, so once disabled the flag cannot clear its own leftovers. The
working order is:

```
occ config:system:set auth.bruteforce.protection.enabled --value=true  --type=boolean
occ security:bruteforce:reset <ip>        # the container's remoteAddr, not localhost
occ config:system:set auth.bruteforce.protection.enabled --value=false --type=boolean
```

Take the IP from the app log's `remoteAddr` (here `172.24.0.1`, the docker
gateway). `occ` rejects an empty argument rather than defaulting, which is the
one merciful part of this.

Anyone running this control on a shared instance must finish with a positive
restore check — protection flags read back `false` **and** the endpoint
answering `401`, not `429`. A flag that reads `false` while the box is still
blocking is exactly the state that gets handed to the next person.

### CORRECTION (2026-08-14): "161/161" was scoped to ONE of the two forms

🔑🔥🔥 **THE INSTRUMENT COUNTED `#[PublicPage]` AND THE FLEET ALSO USES
`@PublicPage`.**

The sweep behind the 161/161 figure line-anchored the **attribute** form and
deliberately excluded docblock matches — a correction made for a good reason
(the earlier 223 figure had counted `#[PublicPage]` mentioned inside
docblocks). That fix was right about docblock *mentions* of the attribute and
wrong about the **legacy `@PublicPage` annotation**, which is not a mention of
anything. It is a live declaration.

It is live on the running server, proven twice, not argued:

| endpoint | public marker | unauthenticated result |
|---|---|---|
| `openregister GraphQLController::execute` | `@PublicPage` only | `200` + full schema introspection |
| `opencatalogi CatalogiController::index` | `@PublicPage` only | `200` + result payload |

Re-measured against `origin/development` (not the working tree — every local
checkout was 1–9 commits behind, and the stale bytes inflated the count by 49):

```
fleet public methods        361
throttled                   161   <- the attribute form, correctly closed
UNTHROTTLED                 200   <- 199 annotation-form + 1 attribute-form miss
```

| app | unthrottled | form |
|---|---|---|
| procest | 65 | annotation |
| opencatalogi | 47 | annotation |
| openregister | 41 | 40 annotation + `GenericHealthController::index` (attribute) |
| pipelinq | 38 | annotation |
| softwarecatalog | 6 | annotation |
| hermiq | 2 | annotation |
| portaliq | 1 | annotation |

So the earlier claim should be read as: **every endpoint declared with the
`#[PublicPage]` attribute is throttled.** That statement is true and was
verified. It was never the same statement as "every public endpoint is
throttled", and reporting it as the latter overstated the fleet's position by
200 endpoints.

**Severity is not uniform.** `GraphQLController::execute` is the sharpest case:
anonymous callers get full schema introspection over 2,292 queryable
connections. Object data is NOT exposed — an anonymous `totalCount` returns `0`
where an admin sees `1`, `2`, `10`, `221`, so the resolver's authorisation
holds. The exposure is schema disclosure plus an unmetered query engine, not
data exfiltration. That distinction only exists because the anon-vs-admin
comparison was run; `totalCount: 0` on its own reads equally well as "empty
register" and as "properly filtered".

**Both instrument failures on the way here were the same shape.** The first
checker used a block regex and did not flag the one endpoint already proven
vulnerable. The second crashed at import under Python 3.8 (`list[str]` in a
signature) and, with stderr redirected to `/dev/null`, printed nothing — which
read as a clean sweep. A checker is only trustworthy once it has been shown to
FLAG a known-bad case and CLEAR a known-good one; both controls are now pinned
to `GraphQLController::execute` and `FederationController`.

## Related

- ADR-081 — which public endpoints should exist in an app at all
