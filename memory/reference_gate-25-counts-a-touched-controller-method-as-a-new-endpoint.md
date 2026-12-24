---
name: gate-25-counts-a-touched-controller-method-as-a-new-endpoint
description: "Hydra gate-25 (contract-coverage) flagged two keepiq team-folder endpoints as new on a PR that left routes.php unchanged, because the PR edited those controller methods; it also reports EMPTY SCOPE when no controller changed."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

keepiq #1104 (428 refusals), 2026-10-04: gate-25 listed `members` and `approveJoin` as new endpoints without contract tests. `routes.php` was untouched; the PR had only edited those methods. The gate scopes by changed controller methods, so a pre-existing endpoint with no contract test becomes this PR's finding the moment anyone touches it. Fixed honestly by calling both methods from the existing controller test with real assertions and a refusal case each.

Other gate-25 behaviour seen in the same programme:
- `[gate-25] contract-coverage: EMPTY SCOPE` on Go-only or workflow-only PRs: it checked nothing, and says so; not a pass.
- A route added in a fallback route table (`dashboard#catchAll`, the SPA page) counted as a new public endpoint; a reasoned `@contract exclude` on the method cleared it. Keep the waiver on one line: the gate may read only the tag's first line.
- To prove a waiver works, run the gate against the commit BEFORE the route existed; run against a base that already has it and the gate finds "no new endpoint" and tests nothing.

**How to apply:** when gate-25 names an endpoint you did not add, check routes.php in the diff first; if unchanged, add the missing contract test rather than a waiver.

Related: [[an-exemptions-reason-is-a-testable-claim]]

- 15 Oct 2026, dossiq train 5 (#3855): gate-25 counts only `#[PublicPage]` and `#[NoAdminRequired]` endpoints; `#[AuthorizedAdminSetting]` routes are never in scope. It accepts the method NAME appearing in any test file as cover.
- `emailTemplate#listTemplates` passed only because the name appeared in two VTH test files. When #3791 deleted those files, the endpoint surfaced on an unrelated train.
- When a PR deletes test files, expect gate-25 to name endpoints those files covered by accident.
