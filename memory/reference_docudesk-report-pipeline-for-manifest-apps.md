---
name: docudesk-report-pipeline-for-manifest-apps
description: How a pure OpenBuild manifest app generates DocuDesk PDF reports (listRefs + api-call payload/download) — built + E2E-verified 2026-07-23/24 for spectr app reports
metadata:
  node_type: memory
  type: reference
  originSessionId: 77f464f5-fc3a-4a28-8a74-cd276288495d
  modified: 2026-07-24T09:57:03.029Z
  hub: hub_platform
  visibility: public
---

Pure-manifest apps can now generate per-object PDF reports via DocuDesk — built for spectr AppDetail ("Generate report (PDF)" headerAction, E2E-verified: click → 200 application/pdf 67,927B → browser download + toast).

**The pipeline (3 pieces, all on their repos' main lines):**
1. **DocuDesk `listRefs`** (dd PR#326+#328, dev): `POST /apps/docudesk/api/documents/generate` body = `{templateId, dataRefs:[{register,schema,id}], options:{format:'pdf', listRefs:[{register,schema,filter,limit,order,as}]}}` → each listRef becomes an ARRAY in Twig context (precedence dataRefs < listRefs < adHocData; ≤10 lists, limit cap 500, scalar filters only). 🔥 `searchObjectsBySlug()` NEVER checks object-source → returns empty on DBAL registers; the working OR path is `setRegister()/setSchema()` + `searchObjectsPaginated()` (same as ObjectsController::index).
2. **nc-vue api-call polish** (ncvue PR#524, beta 7cdeaaf3): action gains `payload` (DEEP token resolution — nested dataRefs/listRefs with `@objectId` work; unresolved required tokens BLOCK with error toast), `download:true` (blob + Content-Disposition filename), `filename`. 🔥 `resolveFilterValue` only substitutes EXACT full-string tokens — `"report-@object.slug"` inline does NOT resolve in payload values (use exact `"@object.slug"`); the URL resolver (`interpolateUrlTokens`) DOES do inline. Legacy `params` stays shallow.
3. **Template**: DocuDesk template `spectr-app-report` (id d344dd9f-1076-4304-90a0-2b128f0f5436, namespace `spectr`), sandboxed Twig/HTML→mPDF; mirrored in spectr repo `docs/report-template-spectr-app-report.html` (docudesk object = source of truth). ⚠️ template `format`/`orientation` fields = mPDF PAGE size (A4/P), NOT output format (that's `options.format` on generate).

**Spectr action** (manifest AppDetail `config.headerActions`, spectr PR#9 52104d0): api-call POST with dataRefs apps/@objectId + 4 listRefs (v-app-market/v-price-comparison/v-app-competitors/v-app-features filter app_id=@objectId), download:true.

**✅ Deploy debt CLOSED (07-24)**: nc-vue **1.0.0-beta.219 published** (manual fallback, beta CI dormant; version-bump PR#526) + openbuild PR#9 (`^beta.219` lockstep, v0.7.7) merged and properly deployed. 🔑 the SERVED openbuild (openregister/custom_apps/openbuild) is NOT a git checkout — plain bind-mounted tree gitignored by openregister; deploy via docker cp from the merged tree + chown www-data, never git ops there.

**✅ Charts CLOSED (07-24)**: `template-charts` implemented (dd PR#334) — pure-PHP `ChartSvgRenderer` (bar/line/pie; horizontal/donut as options) + `TableHtmlRenderer`; Twig `chart()`/`data_table()` sandbox-allowlisted; 20-charts cap; warnings channel into generation warnings; 43 tests. mPDF embeds SVG as vector Form XObjects (verified in decompressed PDF streams). spectr report chart-enriched (TAM/SAM/SOM bar + top-10-competitors hbar, template PUT + mirror spectr PR#10). Final E2E: 70,129B PDF, 200, via released bundle.

**✅ Output destinations + bulk retention CLOSED (07-24, dd PR#335 cd9b6fc4)**: `options.output={mode:'return'|'files'|'both', targetPath?}` — files→`DocuDesk/<namespace>/` JSON {fileId,path}; both→binary + `X-Docudesk-File-Id/Path` headers; async bulk REQUIRES mode files (else 400), stores per-job folder `<targetPath>/<jobId>/`, jobStatus returns per-object fileId/path (12-object job live-verified via `occ background-job:execute`; `background-job:list` broken by unrelated app). fileId also in generatedDocument audit. Spectr button → mode 'both' (spectr PR#11): click → download + `DocuDesk/spectr/procest.pdf` in Files. ⚠️ correspondence path untouched (independent impl); listRefs still unwired in bulk. 🔥 agent incident: `occ maintenance:repair --include-expensive` STUCK maintenance=true → whole-instance 503 (self-caught); keep repair off the allowed list.

**✅ Report v3 (07-24, spectr PR#12/#13/#14)** after mgmt PDF review: paid-only medians in v_price_comparison_base (free-€0 rows were zeroing medians — procest paid median €19.90), star-order fix (COALESCE; Postgres DESC = NULLS FIRST had emptied the chart), + new query-backed schemas `app-market-evaluations` (5038 — English description+evaluation for ALL 21 offering apps, opus-written from DB numbers), `v-app-feature-gaps` (5039), `v-app-categories` (5040), `v-app-coverage-summary` (5041), `v-tender-award-prices` (5042 — 1,390 real awards; winner/org/annualised €; `org_employee_estimates` 33 orgs source-backed → **€/employee/yr from real transactions**). Template v3: About/evaluation, methodology box, glossary (TAM/SAM/SOM/fraction/effective-cost), coverage donut, canonical-categories table, core must-gaps table, real-awards table, quote-only fallbacks. Verified procest (94.5KB PDF) + openwoo (quote-only degradation) + real button click. ⚠️ follow-ups: tender_awards has appeals-body rows conflated as vendors (ÚOHS/ÚVO — cleanup); gaps empty-state misleading when app has NO category mapping; ~4,600 github-commit noise rows in procest canonical_features.

**DocuDesk gaps still open**: native docx merge (`office-template-authoring` 0% — also blocks docx charts), no MCP tool (hermiq can't trigger), OpenConnector data-source binding spec'd but unbuilt, `nc_image()` descoped, chart i18n + author docs pending, correspondence output-modes. **Fleet-rollout-ready** for the PDF path incl. Files storage + bulk. [[spectr-appdetail-competitive-widgets]] a private note
