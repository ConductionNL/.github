---
name: app-health-page-is-the-fleet-list-of-record
description: docs.conduction.nl/hydra/operations/app-health is the SINGLE SOURCE OF TRUTH for which apps exist, which are deprecated, and which are being renamed. Source lives at ConductionNL/.github docs/hydra/operations/app-health.md. Never rebuild the fleet list from memory or from CLAUDE.md.
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  visibility: public
---

**URL:** https://docs.conduction.nl/hydra/operations/app-health/
**Source:** `ConductionNL/.github` → `docs/hydra/operations/app-health.md`
(the repo behind docs.conduction.nl — see [[conduction-doc-sites-www-vs-docs]])

🔑 **THIS PAGE IS THE LIST OF RECORD.** Active apps, deprecated apps, the rename
mapping, and the excluded-with-a-reason list all live there. Read it before any
fleet sweep; do NOT reconstruct the roster from CLAUDE.md, from `gh repo list`,
or from memory.

🔴 **WHY IT EXISTS: A HAND-MAINTAINED LIST OMITTED SEVEN LIVE APPS.** `hermiq`
alone carried ~1,184 gate findings and went unmeasured because no list named it.
`planix` surfaced the same way — its Code Quality workflow had produced **zero
jobs since 2026-08-12** and nobody knew, because an app missing from the list is
invisible to every sweep.

🔑 **DEPRECATED APPS STAY ON THE PAGE.** A deprecated app dropped from the
dashboard becomes an app nobody measures — the exact failure the page prevents.
Red on a deprecated row is INFORMATIONAL: check whether the work is wanted
before spending effort greening it. As of 2026-08-18: **planix** and
**zaakafhandelapp** are deprecated. (planix is the app I spent a night taking
from 16 failing gates to 4 — worth knowing the status BEFORE that kind of push.)

## Renaming — both names live in the wild during a rename

| Old | New | Status |
| --- | --- | --- |
| `mydash` | **`launchpad`** | done — old repo archived |
| `scholiq` | `Learniq` | planned |
| `nldesign` | `Themiq` | planned |
| `hrmq` | `Humaniq` | planned (user says "hrm"; the repo is `hrmq`) |
| `decidesk` | `Decidiq` | planned |
| `larpingapp` | `Larpiq` | planned |
| `openbuild` | `Buildiq` | planned |

⚠️ **Until a row reads *done*, the OLD name is what resolves** — badges, `gh`
commands, repo URLs. Do not "helpfully" use the new name early.

⚠️ **A RENAME IS A DATA MIGRATION**, not a find-and-replace: the id appears in
`appinfo/info.xml`, route names, OpenRegister register slugs, app-config keys,
and every object already written under the old id. See
[[english-code-and-portaliq-owns-message-box]] — a property or value
rename is a migration — and [[a-rename-must-reach-bare-identifier-keys]].

⚠️ **A `development` BADGE IS NOT THE `development` BRANCH.** GitHub renders
`?branch=X` as the newest run on that branch WHATEVER THE EVENT, and a PR whose
HEAD is `development` (the dev→beta promotion) counts. Measured 2026-08-18:
hermiq, openconnector, pipelinq and scholiq all showed `push success` beside
`promotion-PR failure` on the same day. Filter by event before believing a badge:
`gh api ".../runs?branch=development&event=push&per_page=5"`.

Related: [[conduction-doc-sites-www-vs-docs]] ·
[[a-workflow-that-never-started-is-not-a-failing-job]]
