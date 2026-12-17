---
name: appstore-audit-2026-07-07
description: Nextcloud App Store fleet audit 2026-07-07 — 17 published/14 not; 16 fix PRs opened (icons/codeberg-links/real-screenshots). Store only refreshes on new release.
metadata:
  node_type: memory
  type: project
  originSessionId: bcfa9e2e-b7d1-4979-8bae-f7c2301be5bd
  hub: hub_programmes
  visibility: public
---

**Fleet App Store audit (apps.nextcloud.com)** — 2026-07-07.

## Findings
- 31 apps have info.xml; **17 published, 14 not**. Store `authors` field = Conduction, BUT store **Owner** (the uploading account, NOT in the API JSON — scrape the app page) is **personal for all 17: a colleague's account for 16, Ruben's for openregister**. Ownership is NOT clean → needs store-side "Transfer ownership" to a Conduction account. (Earlier I wrongly called this clean by reading `authors`; always check the page's Owner field.)
- **Store-render mechanic (verified 2nd pass)**: store serves `app-store.svg`/screenshots LIVE from each repo's **`main`** branch, but the metadata (screenshot list/description/links) is FROZEN at release time. Cobalt icons live on `development`, `main` still serves old `#4376FC`/`#0082C9` for openregister/openconnector/pipelinq/procest/larpingapp/softwarecatalog/nldesign/opencatalogi/openbuild(square)/zaakafhandelapp; decidesk `main` has NO app-store.svg (broken). So the metadata PRs are invisible until merge→`main`→**new release**. Real captured screenshots also exist under `docs/static/screenshots/` + `docs/screenshots/` (journeydoc/ADR-030), not just `img/screenshot-*.png`.
- Tracking issue: **hydra#88** (merge 16 PRs → dev→main → re-release → transfer ownership). Status doc: `apps-extra/APPSTORE-STATUS-2026-07-07.md`.
- Icons: all published store icons cobalt `#21468B` 512² **except zaakafhandelapp** (old `#4376FC`). hermiq/portaliq/petstore/app-template carried generic `#0082C9` 200² template placeholder.
- **Most "screenshots" were the app-store.svg icon reused**, OR dead `img/screenshot.png` refs (mydash/nldesign/openregister 404). BUT real `img/screenshot-*.png` already exist in most repos — just not wired into info.xml.
- Codeberg is now canonical origin for 16 app repos (only openbuild+scholiq already exposed codeberg on store). Real codeberg names differ from GitHub: **launchpad**(not mydash), **larpingapp**(not LarpingNextApp), **softwarecatalog**(not SoftwareCatalogus) — larpingapp/softwarecatalog info.xml pointed at 404 codeberg slugs.
- n8n-nextcloud info.xml website/bugs/repository pointed at **openregister** (copy-paste bug).
- Stale store descriptions (zaakafhandelapp/softwarecatalog) are already-fixed-locally; only a **new release** surfaces them.

## Fixes shipped (16 PRs, worktree→branch→PR, fix/appstore-metadata)
Codeberg (base development): zaakafhandelapp#46, openregister#310, openconnector#115, opencatalogi#100, pipelinq#354, procest#171, docudesk#163, larpingapp#55, softwarecatalog#75, nldesign#35, launchpad#131, shillinq#373, doriath#56, hermiq#25, portaliq#22. GitHub: n8n-nextcloud#2 (base main).
- Edits: github→codeberg links (website/bugs/repository/documentation), dropped github-only `<discussion>` (no codeberg equivalent), wired real screenshots, recolored zaakafhandelapp icon, rebuilt hermiq/portaliq icons on cobalt hexagon.

## Gotchas
- **Codeberg PR anti-spam**: identical PR titles → "posted 2 similarly named issues in the last hour: rate limited". Use UNIQUE per-repo titles.
- Codeberg push OK unspaced; PR-create needs ~12s spacing + unique titles.
- apps.nextcloud.com API `/api/v1/apps.json` (29MB) 302s intermittently — retry with backoff; use max-semver incl. beta for true "latest" (releases[-1] is array-order, misleading).
- gh push to github needs `git -c credential.helper='!gh auth git-credential'`.
- info.xml screenshot URL form: `https://codeberg.org/Conduction/<repo>/raw/branch/main/img/<file>`. All repos have `main`.

## Remainder (needs release/store-side, not code)
- **Store only refreshes on a new signed release** — these PRs won't change live store until each app publishes. Descriptions/screenshots surface then.
- doriath/shillinq/decidesk/app-versions genuinely lack real screenshots (only icon) — need captures.
- Publishable-but-unpublished real apps: **planix** (ready), hermiq/portaliq (after icon PR), hrmq (early, github).
- petstore/app-template should stay unpublished (demos). openklant/opentalk/openzaak/valtimo = Python ExApps (different publish path).
- larpingapp/opencatalogi description bodies still contain OpenCatalogi/.github markdown links (copy-paste leftover) — not fixed.
