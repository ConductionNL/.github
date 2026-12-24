---
name: fleet-iq-renaming
description: "Final app-renaming board (decided 2026-08-21) — every fleet app's new -iq/-inq name, the collision research behind it, and the scheme rule"
metadata:
  node_type: memory
  type: project
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-22T06:53:28.581Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

# Fleet -iq renaming — final board (decided 2026-08-21, rounds 1–4 with Ruben)

Report artifact: https://claude.ai/code/artifact/2fa51084-8f4f-4211-acb2-be43045dd7ca

**Brand architecture:** two families. `Open *` = standards/foundation layer (Open Register, Open Catalogi, OpenWoo; sidecars keep upstream names). `*iq` = end-user apps. Tooling stays descriptive (nextcloud-app-template, nextcloud-vue).

**Scheme rule:** default is the **-iq** suffix on a real word (Portaliq, Keepiq, Dossiq). Exception **-inq**: q replaces the g of an -ing word, ONLY when plain -iq doesn't work — Pipelinq, Shillinq established it; Larpinq, Accountinq, Purchasinq follow. Never break a word to reach the q ("Shelliq" was the anti-example).

## Renames (old → new)
- openconnector → **Integriq** (Connectiq blocked by Garmin Connect IQ; only neighbour integriq.cz, name it in EUIPO screen)
- nldesign → **Thematiq** (thematiq.com was FOR SALE on BrandBucket 2026-08-21 — buy it)
- openbuild → **Buildiq** (screen)
- doriath → **Keepiq** (clean, zero hits; chosen over Vaultiq which has 7 incumbents; ends Tolkien Estate exposure)
- procest → **Dossiq** (double-s, dossier read; Caseiq blocked by caseiq.com; dossiq.se = small Swedish consumer app, different category; single-s Dosiq reads "dose")
- docudesk → **Filinq** (clean; Dociq had 5 incumbents; docudesk.com is an old deskPDF vendor anyway)
- hrmq → **Humaniq** (screen — humaniq.com is a London fintech; Mexican exec-search firm)
- scholiq → **Learniq** (screen; crowded with small LearnIQs, none dominant)
- decidesk → **Decidiq** (screen; Decidim one letter away — risk accepted)
- softwarecatalog → **Stackiq** (StackIQ retired after Teradata 2017 acquisition; Teradata's live mark is "STACKI")
- openanonymiser → **Anonymiq** (clean; Anomiq rejected — evokes anomie/lawless, wrong Greek root)
- larpingapp → **Larpinq** (clean)
- financeq → **Accountinq** (clean — only OCR typos)
- purchaseq → **Purchasinq** (clean)
- planix → **Planninq** (repo `planninq`) — NOT Planiq: Anaplan PlanIQ™ is trademarked in the same planning category. Decided 2026-08-22 after the first rename had already shipped as Planiq.
- app-versions → **Versioniq** (clean; versioniq.com for sale)

## Keeps
Open Register (Dateiq rejected: Date-IQ/German Datei/DataIQ brand), Open Catalogi, OpenWoo, Pipelinq, Shillinq (NOT "Shellinq" — shilling the coin; e-spelling = shell-company read), Hermiq, Portaliq, Launchpad.

## Discontinued (no name)
zaakafhandelapp, deskdesk (was a test app), planix-as-Planix.

## 🔴 Cloudflare: two green deploys that reach nobody (found 2026-08-22)
- **www.conduction.nl**: `CLOUDFLARE_API_TOKEN` was NEVER created (only `CLOUDFLARE_ACCOUNT_ID` exists) ⇒ every CI deploy has failed since ~15 Aug; wrangler aborts. Ruben is creating the token (Pages:Edit). PR checks stay green because the deploy step is skipped on PRs.
- **identity.conduction.nl**: a Cloudflare **Worker** (`identity-conduction`, route in front of the hostname, assets last pushed from RETIRED Codeberg via `.woodpecker.yml`) SHADOWS the GitHub Pages deploy. The `pages` workflow is green on every merge and reaches nobody. Ruben is removing the Worker route so DNS falls through to Pages. 🔑**a green deploy job is not a deployed site — check the live bytes.**

## Rollout status (2026-08-21/22)
- **Phase 1 (display names) — PRs open:** .github#543 (docs.conduction.nl/hydra + full mapping-of-record table), conduction-website#184 (www /apps, /connext, academy, i18n — merge = production deploy), design-system#47 (apps-registry.js name fields + identity.conduction.nl preview). Slugs/URLs/app ids untouched.
- **Phase 2 (repo renames) — EXECUTED:** all 14 GitHub repos renamed (verified against `gh repo list`); old names redirect. fleet-apps.json + app-health repo links synced on the #543 branch. Local `.claude/CLAUDE.md` fleet list updated to new slugs.
- **Phase 3 PILOT MERGED 2026-08-22** (planninq#336): planix→planninq complete through the app id. Recipe documented at `.github` docs/hydra/operations/renaming-an-app.md. What it cost to learn: a per-user-preference migration nobody would have written ([[an-app-id-rename-orphans-per-user-preferences]]), a `.gitignore` glob that swallowed the migration class ([[a-gitignore-substring-glob-swallows-real-source-files]]), an e2e spec that arrived via merge still on the old constant, and 404ing App Store URLs in `appinfo/info.xml`.
- **Phase 3 app-id renames MERGED to development:** planninq (pilot, #336), **humaniq (#142)** — id + namespace + repair steps live. In flight: keepiq #414, filinq #753. Not started: dossiq (work was lost to a /tmp wipe), decidiq, stackiq, thematiq, buildiq, integriq, larpinq, versioniq, anonymiq.
- **Phase 3 remaining apps (NOT done):** app ids (`appinfo/info.xml`), PHP namespaces, `/apps/<slug>` routes, `<slug>.conduction.nl` subdomains/DNS, App Store ids, local workspace dir names, exapp variant repos (openanonymiser-exapp etc.), openregister register slugs, app-config keys. ⚠️A rename is a DATA migration ([[english-code-and-portaliq-owns-message-box]]).


## Phase 3 FULL ROLLOUT decided 2026-08-22
Ruben: "if we renamed the repo's then we must also rename the code and id's" — accepting the ~140-PR rebase follow-up. All 11 remaining apps get the complete app-id rename, not just display names.

🔴 **DO NOT REWRITE ANOTHER APP'S ID — corrected 2026-08-22, my earlier instruction here was WRONG.** I first told the wave to update cross-app ids "since the fleet moves together". A subagent checked reality and refused: only the REPOS were renamed, and each app still declares its OLD `<id>` until its own PR lands. A cross-app reference is a RUNTIME LOOKUP (`isInstalled('docudesk')`, `class_exists('OCA\DocuDesk\…')`, `const X_APP_ID`), and these are duck-typed — pointing one at a name nothing answers to makes the integration **silently no-op**, not error. See [[a-cross-app-id-reference-is-a-runtime-lookup]].
**Rule: each app renames ONLY its own id.** Cross-refs are inventoried per app and move in ONE coordinated follow-up pass after the ids have all landed. That also removes the "whole fleet must upgrade together" constraint — each app is independently installable.
⚠️ Apps declare NO `<dependencies><app>` entries on each other, so NC will not block a mismatched install — it fails silently at the call site instead.

## Loose ends
- ALL names are DECIDED (2026-08-21, incl. keeps and Humaniq/Buildiq/Learniq/Decidiq). Formal EUIPO/BOIP screen (classes 9+42) still advisable as confirmation for the crowded marks before public launch.
- **Handlinq** is fully vetted, zero collisions, currently UNUSED — on the shelf.
- Municiq, Papyriq, Planninq, Ticketinq also verified clean and unused.
- identity.conduction.nl says Pipelinq = recruitment pipeline; app-health says CRM — one is stale.
- Every rename is also a data/reference migration ([[english-code-and-portaliq-owns-message-box]]: property/value renames are data migrations; app IDs, appinfo, release workflows, docs).
