---
name: nextcloud-tables-maintainer-preferences
description: "What nextcloud/tables maintainers (blizzz, enjeck, jancborchardt) want in issues and PRs, learned from #3092-#3100, #3128, #3229, #3135 (Oct-Nov 2026): ids not uuids in daily routes, immutable slug, one behaviour per PR, JSON as text, permission on route AND service, questions with options."
metadata:
  node_type: memory
  type: reference
  hub: hub_programmes
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-12-16T15:34:43.078Z
  visibility: public
---

Learned from the maintainers' comments on Conduction's upstream issues and PRs (harvested 1 Dec 2026):

- **Ids, not uuids, in everyday routes.** Uuids only for import, export, deployment, discovery, on dedicated endpoints under the permission middleware; keep them out of core services (blizzz on #3093 and #3229).
- **`slug`, immutable**, never reuse `technical_name` (the old mutable property) for new per-application names (#3094, #3302).
- **One behaviour per PR.** Unrelated behaviour changes get their own PR; "keep changes minimum" (enjeck #3092, blizzz #3229 and #3135).
- **JSON in a text column**, never the DB JSON type; queried data gets its own column (blizzz #3099).
- **Permission on the route attribute AND in the service**, tested with readers; a `typeParam` read from the request can be steered (blizzz's #3135 review, 30 Nov).
- **Writes and portability:** benchmark write cost of new indexes; Oracle `''` is NULL (backfill, then NOT NULL, then index); bump info.xml with every migration.
- **Deletes in one transaction**; remnants via a one-time repair step after upgrade, not a cron cleanup (blizzz #3100).
- **Design (jancborchardt #3099):** Nextcloud components, no new terms ("Start page" -> Home/Dashboard), checkmark not floppy, no view/edit jump; mobile asked by Aveyron-RetD.
- **Ask concrete questions with options**: those issues got answers in days; 17 of 26 without one got no maintainer reply.
- **Volume overwhelms them.** After 63 issues went up at once (2 Dec 2026), enjeck on #3419: "too much information and way too confusing ... what should I focus on right now?" Ruben's answer (3 Dec): we prepare all issues in one go to speed up, refine them ourselves first (Ruben, Remko, Robert), and ping a maintainer on Talk per issue once it is ready. Never ask maintainers to refine a batch; point them at the open PRs in merge order.
- **No throwaway regression tests for one-off migrations.** On #3509 (16 Dec 2026) blizzz asked to remove a SQLite test that built its own schema: "brittle ... not providing value after this PR is merged". Prove a migration fix in CI once, then drop the test and say so in the PR text.
- The PR description must match the code exactly; blizzz checks claims (a test named in the description that did not exist).

Applied to the Issues-3 drafts on 1 Dec 2026 (brief `~/tables-dev/upstream-prs/drafts-lessons-1dec.md`). Related: [[tables-project-management-lives-in-conduction-nextcloud]], [[nextcloud-tables-comments-need-no-assisted-by-footer]].
