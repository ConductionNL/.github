# ADR-088: Agent-Authored Artefacts Are Marked and Recorded

## Status
Proposed

## Date
2026-08-15 (agent document-capability design)

## Context

As agent tooling gains write verbs across the fleet — documents
(`document-editing-tools`), calendar, contacts and notes
(`nc-native-write-tools`), and whatever follows — artefacts start appearing in
users' own storage that a human did not author.

Hermiq already records **that a tool ran**: `RunTraceCollector` writes one `tool`
step per invocation with name, timing and outcome, and
`agent-tool-governance` renders it as the per-agent EU AI Act art. 12/14
oversight surface. Deliberately, that record carries no arguments and no results —
`FacadeToolInvoker`'s docblock is explicit that this is to avoid reintroducing a
secret-leak surface into the audit trail.

The gap that leaves is precise and it runs in both directions:

- **From the artefact, you cannot reach the record.** A user looking at a document
  in Files, a contact in their address book, or an event in their calendar has no
  way to tell an agent produced it. It looks exactly like something they wrote.
- **From the record, you cannot reach the artefact.** The trace says
  `docudesk.editDocument` succeeded at 14:02. It does not say *which document*. An
  operator answering "what did this agent change last week?" cannot answer it from
  the oversight surface.

Both halves matter, and neither is fixed by the other. A tag with no log entry is
unattributable; a log entry with no artefact identity is unactionable. AI Act
art. 14 human oversight is not satisfied by a record an overseer cannot follow to
the thing that changed.

## Decision

1. **Every artefact an agent creates or modifies MUST carry a durable mark**
   identifying it as agent-authored, applied at write time by the same code path
   that performs the write. The mark is not optional, not configurable off, and
   not applied by a later background pass — an artefact that exists unmarked, even
   briefly, is an artefact a human can mistake for their own.

2. **The mark uses the marking mechanism native to the artefact's own
   subsystem.** There is no single fleet-wide mechanism and inventing one is the
   wrong move:
   - **Files** (including Notes, which are files) — a Nextcloud system tag via
     `ISystemTagManager` / `ISystemTagObjectMapper`, so it is visible and
     filterable in the Files UI the user already uses.
   - **vCard / iCalendar objects** — an `X-` property on the object itself, since
     system tags do not apply to CardDAV/CalDAV objects. It travels with the object
     through sync and export.
   - **OpenRegister objects** — the existing object metadata, which already
     records provenance.

3. **The write is recorded by Hermiq with the artefact's identity**, extending the
   existing `tool` trace step. The record MUST carry enough to locate the artefact
   (file id, object UID, or register object id) and the acting agent.

4. **The record still carries no content.** Identity and provenance only — never a
   document body, a message body, a contact's fields, or an event's description.
   This is the same line `nc-mail-read-tools` draws for reads, and it holds for
   writes: an oversight surface that copies the artefact becomes a second store of
   the data with different access rules.

5. **Marking failure does not silently succeed.** If the artefact is written but
   the mark cannot be applied, the operation MUST report the failure rather than
   return success. An unmarked artefact reported as marked is worse than a refused
   write, because nothing downstream will ever question it.

6. **A capability that cannot mark its artefacts MUST NOT write them.** This is
   the design constraint the rule imposes, and it is intentional: it is a reason to
   choose a writable-and-markable subsystem over one that is merely writable.

## Consequences

- A user can see, in the surfaces they already use, which of their documents,
  contacts, events and notes an agent touched — without consulting an audit page.
- An operator reviewing an agent under art. 14 can follow each recorded write to
  the artefact it changed.
- The mark is a **hint, not a guarantee**: a user can remove a system tag, and an
  `X-` property survives most but not all client round-trips. The authoritative
  record is Hermiq's log; the mark is what makes the log discoverable from the
  artefact. Neither is presented as tamper-proof, and the spec language should not
  claim it is.
- Write capabilities become slightly more expensive to build, and some become
  ineligible under §6. That is the intended trade.

## Relation to other ADRs

- **ADR-063 / ADR-035** govern how a capability reaches an agent; this ADR governs
  what a capability must do once it writes.
- **ADR-087** covers office-suite divergence; document marking under this ADR uses
  the Files mechanism regardless of which suite produced the bytes.
- **ADR-031**: applying a tag is part of the imperative external-integration
  service that performs the write, not a declarative behaviour.
