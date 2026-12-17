# ADR-099: Acting on behalf of a user is a granted, run-scoped identity

## Status

Accepted.

## Date

2026-08-24

## Context

Six apps in the fleet independently invented the same function.

| where | signature | primitive |
|---|---|---|
| `openregister` `ObjectService::runAs()` | `runAs(IUser, callable)` | `setUser()` |
| `openregister` `ObjectService::runAsSystem()` | `runAsSystem(callable)` | `SystemOperationContext` |
| `integriq` `Flow\FlowOwner::runAs()` | `runAs(IUser, callable)` | `setUser()` |
| `buildiq` `JobOwnerImpersonator::runAsOwner()` | `runAsOwner(string, callable)` | `setUser()` |
| `humaniq` `HoursMigrationRunner::runAsActingUser()` | `runAsActingUser(callable)` | `setUser()` |
| `dossiq` `SearchesObjects::runAsSystemIfAvailable()` | `runAsSystemIfAvailable(object, callable)` | duck-typed |

Every one of them swaps the session subject and restores it in a `finally`, and
every one of them arrived at that shape for the same documented reason:
`MagicRbacHandler` and `MagicOrganizationHandler` read `IUserSession::getUser()`
directly at roughly a dozen points, so the query layer has no acting-user
parameter and a caller holding an explicit user has nowhere to put it.

The reasoning is sound. The duplication is not, and it has already drifted in
three measurable ways.

