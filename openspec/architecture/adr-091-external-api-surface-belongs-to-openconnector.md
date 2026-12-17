# ADR-091: Externally-Authenticated API Surface Belongs to OpenConnector

## Status
Proposed

## Date
2026-08-15

## Amends
**ADR-081 §2**, which says machine-to-machine surfaces "stay in the owning
app". That is the part this ADR changes, and the change is deliberate — see
*Relationship to ADR-081* below. ADR-081 §1 (citizen-facing object and form
access belongs to portaliq) is untouched and still governs.

## Context

The question arrived from the RBAC work, not from a design review.

`openregister/openspec/changes/rbac-default-authenticated` proposes flipping
the absent-`authorization` default from public to authenticated. Auditing
which schemas that would affect turned up a population neither value fits:

> procest's public controllers are the ZGW statutory APIs — ZRC, BRC, AC,
> Subsidieregister — and **every method opens with
> `$this->zgwService->validateJwtAuth($this->request)`**. They are
> `#[PublicPage]` because they carry no Nextcloud *session*, not because they
> are open.

Both available answers are wrong for them:

- marking those schemas `public` hands statutory case data to genuinely
  anonymous callers — and it gets filed as a security improvement;
- the `authenticated` default refuses them anyway, because a
  JWT-authenticated request has no Nextcloud user. The endpoint is authorized
  and still gets nothing.

The real problem is not the RBAC value. It is that **procest is implementing
an authentication scheme at all.** ZGW JWT is not a procest concern; it is a
protocol concern, and more than one app will need it.

### How much of this exists (measured 2026-08-15)

A census of controllers that declare `#[PublicPage]`/`@PublicPage` *and*
validate a credential themselves — JWT, bearer, HMAC, API key, signature:

**44 controllers, 210 public methods, across 10 apps.**

| app | controllers | public methods | schemes seen |
|---|---|---|---|
| procest | 9 | 66 | `validateJwtAuth`, HMAC, bearer |
| pipelinq | 12 | 45 | HMAC, `X-Hub-Signature`, `X-Signature`, bearer |
| portaliq | 4 | 28 | bearer |
| openconnector | 4 | 25 | bearer, API key |
| shillinq | 5 | 14 | HMAC, API key, bearer |
| doriath | 4 | 14 | bearer |
| openregister | 1 | 8 | bearer (federation) |
| hermiq | 2 | 6 | bearer |
| launchpad | 2 | 3 | bearer |
| scholiq | 1 | 1 | bearer, HMAC |

openconnector's own 25 are not a finding — they are the destination.

The same census counts controllers with a public method and **no** in-file
credential check. Those are the genuinely anonymous surfaces this ADR must
not sweep up: decidesk's `OriController` (open council information),
portaliq's `WooController`, the health and metrics probes.

⚠️ **It is a FLOOR.** It reads one file at a time, so an app whose credential
check lives two frames down in a service reads as anonymous here. Some rows in
the anonymous list are suspicious for exactly that reason — pipelinq's
`BerichtenboxWebhookController`, hermiq's `WebhookTriggerController`,
procest's `StufController` and softwarecatalog's `IntakeController` are
webhook receivers with no visible credential check. Each is either
auth-two-frames-down or an unauthenticated webhook, and the difference is not
cosmetic. Read them before trusting either column.

### These standards are NATIONAL, and that is the deciding argument

The schemes in the table are not neutral internet protocols. In the Dutch
case they are **strictly national**:

| standard | what it is | who mandates it |
|---|---|---|
| ZGW (ZRC/BRC/DRC/ZTC/NRC/AC) | zaakgericht werken APIs | VNG Realisatie |
| StUF / StUF-ZKN | municipal message exchange | VNG |
| DSO | Omgevingswet digital system | Rijk |
| Notificaties / NotifyNL | national notification routing | VNG / Logius |
| iWmo · iJw | care-domain message flows | Zorginstituut |
| Berichtenbox | MijnOverheid citizen messaging | Logius |
| ORI | open raadsinformatie | VNG |
| DigiD · eHerkenning · eIDAS | citizen/business identity brokers | Logius |

OIDC, LTI and OpenID4VCI are the exceptions on that list — genuinely
international — and they already live in openconnector.

This is what makes the ADR-081 grouping too coarse, and it is a stronger
argument than the code-duplication one:

- **A leaf app that implements a national standard is a leaf app that only
  works in one country.** procest is a case-handling product. ZGW is the Dutch
  statutory shape of case handling. Baking the second into the first means
  procest cannot be sold, deployed or reasoned about outside NL — not because
  its domain is Dutch, but because its *controllers* are.
