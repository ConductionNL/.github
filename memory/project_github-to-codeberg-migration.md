---
name: github-to-codeberg-migration
description: 2026-05-29 GitHub→Codeberg repo migration; in-content reference retargeting state + remaining work
metadata:
  node_type: memory
  type: project
  originSessionId: 18098cb7-4664-4cef-a218-a927f9b4a450
  hub: hub_programmes
  visibility: public
---

Conduction relocated repos from `github.com/ConductionNL` (org) to `codeberg.org/Conduction` (note org rename **ConductionNL → Conduction**, repo slugs unchanged).

**Migration is ONGOING — local origins flip from github→codeberg over time, so re-derive `git remote` per session (don't trust an old snapshot).** As of 2026-05-29 mid-session: **31 codeberg-origin, 15 github-origin** locally.
- **31 apps on codeberg origin**: the 26 core apps PLUS openklant/opentalk/openzaak/valtimo (these flipped DURING the session — initially github, so passes a–c MISSED them; they still carry ~5–8 stale github.com/ConductionNL refs each, needs the a/b/c sweep). Codeberg org also has conduction-components, woo-website-template-apiv2, tiny-test (42 repos total).
- **15 still on github**: Softwarecatalogus(VNG ext), SovereignWorkplace, concurrentie-analyse(market-intelligence), conduction-theme, conduction-website, ggm-openregister, govapp(ext), keycloak-nextcloud, n8n-nextcloud, open-webui-nextcloud, openwoo-app-website + stale misconfigs `data`/`openspec`/`timetracking`/`wbso` (→ ConductionNL/LarpingNextApp.git). Leave until they flip.

**Done (committed straight to each repo's current branch, no PRs, no Co-Authored-By):**
- (a) **App metadata** — all `appinfo/info.xml` + `package.json` github.com/ConductionNL → codeberg.org/Conduction; `<screenshot>` raw URLs rewritten to `codeberg.org/Conduction/<slug>/raw/branch/<br>/...` (branch verified per-repo, mostly main, decidesk=beta).
- (b) **READMEs** (23) — links + clone URLs swapped; LICENSE badge href → `/src/branch/main/LICENSE`; release badge → shields gitea `img.shields.io/gitea/v/release/Conduction/<R>?gitea_url=https%3A%2F%2Fcodeberg.org`; CI badge → Woodpecker `ci.codeberg.org/api/badges/Conduction/<R>/status.svg` (user chose "accept empty for now"). `/blob/<br>/` → `/src/branch/<br>/` for any doc links.
- (c) **Docusaurus configs** (22 files/21 repos) — navbar+footer href → codeberg, `label: 'GitHub'` → `'Codeberg'`, `editUrl` `/tree/<br>/`→`/src/branch/<br>/` (nextcloud-vue used `/edit/`).
- (d) **nextcloud-vue manifest `$schema` URL** (61 files/18 repos) — `raw.githubusercontent.com/ConductionNL/nextcloud-vue/main/` → `codeberg.org/Conduction/nextcloud-vue/raw/branch/main/` (both v1+v2 schema resolve 200 on codeberg; github 404). nextcloud-vue's own 33 files incl. schema `$id`, CLI codemod `updateSchemaField.js` (single `V2_SCHEMA_URL` const, no detection logic), fixtures+test assertions all swapped consistently → `npm test` 644/644 PASS. Codeberg raw URL form = `/raw/branch/<branch>/<path>`.

**Remaining / open:**
- **DONE 2026-05-29: openklant/opentalk/openzaak/valtimo swept** (metadata+README, Conduction-only refs; opentalk commit b328814 was on DETACHED HEAD → preserved on branch `chore/codeberg-refs`). **Seed-data url-stopgap applied** to 5 files (softwarecatalog/opencatalogi/openregister/docudesk×2): `sourceType github→url` + `sourceUrl`→codeberg raw + removed vestigial `github{}` block (verified: OR `SyncConfigurationsJob` `url` case = plain `httpClient GET sourceUrl`; sourceType enum = github/gitlab/url/local). exapps/README example URL also retargeted.
- **FULL-FLEET SWEEP DONE 2026-05-29:** every `github.com/ConductionNL` + `raw.githubusercontent.com/ConductionNL` + `img.shields.io/github/...ConductionNL` ref retargeted to codeberg across ALL ~27 codeberg-origin repos (~1900 refs, 1000+ files): host swap, raw→`/raw/branch/`, Gitea path forms `/blob//tree/`→`/src/branch/`, `/pull/`→`/pulls/`, release badge→shields gitea, CI badge→Woodpecker, docusaurus label→Codeberg, `organizationName`→Conduction. Commits local on each repo's CURRENT branch (not pushed).
- **ONLY 5 intentional exceptions remain (correct to keep as github):** app-versions ×2 (GithubSearch/PrivateDiscoveryTest fixtures = github-as-data-platform feature), hydra ×2 (the migration spec prose + git-rewrite scenario where github URL is the subject), nextcloud-vue ×1 (github.com/sponsors/ConductionNL — no Codeberg Sponsors; + CnSuggestFeatureModal github issue-template deep-link = functional).
- **CAVEAT — branch churn:** concurrent "wave-12" security work + the ongoing migration switched branches under the sweep; some sweep commits landed on branches later switched away (e.g. planix `4dfded4`, nextcloud-vue `e73a4911` on fix/wave-12, hydra `383c673` on cleanup/hydra-codeberg-final). Re-swept on current branches where detected. **A final reconciliation/re-sweep is warranted once wave-12 + migration settle** (re-run the fleet grep).
- **Detached-HEAD commits preserved on branch `chore/codeberg-refs`:** opentalk (b328814), tilburg-woo-ui (cc9b381) — check them out to keep.
- 12 repos still github-origin (don't touch): Softwarecatalogus(VNG ext), SovereignWorkplace, concurrentie-analyse, data, ggm-openregister, govapp(ext), keycloak-nextcloud, n8n-nextcloud, open-webui-nextcloud, openspec, timetracking, wbso.
- **OR engine issue to file** (no codeberg token available locally — tea/CODEBERG_TOKEN absent): "Add Codeberg/Gitea/Forgejo source type to configuration sync" on codeberg.org/Conduction/openregister.
- **softwarecatalog seeded-data sync = blocked by OR engine, NOT a URL swap.** `softwarecatalogus_register.json` `x-openregister` block has `sourceType:"github"` + a structured `github:{repo:"ConductionNL/opencatalogi", branch:"master", path:"apps-extra/opencatalogi/lib/Settings/publication_register_magic.json"}` descriptor (+ 32 `@self.configuration` URL refs to the same dead path). OR's `SyncConfigurationsJob` fetches sourceType `github` via `GitHubHandler` (github API/raw from the github{} block), NOT the sourceUrl string — so swapping the URL alone does nothing. OR supports source types **github / gitlab / url** only (handlers in `openregister/lib/Service/Configuration/`: GitHubHandler, GitLabHandler, FetchHandler); **NO codeberg/gitea/forgejo support anywhere in OR**. Correct files DO exist on codeberg (opencatalogi `lib/Settings/publication_register.json` = 200; `_magic` suffix + `apps-extra/` prefix are legacy monorepo naming, now gone). PROPER FIX = structural: `sourceType:"github"→"url"`, `sourceUrl`→codeberg raw, drop/ignore `github{}` block. That's a functional seed-sync change (currently 404/broken anyway) — confirm + ideally runtime-test before applying. SAME pattern in `openregister/lib/Settings/n8n_workflows.openregister.json` and likely other seed files fleet-wide.
- Other source refs not yet swept: PHP/JS hardcoded URLs, design-system `app-downloads.json`, CHANGELOG auto-gen links, app-versions GithubSearchDiscoveryTest (= a real GitHub-source feature, do NOT retarget).
- **CI/CD workflows** excluded by decision (Codeberg runs Woodpecker, not Actions).
- **No Woodpecker CI + no releases on Codeberg yet** → release/CI badges render empty until configured.
- **3 dead screenshot.png assets** (mydash, nldesign, openregister) were 404 on github too; repointed to codeberg canonical path but the PNG still needs committing to render.
- Gitea release shields endpoint = `gitea/v/release` with `gitea_url` param; verified renders when releases exist.
