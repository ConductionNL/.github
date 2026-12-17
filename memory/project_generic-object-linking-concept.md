---
name: generic-object-linking-concept
description: "Ruben's 30 Nov 2026 decisions for a generic cross-app object-linking concept (Tables, Mail, Deck, OpenRegister): revive and extend Nextcloud's Projects API, prototype inside Tables, Mail upstream, dossiq case prototype."
metadata:
  node_type: memory
  type: project
  hub: hub_programmes
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-11-30T08:00:34.162Z
  visibility: public
---

Goal (Ruben, 30 Nov 2026): apps present objects that can be linked, and every object can find out what links to
it; abstract enough to link objects outside Tables (Deck card to email) with Tables only as the carrier. Driver:
run dossiq cases in Tables and keep the email tab that now works through OpenRegister.

Decisions (asked through AskUserQuestion):
- Long term in Nextcloud server: REVIVE AND EXTEND Projects (`OCP\Collaboration\Resources`, `collres_*`,
  deprecated since NC 25, off by default) with link types, metadata, bidirectional per-link lookup.
- Objects presented through existing reference providers (IReferenceProvider / smart picker); add only stable
  ids, reverse lookup and a per-end permission check.
- Links: typed, bidirectional by default, visible only when the user can open both ends, with metadata.
- Prototype store INSIDE TABLES until server accepts it, shaped to move into server unchanged.
- Mail: contribute upstream (reference provider by Message-ID, linked-objects extension point); OpenRegister's
  injected Mail sidebar stays until then.
- Dossiq: prototype one case type as a Tables application first; no migration decision yet.
- Fix two OpenRegister bugs found on the way (Mail sidebar `accountId: 1`, no cleanup of links to deleted mail).
- Second round (30 Nov): a link keeps a copy (subject, sender, date) visible to readers of the source; the
  both-ends rule governs opening. Editors of either end may delete a link. The link type carries the role (no
  role field). Prototype: a Woo request case type, local only. Email tab: nc-vue CnEmailTab with a link-source
  adapter. OpenRegister switches its Projects resource id to the bare uuid now. The server issue goes out
  AFTER a working demo.

Research and concept: `~/tables-dev/research/object-linking.md`, `object-linking-concept.md`,
`object-linking-upstream-drafts.md` (drafts for Ruben to rewrite and post himself). Related:
[[nextcloud-tables-comments-need-no-assisted-by-footer]].
