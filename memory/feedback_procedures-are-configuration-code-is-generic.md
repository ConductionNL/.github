---
name: procedures-are-configuration-code-is-generic
description: "Dutch procedures (Woo, bezwaar, VTH...) are case types + flows + config; code is generic and named by what it does (Ruben, 10 Oct 2026, dec 182-184)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-10-10T15:28:57.960Z
  hub: working-style
  visibility: public
---

A Dutch procedure (Woo verzoek, bezwaar, beschikking, VTH, subsidie, leerplicht) must be built as a case type + flows + schemas + seed data/config, never as procedure-named PHP/JS. A missing capability is built generic, named by what it does (frozen file set, throughput report, term notice), usable by any case type. Protocol adapters for national standards (ZGW, StUF, BRP, KvK, DSO) may be code, preferably in integriq.

**Why:** Ruben, 10 Oct 2026: "the code should be abstract". I measured 240 of dossiq's 1,189 PHP classes named after procedures, and the Woo lanes added ~6,900 lines of Woo PHP in one day, because lane briefs said "build the change's tasks" and the Woo specs were written procedure-first. Nobody had told the lanes the architecture rule.

**How to apply:** every build brief carries this rule (it is in build-openspecs-brief-2026-10-09.md addendum 182-184). Before launching a lane on a procedure-shaped change, say: amend procedure-first specs into a generic capability spec + case-type config. When reviewing a lane report, grep the diff for new classes named Woo*/Bezwaar*/Beschikking*/Vth*; that is the smell. Existing procedure code moves in a separate refactor programme (dec 184). Related: [[the-drawn-boards-are-the-ui-canon]], [[build-the-external-dependency-do-not-park]].

- Decision 185 (10 Oct 2026): unit tests and the coverage guard apply to generic code only. A configured procedure is covered by Newman, Playwright and UI journeys.
- Decision 184: PRs opened before 182 land as they are.
- Decision 187: interfaces are app-neutral, taking ids and plain arrays.
- Package installer (dossiq #3654): `lib/Settings/packages/<id>/package.json`, all-or-nothing, `occ dossiq:package:install`.
- Gate 119 ratchet: [[gate-119-allowlist-entries-match-case-insensitively-in-every-app]].
