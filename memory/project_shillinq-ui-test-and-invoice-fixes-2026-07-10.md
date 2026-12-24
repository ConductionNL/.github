---
name: shillinq-ui-test-and-invoice-fixes-2026-07-10
description: Shillinq (business-admin app) UI test pass — fixed the whole invoice-creation onboarding journey + AR list; wrote the missing academy tutorial
metadata:
  node_type: memory
  type: project
  originSessionId: 08f916aa-2a86-485b-94aa-4a9a28007b46
  hub: hub_programmes
  visibility: public
---

Shillinq = large open-source business-administration Nextcloud app (bookkeeping, invoicing, procurement, contracts) on OpenRegister; ~223 manifest pages, 17 nav groups; Codeberg repo `Conduction/shillinq`, served at container `nextcloud` `custom_apps/shillinq` (host `openregister/custom_apps/shillinq`). Build: `npm run build`; **postbuild `cp` fails (www-data-owned target) — deploy manually with `docker cp js/. nextcloud:/var/www/html/custom_apps/shillinq/js/ && docker exec nextcloud chown -R www-data:www-data …`**. Bundle is unversioned → hard-reload = `browser_close` + re-login.

2026-07-10 UI test pass fixed the **entire "create your first invoice" onboarding**, which was broken end-to-end, and verified each fix live:
- **AR list** (`AccountsReceivable` page) showed `—` for Total/Status — columns keyed `totalAmount`/`state`; real `ARInvoice` fields are `grossAmount`/`lifecycleState`.
- **Quick draft modal** (`InvoiceQuickDraftModal.vue`, dashboard "Create invoice") never loaded customers — `fetchCustomers` was in a non-immediate `watch(open)`, but the manifest `open-modal` action mounts it with `open:true` already → watcher never fired. Fix = `immediate:true`.
- **Quick draft save 400** — payload omitted schema-required `invoiceNumber`/`administrationId`/`periodId`. `buildInvoicePayload` now supplies them (adminId from `/apps/shillinq/api/settings` `administration_id`=ADM-001; periodId=`YYYY-MM`; provisional `DRAFT-<date>-<time>` number — no sequence endpoint exists). `periodId` is free-text, NOT a validated FiscalPeriod FK (that register is empty).
- **Tour** re-pointed from the uncompletable raw EN-16931 AR "Add" modal to the working dashboard quick draft.
- Removed a pre-existing manifest schema violation (`variant:"primary"` on a header action — action schema is additionalProperties:false).

Then swept **all 131 manifest routes** by driving the app's Vue router (`el.__vue__.$router`) in batches — 1 genuinely broken page: `/bookkeeping/activity-feed` logs source pointed at the dead NC-Activity `/apps/activity/activity/list` (removed in Activity 7.x → 404). OCS Activity API can't be used by the logs widget (needs OCS-APIRequest header + wraps rows in `ocs.data`), so re-pointed it at the OR `/api/audit-trails` endpoint like its working siblings (AuditTrail/ChangeHistory/SigningTrail all use that), cols → `created/user/action/schema/objectId/summary`. GOTCHA: router-push sweep false-positived 4 audit pages as "blank" — the audit-trail widgets load async and need >650ms/a real navigate; always re-verify blank-main hits with a full page load.

Wrote the missing **academy tutorial** `conduction-website/academy/2026-07-10-shillinq-getting-started/index.mdx` (install → dashboard → quick-draft first invoice → AR). Updated `docs/guides/create-invoices.md` (quick draft = fast path vs full form). Deferred findings (more column-key mismatches on report pages incl. `VATByPeriod`→`VATAuditRecord` schema 404) in `docs/qa/ui-findings-2026-07-10.md`. All changes LOCAL/uncommitted. See [[browser-pool-shares-one-chrome]].
