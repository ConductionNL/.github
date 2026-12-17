---
name: archiving-a-change-breaks-every-spec-tag-pointing-at-it
description: Archiving an OpenSpec change adds a date prefix to its directory, silently breaking every @spec tag that points at the old path — ~300 dead tags found across three apps
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

# Archiving a change breaks every @spec tag pointing at it

Found 2026-08-22 in three apps at once, surfaced by the fleet rename pulling
methods into gate-16's diff scope.

**The mechanism.** A live change lives at `openspec/changes/<name>/…`. Archiving
moves it to `openspec/changes/archive/<YYYY-MM-DD>-<name>/…` and promotes its
specs to `openspec/specs/<name>/spec.md`. Every `@spec openspec/changes/<name>/…`
tag written while the change was live now points at a path that does not exist —
the date prefix alone breaks it.

**The scale.** keepiq: 31 change names, ~250 tags (`add-emergency-access` alone
carries 42). filinq: 30 targets, 28 archived plus 2 dangling spec paths. humaniq:
~13. Nobody noticed because nothing checks it.

**Why no gate catches it.** gate-16 checks a tag is PRESENT, not that it
RESOLVES. The anchor checker only validates the `#fragment`, so a tag with no
fragment is never opened. PHPCS knows in principle — its sniff message says to
"link back to `openspec/specs/{capability}/spec.md`, not a change dir" — but it
warns rather than fails, so the warning has accumulated for months.

🔑 **A reference is only alive if something dereferences it.** Presence checks
and format checks both pass over a link that points at nothing.

**What to do**
- New tags always point at the promoted `openspec/specs/<capability>/spec.md#requirement-<slug>`, never at a change dir — a change dir is temporary by construction.
- Archiving should rewrite the tags that point at it, or the archive path should stay stable.
- A file-existence check over every `@spec` target would find all ~300 in one pass; the anchor checker cannot, by design.

Related: [[a-config-key-no-component-reads-is-a-comment]] · [[a-check-that-did-not-run-looks-exactly-like-one-that-passed]].

- 12-13 Nov 2026: the same holds for capability refs across repos. Archiving openregister changes broke consumer rows in dossiq, integriq and hermiq that cited `openregister:openspec/changes/<name>`; it happened again on 13 Nov for api-upsert.
- Before archiving a provider change, grep every app's `openspec/parity/capabilities.json` for `changes/<name>` and repoint to `specs/<capability>` in the same round.
- An audit estimate of about 130 stale @spec tags was actually 14,945 across six apps (12 Nov).