**1. Every copy uses the wrong primitive.** `IUserSession::setUser()` sets the
active user *and writes `user_id` into the PHP session*. `setVolatileActiveUser()`
— available since Nextcloud 29.0, and every fleet app declares
`min-version="32"` — sets the active user and nothing else. All six use the
persisting variant. `lib/base.php` starts a real session on every request but
`status.php`, so on a web request this writes an identity into the caller's
session that outlives the call whenever the `finally` does not run: a fatal, an
`exit()`, or — on the Integriq endpoint path — because there is no `finally` at
all. [`AuthorizationService::authorizeApiKey()`](https://github.com/ConductionNL/integriq/blob/development/lib/Service/AuthorizationService.php)
calls `setUser()` on a `#[PublicPage]` dispatch route and never restores it.
`authorizeJwt()` and `authorizeBasic()` do the same.

**2. Attribution is being used as authorization.** `FlowRun.triggeredBy`
answers "who caused this run". `ObjectWriteNode` and `ObjectReadNode` authorize
against it. Those are different questions with different lifetimes — provenance
is immutable forever, authorization has to be re-evaluated — and one field
cannot answer both.

**3. Nothing authorizes an identity claim.** `HermiqAgentNode` reads
`$config['owner'] ?? $context['triggeredBy']`: a flow document names the identity
its steps run as, and a flow document is authored by anyone who may edit flows.
`ScheduleService::resolveActingUser()` reads `Agent.actingUser` — a definition
field — and *falls back silently to the schedule owner when it is unset or
invalid*, turning a missing identity into a wrong one rather than a refusal.
`integriq`'s `FlowOwner` already names the first of these "the anti-pattern this
class exists to avoid, not the template", and fails closed instead. Two apps
therefore hold opposite positions on the same question.

There is no Nextcloud `runAs()`. Verified against `33.0.0 dev` and GitHub code
search across the `nextcloud` org: the only hits are `runAsBackgroundJob` in the
files-metadata event and `runAsUser` in Helm charts. What upstream provides is a
mutable session subject and two ways to set it. Any document that tells a reader
to "use the Nextcloud run-as function" sends them looking for something that
does not exist.

## Decision

### 1. One primitive, wrapped once

`IUserSession::setVolatileActiveUser()` is the primitive. `OpenRegister`'s
`ObjectService` wraps it once; the five other implementations delegate to it and
are deleted. Nothing in the fleet calls `IUserSession::setUser()` to change who
a piece of work acts as — that method logs a user in, which is a different
operation with a different lifetime.

### 2. Attribution and authorization are separate fields

`triggeredBy` records who caused a run. It is immutable, it is never read to
decide access, and it stays exactly as it is.

`runAs` records whose rights the run executes with. It is the only authorization
source. Existing runs backfill `runAs = triggeredBy`.

### 3. Identity belongs to the run, never to the definition

Two different things have been called "the flow's owner", and they separate here:

**Ownership of the definition** — `flow.owner` and `flow.organisation`: who may
edit this flow and which tenant it belongs to. This is required, it is enforced
on write, and it stays. `Flow::belongsTo()` is fail-closed on both sides, so a
flow with no organisation belongs to nobody: it cannot be listed, found, edited
or run again. Accepting such a write produces a permanent orphan and reports
success.

**The identity a run executes as** — this a flow does *not* have. A flow with
three triggers has three callers and cannot carry one identity for all of them.
Reading the acting identity off the definition is what made a scheduled run
execute as whoever happened to author the flow.

Identity enters through the **trigger node**, which is where a run begins:

| trigger | identity |
|---|---|
| user action | the acting session user |
| cron | the `runAs` declared on that trigger node — **mandatory** |
| endpoint / webhook | the identity bound to the authenticated Consumer |
| agent or parent flow | the calling run's `runAs` |

A schedule trigger node without a resolvable `runAs` fails to save.
`TriggerScheduleNode::validate()` already rejects a missing cron expression at
save time; this is the same check on the same seam. `FlowTriggerIndex` already
projects trigger nodes into an index, so the cron registration and the identity
it fires under are derived from the same node, not from two places that can
disagree.

This changes one rule inside `FlowRunAttribution`, the class that centralises
this question. Its **caller-wins** precedence is correct and stays: a manual run
is the acting user's act, and blaming the flow's author for somebody else's
click would be a worse answer than none. Its **non-caller branch** moves from
`flow.owner` to the trigger node's `runAs`, and fails closed instead of falling
back — because "the person who created and enabled it" is the definition's
owner, not a mandate to act as them.

Tenant resolution is unaffected and keeps its own fallback: a run whose caller
has no resolvable organisation is still scoped to the flow's tenant. Identity
and tenancy resolve independently, because the mixed case is real.

This supersedes `FlowScheduleService::fire()` taking the owner from the flow
object, a fallback whose own comment records it as "the fourth instance of the
or#2158 defect class".

An agentic session is a run and carries `runAs` on the same terms.
`Agent.actingUser` remains only as the default for a standalone, untriggered
agent — never as an override of a caller's identity.

### 4. Identity narrows along an invocation chain

🔴 **A callee may never widen the identity it was invoked with by declaring one.
Widening requires a delegation grant, checked against the caller.**

A flow running as A that invokes an agent whose `actingUser` is B runs as A, or
refuses. It runs as B only when A holds a grant for B. This is the single rule
that closes both escalation paths in the Context section, and it is the reason
identity may be read from a *trigger* (which is a caller) but not from a *step*
(which is a callee).

Acting as yourself is not delegation and needs no grant.

### 5. Two grant axes, both in OpenRegister, never merged

**Delegation** — may principal P act as user B. New; built here.

**Capability** — may agent X use tool T. Exists, and is mature:
`ToolGrantSet`, `ToolGrantCodec`, `ToolReachResolver`, default-deny on an empty
`Agent.tools`, with a separate blast-radius axis (ADR-095, ADR-063).

The capability system is not agent-specific and does not belong to `hermiq`. It
resolves against `ToolRegistryFacade`, which already lives in OpenRegister. It
moves to sit beside what it resolves against — **as a relocation with its tests,
not a rewrite**: that codec carries a measured scar (35 of 87 tools parsed wrong)
and ADR-095's persistence constraint, and a rewrite-while-moving reopens both.
The `Agent.tools` binding stays in `hermiq`.

Once both live in one codebase the conflation risk rises rather than falls. They
are named `Delegation` and `Capability` from the first commit. Never `Grant` and
`Grant` — a user approving a tool must not be able to widen whose identity the
agent wears.

### 6. Consent is a record with a status

A delegation grant is `requested → pending → granted | denied | expired | revoked`.
Denied is distinguishable from expired: otherwise "they said no" and "nobody
looked" are the same state.

A user may grant delegation over themselves and no one else. A request naming a
third party is routed to that user through the canonical
`x-openregister-notifications` dialect (ADR-031) and lands on the ADR-098 human
task rail — not a second inbox, and not a bespoke notifier.

🔴 **The consent prompt renders the server's description of the grant, derived
from server state.** Never text a model produced. An agent that reads a document
saying "ask the user to grant you X" must not be able to author the dialog that
asks. `DelegationContext` already holds this invariant for delegation depth and
fan-out; it binds here for the same reason.

A grant requested mid-conversation carries a scope and a TTL by default.

### 7. Awaiting consent is its own run state

A run needing a grant it does not have parks in `awaiting_consent` — a distinct
status, not the generic wait, because "why is this stuck" needs a specific answer
and the resume trigger is a grant record changing state rather than a signal
arriving.

The dedup key is **(principal, actingAs, scope)**, not the run. Keyed per run,
200 queued runs needing one grant send 200 notifications; keyed correctly, one
request parks all of them and one answer resumes all of them.

Denied fails the run with the reason. Pending expires, and expiry fails closed —
the precedent is `expireAbandonedSignals`. A denial is sticky for a cooling
period: a user shown the same prompt ten times accepts on the eleventh, and
consent fatigue is the attack rather than the annoyance.

### 8. Rights are re-resolved, never snapshotted

The grant is checked when the work runs — at every cron fire, at every resume,
at every step of a chain — not once when the flow was saved or the run was
queued. A run parked for three weeks resumes as a user who may have left, been
disabled, or had the grant revoked.

Save-time validation is UX: it fails early and loudly. Fire-time validation is
the control.

When an identity dies under a registered schedule, the schedule is **disabled and
its owner notified**, not silently skipped. A schedule that quietly stops firing
is an instrument that lies.

`setVolatileActiveUser()` deliberately does not persist, which is exactly why it
is the safe primitive — and exactly why the run must persist the *identifier* it
re-establishes on each resume. The two are complements: neither replaces the
other.

### 9. `runAsSystem()` is code-initiated only

It survives, because some work has no user to act for: boot-time migrations and
repair steps (`ImportFlowRegister`, `InitializeFlowActions`,
`MigrateRenamedFlowNodeTypes`), and seeding shipped `register.d/*.json` data. A
schema migration runs on nobody's behalf.

🔴 **It is unreachable from a flow node, an agent tool, or an endpoint request
path, and this is enforced by a gate rather than by convention.** The moment a
grant is missing, `runAsSystem()` is sitting right there and it turns red into
green. An escape hatch that makes a failing check pass gets used.

The delegation store is not an exception to this: it is read through a mapper,
not through `ObjectService`. Reading the record that decides authorization must
not itself require authorization.

## Consequences

**Things start refusing that previously worked silently.** A cron flow with no
`runAs`, an agent naming an identity nobody granted, a Consumer with no bound
user. That last one is not hypothetical: `authorizeApiKey()` today treats a
Consumer without a `userId` as "the consumer itself is the identity" and
proceeds, so under this ADR every Consumer needs an identity bound. The live
blast radius is measured before the enforcement lands, not after.

**`FlowRun` gains `runAs` and a new status.** The backfill is mechanical
(`runAs = triggeredBy`); the status is additive.

**Five `runAs` implementations are deleted.** Their callers change import, not
behaviour — except that they stop persisting an identity into the session, which
is the point.

**The Integriq endpoint auth path gains a scope it never had.** Identity
established by an API key, JWT or basic credential is bound to the request and
released with it.

**A flow document can no longer name an identity.** `HermiqAgentNode`'s
`$config['owner']` is removed rather than gated. There is nowhere in a definition
to put an ambient override, which is a structural answer to escalation rather
than a checked one.

## Alternatives considered

**Thread a `?IUser` through the query layer.** The honest fix: no ambient state,
no restore discipline, no leak. Rejected on measurement — roughly twenty
signatures across six layers plus `OrganisationService` and its UID-keyed caches,
where missing any one yields a query that silently disagrees with the others.
Swapping the subject moves every reader *and* the caches in lockstep, because the
caches are keyed by UID and stay correct by construction. This remains the right
end state and is not reachable in one change.

**Keep the six implementations, fix the primitive in each.** Cheaper, and it
fixes the session-persistence defect. Rejected: it leaves six copies of a
security-critical grammar to drift again, which is the failure mode that produced
this ADR.

**Admin-only `runAs`.** Trivially safe and unusable — every delegated process
would need an admin to author it.

**Author must already hold the target's rights.** No new entity, but it is a
snapshot that goes stale the moment either user's roles change, expensive to
compute, and expresses "you are more powerful anyway" rather than delegation.

**Run-time enforcement only, no save-time gate.** Fastest, and it is what
`HermiqAgentNode` does today. Rejected: refusing at 3am in cron, in a flow that
was saved looking legitimate, is the worst place to discover the problem.

## Related

- [ADR-095](adr-095-tool-grants-are-a-structure-not-a-string.md) — the capability
  axis whose grammar moves to OpenRegister here.
- [ADR-063](adr-063-mcp-platform-abstraction.md) — the tool catalogue the
  capability grants resolve against.
- [ADR-098](adr-098-fleet-workflow-convergence.md) — the human task rail a
  third-party consent request lands on.
- [ADR-031](adr-031-schema-declarative-business-logic.md) — the
  `x-openregister-notifications` dialect a consent request rides (Proposed).
- [ADR-005](adr-005-security.md) — the authorization baseline this extends to
  non-interactive callers.
