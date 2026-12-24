---
name: dossiq-product-decisions-20-21-oct-2026
description: "Ruben's dossiq and fleet product rulings of 20-21 Oct 2026 (purpose logging, AI-record access, macros, organisation edits, duplicates, example data, admin width), made via AskUserQuestion during the board-matching round."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- Purpose logging: opening a case of a type that holds special personal data asks for a reason (short list plus "other" free text), stored in the audit trail, asked once per case per session; built generically. Case types list their special data categories and their cases show a warning card.
- hermiq AI decision records are readable only by someone who may open the case, plus the ai-oversight role, checked server-side before any read or list; "unused" (shown, not acted on) suggestions are recorded too.
- Macros may be run by whoever may edit the case; a case only offers its own case type's macros.
- Organisation rename and description: admin or the organisation's owner only (OpenRegister has no separate org-admin role).
- Duplicates keep one place: followers only in the header popover; substituted work only in the work queue; substitution admin only in the AdminRoot section.
- Backend procedure renames (Woo, VTH endpoints, procest ids) are a separate programme; the procest_* dashboard ids stay frozen. Public status page goes to portaliq; mandate matrix stays in dossiq; RequesterProjection moves to the server.
- Woo reports throughput table stays behind its "Show" button (load on request, so a page visit writes no audit entries).
- Example data: the DqZaak case family uses portaliq's Woo case (Lindelaan); Sanne lives at Lindelaan 14 (boards changed); portaliq cases name her contact as requester; pieter adopted into the Zuiddrecht set.
- Admin content width is 1240px. CnMailTab offers both "Mail opstellen" and "Mail koppelen". Doorlooptijd groups per month over a year.
- shillinq: security first (real `authorization` blocks, one dialect, all 528 schemas); per-administration isolation through a new OpenRegister member-of rule.
**Why:** each was asked once; re-asking costs Ruben time.
**How to apply:** treat these as settled for dossiq and fleet work; later explicit rulings override.

Related: [[object-actions-belong-in-openregister]] [[app-chrome-buildiq-name-ai-chat-and-board-clashes]] [[no-case-type-specific-pages-users-make-views]]