- **The national layer changes on a different clock.** VNG revises an API
  standard on a political timetable, not on the app's. A version bump then
  lands as a code change in every app that speaks it, instead of as
  configuration in one place.
- **The same domain will be served in another jurisdiction.** The moment a
  second country's case standard appears, an app whose controllers *are* the
  Dutch one has to be forked rather than configured.

So the boundary this ADR draws is not merely "who owns auth". It is
**national/statutory specifics live in the connector layer; leaf apps stay
domain-generic and portable.** OpenConnector is where NL-specific reality is
allowed to be hard-coded, because that is what a connector is for.

### The machinery already exists

This ADR proposes almost no new code. openconnector already has:

- a **dynamic endpoint router** — `/api/endpoint/{_path}` for
  GET/PUT/PATCH/POST/DELETE/OPTIONS, resolved by
  `EndpointsController::handlePath`;
- **endpoints as OpenRegister objects** —
  `EndpointService::handleRequest(ObjectEntity $endpoint, IRequest, string $path)`
  takes the endpoint as data, not as a class. An endpoint is configuration;
- **flow integration** — `EndpointService::triggerFromFlow()`;
- **authentication as a first-class service** — `AuthenticationService`,
  `AuthorizationService`, `ActionAuthService`.

What is missing is not capability. It is the *rule* about who may build one.

## Decision

1. **An HTTP surface that authenticates its caller by any scheme other than a
   Nextcloud session belongs to OpenConnector.** JWT, bearer, API key, HMAC
   signature, mTLS — if the app is checking a credential, the app is
   implementing a protocol, and protocols are OpenConnector's job. A leaf app
   MUST NOT ship its own `#[PublicPage]` controller that validates a
   credential.

2. **The logic behind such an endpoint becomes an OpenRegister flow.** A
   controller that today validates a token and then does work is split: the
   authentication becomes OpenConnector endpoint configuration, and the work
   becomes a flow the endpoint triggers. What remains in the app is a
   register, a schema, and configuration — no controller.

3. **The URL is not ours to move, and it does not have to.** ADR-081's
   governing principle stands: when a specification, a registration, or a
   counterparty's configuration names the URL, that URL must keep answering.
   This ADR moves the *implementation and the credential check*, not the
   origin. Where a standard mandates a path, OpenConnector serves that path.
   A migration that changes a registered callback URL has failed regardless of
   how clean the result looks — and it fails on the counterparty's side, where
   we will not see it.

4. **Configuration forwards from app to leaf, explicitly and one way.** An app
   declares the endpoints it needs; OpenConnector owns them. The app does not
   reach into OpenConnector's runtime, and OpenConnector does not infer an
   app's intent. The declaration is the contract, and it is reviewable in the
   app's repo.

5. **Genuinely anonymous surfaces are out of scope.** An endpoint that checks
   no credential because there is nothing to check — ORI council information,
   WOO publications, health and metrics probes — is governed by ADR-081 §1,
   not by this ADR. The test is not "is it `#[PublicPage]`". It is "does it
   authenticate anybody".

6. **A leaf app MUST NOT encode a national standard.** Independently of
   authentication: ZGW, StUF, DSO, Notificaties, iWmo/iJw, Berichtenbox and
   the identity brokers are NL-statutory shapes and belong in OpenConnector,
   even where the endpoint happens to be unauthenticated. An app models its
   DOMAIN — cases, decisions, appointments — and OpenConnector maps that
   domain onto whatever a jurisdiction currently mandates. This is the clause
   that keeps the fleet deployable outside the Netherlands, and it is the one
   most easily lost, because a Dutch standard reads as "just how it works" to
   everyone who has only shipped here.

## Relationship to ADR-081

ADR-081 §2 grouped four things together as "stays in the owning app":
protocol endpoints, webhook receivers, federation receivers, and
health/metrics. It grouped them because they share a property — *the caller is
not a browser* — and concluded that fronting them with a **portal** would
break them.

That conclusion was right, and this ADR does not disturb it. Portaliq is a
citizen-facing portal; putting one in front of a ZGW notification receiver is
still a spec violation.

But "not portaliq" was read as "therefore the owning app", and that step does
not follow. There is a third destination, and it is the one already holding
the fleet's largest protocol surface. The evidence that the ADR-081 grouping
was too coarse is in its own table: it lists openconnector as a *standing
exception* carrying 40 endpoints of exactly this kind. An exception that large
is usually a category.

