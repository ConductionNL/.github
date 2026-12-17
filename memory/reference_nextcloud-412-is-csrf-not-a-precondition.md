---
name: nextcloud-412-is-csrf-not-a-precondition
description: Newman got 412 on every planix API call. Not a missing seed and not an app precondition — Nextcloud's CSRF rejection, because the collection never sent OCS-APIRequest. Behind it, an undefined Postman variable passed through literally and failed format:uuid.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

planix, 2026-08-17. 14 assertions failing, every request `412 Precondition
failed`. I read "Precondition" as a precondition about DATA and added a seed.

🔑 **THE SEED THEN RAN PERFECTLY AND NOTHING CHANGED.** `registers OK`,
`schemas OK`, `objects/planix/project probe -> 200`, and still 412 on every
call. That disproof is what forced the real diagnosis.

🔑 **TWO FACTS LOCATED IT IN ONE MINUTE:**
1. **Nothing in `lib/` emits 412 at all.** The app's own `CODE_UNAVAILABLE`
   maps to **503**. So the status was not the app's.
2. **The collection sent only `Content-Type`.** It already had collection-level
   basic auth — credentials were never the issue. Without **`OCS-APIRequest:
   true`**, Nextcloud treats an authenticated API call as a browser request
   missing its `requesttoken` and rejects it. docudesk's working collection
   sends `Authorization` + `Content-Type` + `OCS-APIREQUEST`; planix's sent one
   of three.

🔑 **THE SHAPE WAS THE TELL: *EVERY* REQUEST FAILING IDENTICALLY IS TRANSPORT,
NOT STATE.** Per-endpoint state produces per-endpoint failures. A uniform status
across unrelated endpoints means the request never reached the handler. Check
`grep -c PRECONDITION lib/` before theorising about data.

🔴 **SECOND DEFECT, MASKED BY THE FIRST**: once 412s cleared, task creation
returned **400**. `project_id` was referenced by every task POST and **defined
nowhere** — not a collection variable, not set by any script. **Postman passes
an unresolved `{{var}}` through LITERALLY**, so the schema rejected it on
`format: uuid`. Fixed by binding it to a UUID the seed provisions.
⚠️ Fixing one layer reveals the next; failures went 14 → 12 → 0, not 14 → 0.

⚠️ **A STALE VENDORED `scripts/coverage-guard.php` REPORTS A CAPABILITY
COMPLAINT, NOT A COVERAGE VERDICT** — 59 lines vs the canonical 434, "predates
merge-base comparison". It only surfaced on a PR: a `workflow_dispatch` run has
no merge base, so the step SKIPS. **A dispatch run and a PR run do not measure
the same thing.** Once canonical it gave a true verdict and correctly caught 6
untested statements I had added.

Related: [[an-expression-of-a-pattern-matches-the-pattern]] ·
[[a-workflow-that-never-started-is-not-a-failing-job]]
