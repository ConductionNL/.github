---
name: forgejo-publiccode-issue
description: "Ruben filed Forgejo issue #15466 (2026-12-01) asking for publiccode.yml findability; Forgejo's AI Agreement means every reply and PR must be human-written"
metadata:
  node_type: memory
  type: project
  hub: hub_programmes
  originSessionId: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6
  modified: 2026-12-01T12:30:15.199Z
  visibility: public
---

Ruben filed https://codeberg.org/forgejo/forgejo/issues/15466 on 2026-12-01 ("problem: Public software on Forgejo instances is hard to find for non-developers"), a step-1 problem issue in his own words, based on the research draft in `~/memcap-work/forgejo-research/forgejo-issue-draft.md` (report: `forgejo-publiccode.md`).

**Why:** ADR-129 (hydra#805) makes code hubs the stores, identified by `publiccode.yml`; code.overheid.nl itself runs Forgejo. The EU OSS catalogue requires `publiccode.yml`.

**How to apply:** Forgejo's AI Agreement (codeberg.org/forgejo/governance AIAgreement.md) forbids AI-written code, issues, PR text and commit messages. Claude may research and summarise maintainer replies, never draft a comment or PR to paste. If maintainers welcome it, a developer hand-writes step (a): recognise and validate `publiccode.yml`; then (b) a push-time flag. A catalogue page or feed is built outside Forgejo. Codeberg account for upstream work is allowed ([[github-primary-codeberg-mirror]]). Upstream `x-conduction` proposal to the publiccode.yml standard is separate open work (ADR-129).

**Step 2, the enhancement proposal (prepared 1 Dec 2026; filing not confirmed in the harvested session, which ended 5 Dec).** Fact sheet, not text to paste: `~/memcap-work/forgejo-research/forgejo-enhancement-notes.md`. Forgejo splits a feature in two issues: step 1 the problem, step 2 the solution, where `problems` takes only existing issue numbers (#15466). Advice: propose A (recognise and render the file, like `CITATION.cff`) and B (store fields at push, filter in repo search, like the language filter) together, as two PRs, A first; only B answers #15466. B needs its own indexer with a backfill. Expect the objections that stopped licence detection (Forgejo PR #5564, closed twice): automatic detection, legal concern, test coverage, rebases. Ruben still had to decide who writes the code by hand.
**Evidence worth reusing:** code.overheid.nl runs Forgejo, and 24 of its 239 non-empty repos had a `publiccode.yml` on 1 Dec; the EU OSS Catalogue requires the file; openCode.de builds its directory from it. No reliable figure exists for duplicated public software, so do not quote one.
**ADR-129 does not need a Forgejo change:** publiccodeyml/publiccode-crawler has scanned Forgejo since April 2026.
