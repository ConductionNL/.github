---
name: content-types-as-leaves
description: "Content/document types that have a Nextcloud abstraction (xwiki, Files, Calendar, Deck, Tasks, Notes, etc.) must live in that leaf, NOT as app-local schemas. Per ADR-022 leaf-first."
metadata:
  node_type: memory
  type: feedback
  originSessionId: c0de378c-c133-476c-a2d7-7c3f8e7000f4
  hub: working-style
  visibility: public
---

When a spec proposes a content/document/article-type entity (knowledge article, wiki page, calendar event, file attachment, task, kanban card, note, etc.), the answer is almost never a new schema in `lib/Settings/register.d/*.json`. The answer is to use the Nextcloud-ecosystem leaf for that content type and have the app consume it via the OpenRegister abstraction.

**Why:** User said this 2026-06-08 on the `kennisbank` spec — "kennis artikel should be a leaf, not a schema." The migrate-kennisbank-to-xwiki-leaf change already removed the legacy local `kennisartikel`/`kenniscategorie`/`kennisfeedback` schemas + controller + service in favour of OR's xwiki leaf (XwikiProvider + tab + widget + reference chip). Recreating those schemas to satisfy a stale tasks.md would be an ADR-022 regression.

**How to apply:**
- Spec proposes a "kennisartikel" or "knowledge article" schema → STOP. Use the xwiki leaf instead. The pipelinq side is just the linkedTypes manifest entry + reference rendering on the parent record.
- Spec proposes a "calendar event" or "appointment" schema for sync → STOP. Use NC Calendar (CalDAV) + the integration-calendar leaf. The pipelinq schema is just an OR LinkedEvent reference.
- Spec proposes a "task" or "kanban card" schema → use NC Tasks or Deck via integration-deck leaf.
- Spec proposes a "file attachment" — use NC Files; OR's file-attach abstraction already exists.
- Spec proposes a "note" schema → use NC Notes via integration-notes leaf.
- Spec proposes a "wiki" or "page" → xwiki leaf.
- The leaf shows up in the parent record's linkedTypes manifest entry; the leaf itself owns the CRUD and the storage.
- When in doubt, search for `integration-<thing>` leaves in `openregister/openspec/changes/` first.

**Trade-off:** Leaves carry external-app dependencies — apps must declare them in `appinfo/info.xml` `<dependencies>` and the leaf must be installed. That's fine: it's idiomatic Nextcloud composition.

Related:
- [[contact-is-nextcloud-entity]] — same pattern for Contact (use NC addressbook + OCP\Contacts\IManager, never invent a customer schema).
- [[migrate-kennisbank-to-xwiki-leaf]] — the executed example of this rule.
- ADR-022 (leaf-first integration).
