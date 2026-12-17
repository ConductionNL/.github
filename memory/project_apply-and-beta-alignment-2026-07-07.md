---
name: apply-and-beta-alignment-2026-07-07
description: 2026-07-07 apply/validate/e2e of 112 session OpenSpec changes (21/21 apps durably gated on worktree branches) + beta cross-surface alignment (product/docs/code) of 20 apps; report SESSION-SUMMARY-2026-07-07.md
metadata:
  node_type: memory
  type: project
  originSessionId: 6868d2a4-2c24-4b3d-8cc4-ca4d409bca54
  hub: hub_history
  visibility: public
---

# Apply + Beta Alignment 2026-07-07

Report: `apps-extra/SESSION-SUMMARY-2026-07-07.md`. Audit: `apps-extra/BETA-ALIGNMENT-AUDIT-2026-07-07.md`.

## Apply/validate (goal 1)
- All 112 session OpenSpec changes pass `openspec validate --strict` (gotcha: strict wants MUST/SHALL on the FIRST physical line of a Requirement body).
- 21/21 code-bearing apps APPLIED + gated (phpcs/phpstan/psalm/phpmd + phpunit + vitest/build) on DURABLE git-worktree branches (committed locally, NOT pushed — user's per-app merge step). Suites green (opencatalogi 1102, openconnector 425, pipelinq 1515, ncvue 3814/+10, decidesk 774, etc.).
- GOTCHA that cost hours: scratchpad worktrees are VOLATILE (wiped on restart) — 3 apps' uncommitted work was lost. FIX: agents must `git worktree add` under gate19-worktrees/ or .claude/worktrees/ AND commit-per-change to a local branch (survives restart). Environment hit repeated usage-limit/rate-limit/process-restart; resume-from-transcript works.
- e2e = infra-gated: Playwright specs authored + unit/build everywhere, but live browser e2e needs per-app isolated instances (no-deploy-to-shared + worktree isolation) — deferred honestly in every app.

## Beta alignment (goal 2, user: align text/icons/features across code + product + docs)
- 4 surfaces per app: appinfo/info.xml + src/manifest.json ↔ conduction-website/src/pages/apps/<app>.mdx (+ i18n/nl) ↔ <app>/docs/. Wrote <app>/openspec/changes/beta-surface-alignment/ per app.
- **HEADLINE: product pages were FULL of fabricated features** (zero code) — removed fleet-wide. Worst: docudesk WCAG-AAA/PDF-UA gov-procurement claim; openconnector GraphQL/Kafka/DB/LLM connectors; zaakafhandelapp citizen-portal/DigiD; scholiq 12 edu-protocols; portaliq "owns DigiD/eHerkenning edge". decidesk was the inverse (under-claimed real eIDAS/proxy-vote). Alignment is vs main-HEAD (shippable now), NOT the unmerged apply branches.
- hermiq + portaliq wired as TECHNICAL CORE (user directive): both on /apps (apps-catalog.js + AppGlyph monogram HQ/PL + /apps/<app>.mdx) AND /connext (PlatformDiagram family:'core'); docs at <app>.conduction.nl.

## CRITICAL beta blockers surfaced (user decisions)
1. 13 apps declared <licence>agpl</licence> but are EUPL-1.2 — fixed in info.xml; source-file SPDX headers still AGPL in some (separate sweep).
2. zaakafhandelapp: docs say DEPRECATED (superseded by Procest/Pipelinq) but sold Stable v2.0 + still Core in CLAUDE.md — drop from beta or un-deprecate?
3. launchpad app-id SPLIT: info.xml id=mydash + occ mydash:* vs Application::APP_ID=launchpad + OCA\LaunchPad + launchpad_* tables (2 unfinished rename commits) — migration risk.
4. hrmq no docs site; new product pages + docs need DEPLOY (source ready) + app-store publish (show "Coming soon" until in app-downloads.json).
5. unstable version strings docudesk/nldesign/launchpad; docusaurus-preset apps-registry.js missing hermiq/planix/hrmq (upstream follow-up).

## Live browser e2e (goal 3 — RAN, localhost:8080, 18 apps + openregister)
Real browser smoke pass (admin/admin) + 1 functional flow. Tests DEPLOYED main-HEAD (NOT the session's applied worktree branches — those need per-app deploy). 12 clean (opencatalogi/pipelinq/procest/shillinq/hermiq/portaliq/scholiq/openbuild/hrmq/petstore/zaakafhandelapp/openregister; doriath vault-lock OK). REAL BUGS found on shipped apps:
- FLEET: GET /api/preferences/support-dialog-seen 500/503 on openconnector/docudesk/doriath (shared AppHost support-dialog endpoint broken).
- decidesk + softwarecatalog: /apps/<app>/ 404, app frame does NOT load (bare NC shell).
- larpingapp: object types character/event/item/player not registered in store -> all data fetches fail on mount (registers not imported; OR Repair-step gotcha).
- launchpad: /apps/mydash/api/manifest 404 -> LIVE PROOF of the mydash->launchpad app-id split (manifest that drives UI never loads).
- petstore Categories: loads 6 rows but cells all "—" + blank headers (field/column mapping; ADR-011 titles).
Log: apps-extra scratchpad e2e-results.md; summary in SESSION-SUMMARY-2026-07-07.md.

## Next
User reviews/merges the 21 apps' durable branches per-app; deploy conduction-website + docs; resolve the 5 portfolio decisions above; fix the 5 live e2e bug classes (esp. decidesk/softwarecatalog 404 + launchpad mydash manifest).