Health and metrics probes stay in their app — they authenticate nobody and
report on the app itself. They fall under §5 above.

## Consequences

**Good.** ZGW JWT is implemented once instead of once per app. A second app
needing ZGW inherits it as configuration. The RBAC default flip becomes
tractable, because the third population stops existing: an OpenConnector
endpoint resolves a real identity before touching OpenRegister, so schemas are
`public` or `authenticated` and nothing falls between them.

**The portability consequence is the one worth stating to a non-technical
reader.** After this, the answer to "does this product work in Belgium?" is a
connector question, not a rewrite. Today it is a rewrite, and nothing in the
codebase says so — which is exactly why it needs an ADR rather than a
convention.

**Cost, stated plainly.** This is a large migration — 210 public methods
across 9 apps, the biggest single block being procest's 66. It cannot be done
as one change, and it must not be: each endpoint has a counterparty that will
notice. procest's ZGW block is the natural pilot, because it is the largest,
the most standardised, and the one that prompted this.

**Risk.** The dangerous failure is silent: a migrated endpoint that still
answers, still returns 200, and no longer checks the credential it used to.
Every migration needs the negative test — a request with a *bad* credential
must be refused, proven by watching it fail — not only the positive one. A
guard nobody has watched refuse is a guard nobody has tested.

## Follow-up

- **Read the 44.** The census is name-and-token based. ADR-081 records that a
  name-based triage put doriath's endpoints in the wrong column until someone
  read one signature. Expect the same here.
- ~~**Resolve the four suspicious webhook receivers** named above:
  two-frames-down, or genuinely unauthenticated.~~ **DONE 2026-08-15 — all
  four are authenticated or deliberately anonymous. No hole.**

  | receiver | verdict |
  |---|---|
  | pipelinq `BerichtenboxWebhookController` | `LogiusConnector` verifies the signature; 422 on failure |
  | hermiq `WebhookTriggerController` | `WebhookSecretService::verifyAndLoad()` on `X-Hermiq-Webhook-Secret`, byte-identical 401 on every failure mode |
  | procest `StufController` | `StufSoapRequestDispatcher::authenticateSender()` verifies a **WSSE UsernameToken** before any message is interpreted |
  | softwarecatalog `IntakeController` | deliberately anonymous submission, throttled (ADR-005) |

  procest's was **watched refusing**, not just read — an unauthenticated
  StUF-ZKN envelope posted to a live instance:

  ```
  POST /apps/procest/api/stuf/cases   ->  HTTP 401
  <soap:Fault><faultstring>Authentication failed</faultstring></soap:Fault>
  ```

  This is the census's stated floor behaving exactly as documented: it reads
  one file, so all four looked unauthenticated and none was. **A guard nobody
  has watched refuse is a guard nobody has tested** — reading the code was not
  enough to close this, and the SOAP Fault is what closed it.
- **A gate.** Once the rule holds, a new `#[PublicPage]` controller that
  validates a credential in a leaf app should fail CI. Writing the gate before
  the migration would redden 9 apps on inherited debt, which is how gates get
  switched off.
- **Sequence against `rbac-default-authenticated`.** Its Task 3 (flip the
  default) should not land before this ADR's population has an answer.

## Numbering

Originally landed as ADR-085 and renumbered to 091 on 2026-08-16.

hydra#581 — open since before this ADR was written — claims 084, 085 and 086,
and **portaliq's shipped code already references that numbering**
(`PortalPageController`: "The built-in SITE renderer shell (ADR-084)";
`CmsReader`, `PortalResolver`, `Application`: ADR-086 §§1–11). Code beats a
file that has not merged, so this ADR moved rather than the one the code
points at.

⚠️ A separate collision on **084** predates this one and is NOT resolved here:
`adr-084-openregister-published-contract.md` merged via hydra#576 at 08:25 on
2026-08-15, 31 minutes after hydra#581 opened claiming 084 for
`public-portal-shared-runtime` — the meaning portaliq's code uses. Someone
owning both needs to pick. Flagged on #581.

⚠️ And `adr-081` is claimed THREE times on development today
(`money-and-effort-ownership`, `public-surface-placement`, `vue3-migration`),
so duplicate ADR numbers are an existing condition here, not a one-off. The
cheap guard is a CI check that the `adr-NNN` prefixes under
`openspec/architecture/` are unique — including against OPEN pull requests,
which is the check that would have caught this one. Listing merged files was
not enough; I did that and still collided.
