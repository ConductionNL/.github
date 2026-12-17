# ADR-095: An agent's tool grants are a structure, not a list of strings

## Status

Accepted — supersedes the `string[]` half of [ADR-035](adr-035-mcp-per-app-coverage.md) Decision 4.

## Date

2026-08-18

## Context

ADR-035 Decision 4 established the per-agent `Agent.tools` whitelist and froze
its shape as `string[]`. Each entry is a tool id in one of three spellings:

| spelling | example | who writes it |
|---|---|---|
| `{app}.{subject}.{action}` | `pipelinq.lead.search` | schema-derived tools |
| `{app}.{camelCaseName}` | `hermiq.listFiles` | hand-written providers |
| bare snake case | `list_registers` | OpenRegister's core tools |

Freezing the shape kept every consumer compatible, and it worked for as long as
the only question anyone asked of a grant was "is this id in the list".

It stopped working once anything needed the grant's *structure*. Three
consequences, each measured rather than anticipated:

**1. Every consumer re-derived the structure, and they disagreed.** Answering
"which app is this grant for" or "is this a read or a write" meant splitting the
id and guessing. On the live catalogue, 35 of the 87 tools that declare no
taxonomy parsed incorrectly in the grant matrix: five inverted (`cms_create_page`
became a subject called "create") and thirty lost their verb entirely, rendering
the whole OpenRegister core as thirty one-off rows instead of five subjects. The
bug was in one parser, but the parser existed only because the structure had been
discarded at write time and had to be rebuilt at read time — by every consumer,
separately.

**2. A new dimension had nowhere to go.** Argument-scoped grants
(`hydra-console-agent-leaves`) narrow a multi-target tool to one target. With the
shape frozen, the constraint had to ride *inside* the id as
`?flowId=abc&mode=in:dry,live` — a second grammar embedded in the first, parsed
by a second set of rules.

**3. The reconstruction was lossy in the dangerous direction.** The grant matrix
first rebuilt an agent's grants from the catalogue's `grantedBy` annotations.
Measured on a live agent, all eight grants came back `granted: true` with
`grantedBy: null`, so the reconstruction kept none — and pressing Save wrote the
survivors. Opening a screen destroyed seven grants.

The pattern in all three is the same: the shape could not carry what the domain
actually had, so the information was re-derived, and re-derivation is where it
went wrong.

## Decision

**Tool grants are a structure — app → subject → action → tool id — in the
DOMAIN. They are PERSISTED as the list of grant strings `Agent.tools` declares.**

```json
{
  "pipelinq": { "lead": { "search": ["pipelinq.lead.search"] } },
  "hermiq":   { "file": { "list":   ["hermiq.listFiles"] } }
}
```

🔴 **The structure is not the stored shape, and that is a platform limit rather
than a preference.** Persisting the map above was implemented, then measured
against a live instance, and it cannot work today: `Agent.tools` is declared
`type: array`, and **OpenRegister permits exactly one type per property**. A
union is rejected by its importer —

```
Invalid type '["array","object"]' at '/tools'. Must be one of: string, number,
integer, boolean, array, object, null, file, geo, color, …
```

— and omitting `type` silently defaults the property to `string`, which is
worse. With the map written, **every** save failed validation
(`Property 'tools' should be type 'array or null' but is 'object'`), so an owner
pressing Save on an unchanged grant matrix got a 500 and the E2E waiver
round-trip failed. The write path therefore converges on the declared list; the
read path accepts either shape, so an agent written structured by an earlier
build keeps working.

Two things this cost, worth recording: the schema import endpoint answered
`{"success": true}` while the schema import had **failed** in its own log, and
the app's log file was root-owned `640`, so nothing the web request logged was
ever written. The first defect hides a rejected schema behind a green response;
the second hides every web-tier exception.

**Storing the structure remains the right end state**, and reaching it needs a
union type (or a second property) in OpenRegister — not a change in this app.

Four properties make it work:

**The tool id is stored, never derived.** `hermiq.listFiles` sits at coordinates
(hermiq, file, list); rebuilding an id from those gives `hermiq.file.list`, which
is not a tool and never was. The coordinates serve the human and the UI; the id
is what dispatch uses. A nested map of *names* would have reintroduced precisely
the guessing this replaces.

**An action holds a list, not one entry.** One tool can be granted more than once
with different constraints — `runFlow?flowId=A` and `runFlow?flowId=B` are two
capabilities sharing an id. A single-entry map kept only the last and silently
revoked the other.

**Constraints are data.** `{"id": "openregister.runFlow", "args": {"flowId": "A"}}`
rather than a query string inside an identifier.

**Both shapes load.** A stored `string[]` is detected and converted, so nothing
breaks before anything is migrated, and an agent last written by an older build
keeps its exact meaning. Writes always emit the structure, so the shape converges
without a window in which some agents are one shape and some the other.

## Consequences

**The resolution rules are untouched.** `ToolGrantResolver` still receives the
string grammar; `ToolGrantSet::toGrantStrings()` converts at that one boundary.
This is deliberate. Grant resolution — wildcard expansion, `:write`,
default-deny, constraint enforcement — is the most security-sensitive code in the
app, and changing where grants are *stored* should not mean rewriting how they
are *resolved* in the same change. The existing suite covers the grammar and
keeps covering it.

**The legacy list is passed through, not round-tripped.** Converting a stored
list to the structure and back reorders it — the structure groups by app, and a
list interleaving two apps returns grouped. `baseToolIds()` returns grants in
order and its compatibility test asserts that order. Only an already-structured
value goes through the set.

**Two shapes are told apart by `array_is_list()`**, not a version field: a JSON
array decodes to a PHP list, a JSON object does not. There is no version field to
read because whatever wrote the legacy values is long gone.

**This does not, by itself, remove the parser.** Grants no longer need parsing;
the *catalogue* still does, because 87 of 177 tools declare no `subject`/`action`
of their own. That is the other half, and it belongs to the providers: a tool
that declares its taxonomy is never guessed about. ADR-063's dialect already
provides the mechanism.

## Alternatives considered

**Keep `string[]`, improve the parser.** This is what was done first, and it did
fix the 35 wrong rows. It does not fix the *class* of problem: the next consumer
writes the fourth parser, and the next dimension after argument constraints has
nowhere to go either.

**A flat list of records** (`[{app, subject, action, id}]`). Structured, and it
solves the same problems. Rejected because the nested form is what the grant
matrix actually renders — cluster → row → column — so the UI reads it directly
instead of grouping it on every open.

**Store only coordinates and rebuild the id.** Rejected: it does not survive
`hermiq.listFiles`, and the failure is silent — a grant that resolves to a tool
id which may not exist, or worse, to one that does and was never granted.

## Related

- [ADR-035](adr-035-mcp-per-app-coverage.md) — established the whitelist; its
  `string[]` shape is superseded here, its namespacing is kept.
- [ADR-063](adr-063-mcp-platform-abstraction.md) — the `x-openregister-mcp` dialect, which is
  how a tool declares the taxonomy that removes the catalogue-side guessing.
