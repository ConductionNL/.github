---
name: mail-demo-reinstated-2026-06-12
description: Mail demo (GreenMail + OR mail sidebar) reinstated 2026-06-12 + new mailObjectTemplate create-from-email feature (lead/invoice) — WORK UNCOMMITTED in 4 repos
metadata:
  node_type: memory
  type: project
  originSessionId: 1c8ba10f-dcac-4166-90b6-e2c448596c11
  hub: hub_programmes
  visibility: public
---

Mail demo reinstated on the dev env (2026-06-12) + extended with "pass email to shillinq/pipelinq".

**Runtime state (rebuilt, not persisted in compose):**
- GreenMail started via `.github/docker-compose.yml --profile mail` → container `conduction-greenmail` on `conduction-network`, manually bridged: `docker network connect --alias greenmail openregister-network conduction-greenmail` (needed again after greenmail recreate).
- Seeds run: `.github/docker/mail/seed-mail.sh` (12 mails), `seed-pim.sh`, `openregister/docker/mail/seed-cases.sh http://localhost:8080 admin admin 17 85 92` (auto-discovery FAILS — script matches `identifier`, API returns `slug`; pass explicit IDs).
- Mail app 5.9.2 installed MANUALLY (appstore disabled + custom_apps not www-data-writable → `occ app:install` fails): tarball from github nextcloud-releases → extract to custom_apps → `occ app:enable mail`. Mail account id 1 = admin → behandelaar@test.local @ greenmail:3143/3025 (account id 1 matches the sidebar's hardcoded accountId fallback).
- Live schema config set via API: linkedTypes ['mail'] on procest case (92), pipelinq lead (62), shillinq invoice (1027); mailObjectTemplate on 62 + 1027; objectNameField=invoiceNumber on 1027. Registers 16/264/17 had **schemas-array drift** (didn't list the schemas apps actually use) — fixed additively (16+=62, 264+=1027, 17+=92); registerCache in ActionsTab needs this or create/search silently no-ops.

**New feature (in openregister src, mail-sidebar):** schema `configuration.mailObjectTemplate` = flat field→value map with {{subject}}/{{sender}}/{{senderName}}/{{date}}/{{date30}}/{{datetime}}/{{preview}}/{{messageId}}/{{mailRef}} placeholders → "New {schema} from this email" button in Link tab (only for schemas declaring a template; case stays link-only since caseType uuid is required). Envelope via Mail's `GET /apps/mail/api/messages/{id}/body`. Validated key added to Schema.php whitelist (`validateMailObjectTemplateValue`).

**Bugs fixed along the way:** reverseLookup + removeObjectLink routes rejected slash in mail ref `{account}/{message}` (`entityId => '[^/]+'` → `.+`; frontend deliberately doesn't %2F-encode — Apache rejects encoded slashes); ActionsTab only fetched first 100 of 916 schemas (now pages 500/page); ObjectsTab/ObjectCard unwrap `{"nl":"..."}` JSON locale-map names.

**✅ DELIVERED to development** (PRs admin-merged 2026-06-12): openregister #112 (sidebar create-from-email + Schema.php whitelist + routes slash fix), pipelinq #267 (lead config), shillinq #312 (invoice config), procest #73 (case linkedTypes). **Follow-up openregister #113 (2026-06-13): connection-centric mail-tab UX** — vocabulary shift OpenRegister/objects/links → "Connections"/"Connect" (OpenRegister = technical deliverer, not user model); empty email auto-opens Connect tab + dims/disables Connections tab (MailSidebar tracks objectsCount via ObjectsTab `@count` emit; disable via `:deep(#tab-button-objects)` — NcAppSidebar tab button wrapper id = `tab-button-<tabId>`); per-schema "Connecting…/Creating…" spinner (NcLoadingIcon) while linking/creating. js/ bundles are **gitignored** (CI rebuilds) → commit source only.

**Follow-up openregister #115 (2026-06-13): remove-connection warning** — "This cannot be undone." alert line in RemoveConnectionDialog.

**Follow-up openregister #116 (2026-06-13): schema icons + owning-app deep links + create-object dialog** — (a) connection cards show the schema icon before the title (`schemaIcon` added to LinkedEntityService::reverseLookup payload; frontend `src/mail-sidebar/icons.js` maps PascalCase MDI name → vue-material-design-icons component, neutral ShapeOutline fallback; curated registry not @mdi/js — eslint no-extraneous-import); (b) cards deep-link to the OWNING app via OR's existing `DeepLinkRegistryService` (leaf apps register `registerSlug::schemaSlug` → urlTemplate via `DeepLinkRegistrationEvent` listeners — pipelinq `lead`→/apps/pipelinq/leads/{uuid}, procest `case`→/apps/procest/cases/{uuid}; **shillinq registers only `account`, NOT invoice** → invoice falls back to OR object page; injected DeepLinkRegistryService into LinkedEntityService, `resolveUrl()` returns null→frontend `obj.url||fallback`); (c) "New {schema} from this email" now opens `CreateConnectedObjectDialog` (prefilled-from-template review/edit form, create+connect on confirm) instead of silent create; (d) dropped "Mail Integration" subname. API-verified deep links; browser-verified icons/create/subtext.

**Follow-up openregister #114 (2026-06-13): NcDialog delete + per-email entities** — (a) connection removal now uses `src/mail-sidebar/dialogs/RemoveConnectionDialog.vue` (NcDialog, ADR-004 isolation) instead of native `confirm()`; (b) **Entities tab was wired to the WRONG endpoint** — `/apps/openregister/api/entities` = `gdprEntities#index` (org-wide GDPR/file-anonymization PII store, ignores `emailId`, surfaced unrelated global contacts). Now extracts grounded entities client-side from the message envelope (from/to/cc → PEOPLE+EMAIL) + body regex (EMAIL/PHONE/IBAN/URL) via Mail's `messages/{id}/body`. No per-email NLP backend exists. Local working trees still hold the same edits uncommitted on their feature branches (now redundant — will union away on next sync). NOTE: Codeberg receive-pack (push) intermittently 504s while fetch works — pushes succeed on retry after ~2 min; fetch-OK does not imply push-OK.

**Gotchas:** [[dev-container-topology]] launchpad+mydash both in custom_apps → `OCA\LaunchPad` class collision fatals SOME occ paths (app:install) but not occ status; web opcache revalidate_freq=60 → PHP edits take ≤60s (or `docker restart nextcloud`); mail-sidebar js served with `Cache-Control: max-age=15778463` and NO `?v=` cache-buster → browsers hold stale sidebar bundles for months (users must hard-refresh; relates to [[manifest-v2-renderer-chrome-gap]] no-cache-buster gotcha).
