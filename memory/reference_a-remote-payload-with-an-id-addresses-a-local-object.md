---
name: a-remote-payload-with-an-id-addresses-a-local-object
description: "OpenRegister resolves the object it writes FROM the payload, so passing a remote object array to saveObject turns \"install\" into \"overwrite\" — a schema allowlist does not cover it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4ea5199f-2308-4c57-9339-7063678b07b7
  modified: 2026-09-02T18:50:03.635Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

# A remote payload carrying an `id` OVERWRITES a local object

**Found 2026-09-02** reviewing my own merged dossiq code (the store install,
#1677, fixed in #1687).

`ObjectService::saveObject()` does not take the target as a parameter you
control. `extractUuidAndNormalizeObject()` reads:

```php
$providedId = $object['@self']['id'] ?? $object['id'] ?? null;
```

and treats a match as the uuid to **UPDATE**. The write is PUT-semantic, so
keys the payload omits are **nulled**. A store item carrying the uuid of a live
`caseType` would therefore not change it, it would gut it — through a button
labelled *Install*.

## The allowlist did not cover it, and could not

I had an `INSTALLABLE_SLUGS` allowlist and called it the security boundary in
the PR body. It governs WHICH SCHEMA a component may write. It says nothing
about whether the write **creates or replaces**. A component naming `caseType`
is entirely legitimate — it is what the store exists for — and that is exactly
what makes it the attack.

🔑 **Two independent questions.** "May this write happen at all?" and "which
object does it address?" An allowlist answers only the first.

## The fix

`unset($object['id'], $object['uuid'], $object['@self'])` before writing.
Identity is not a remote source's to supply. Assert `@self` in the test too —
it is the key `saveObject` reads FIRST, so a test checking only `id` passes
while the hole stays open.

## The class was swept: openbuild is immune BY DESIGN

The other `GenericStoreService` consumer never hands the remote payload to a
write. It refuses on slug collision with a 409 first, then
`materialiseApplication()` builds a NEW record with a new slug and owner. The
remote template is a source of CONTENT; identity is minted locally.

**The rule for any future consumer** (ADR-080 D3 leaves install to each app):
the engine gives you `resolve()`, and what comes back is somebody else's data.
Build a new record from it; never write it.

## Where else this bites

Anywhere an external array reaches `saveObject`/`ObjectService` unfiltered — an
import, a webhook, a sync, a federation accept. Grep for a payload that arrives
over the network and reaches a save without an explicit identity strip.

## The full fleet sweep, 2026-09-02/03 — FOUR apps, and what each taught

| App | Reach | Why it mattered |
|---|---|---|
| dossiq | admin-only | 7 controllers; several stripped `id` and none stripped `@self` |
| openregister | share token, `_rbac: false` | federated create; **two** bugs in one line |
| integriq | admin-only | a mapping RESULT carries the source record's `id` |
| buildiq | **any authed user**, `_rbac: false` | the auth guard scopes the CLAIM, not the object |
| hermiq | — | SAFE: passes an explicit `uuid:` so the payload is never consulted |
| opencatalogi | — | SAFE: no `getParams()`-to-`saveObject` path |

🔑 **The one-line triage: does the call pass an explicit `uuid:`?** If yes, the
payload's identity is never read and the site is safe. If no, it is a create
that a payload can turn into an update. That single question sorted six apps
in minutes.

### PHP's `+` does not overwrite — and it defeated a security control

openregister pinned the tenant with
`$data['@self'] = (($data['@self'] ?? []) + ['organisation' => $share->…])`.
`+` keeps the LEFT operand's keys, so a caller-supplied `@self.organisation`
survived — defeating the very thing the comment on that line promised ("a
federated writer can never plant an object into another organisation"), AND
carrying `@self.id` through with it.

**A pin must ASSIGN. Merged with `+` it is only a default.** I found this only
because the first test written for the id bug failed on the organisation.

### An auth guard can authorise the CLAIM rather than the OBJECT

buildiq's `withApplication()` authorises the `applicationSlug` the caller
sends — its own error calls it "the authorization scope" — while the object
written is whatever the payload's identity points at. Scope-checking an
attribute the caller supplies is not scoping.

### 🔴 CHECK THE AUTH POSTURE BEFORE WRITING THE SEVERITY

I shipped a PR claiming "any authenticated user could replace an arbitrary
object" and had to publicly retract it: every dossiq endpoint was
`#[AuthorizedAdminSetting]`, and I had run the exploit AS ADMIN without ever
checking whether a non-admin could reach it. Overstating a finding misdirects
attention and spends credibility that the next real one needs.

`grep -c 'NoAdminRequired' / 'AuthorizedAdminSetting'` on the controller, BEFORE
the description gets written. Admin-only + admin-authored payload = integrity
bug. Admin-only + REMOTE payload (a registry, a federation peer) stays a
security control, because the admin does not author the data.
