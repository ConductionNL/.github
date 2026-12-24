---
name: a-dedupe-index-over-one-repo-plans-work-the-other-repos-already-shipped
description: "learniq round 1 (2026-09-26): the change plan's dedupe index covered learniq's specs only, so three of the 60 planned changes were already shipped in sibling repos: portaliq's writer cross-ref guard (#607, merged 09-18), OpenRegister quiet-hours delivery windows with a critical bypass (archived 07-13), OpenRegister signed outbound webhooks with retries and a log. Lanes found them by grep before building. Index every target repo's specs AND archived changes before a cross-repo plan."
metadata:
  node_type: memory
  type: reference
  originSessionId: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f
  modified: 2026-09-26T11:16:44.239Z
  hub: hub_blast-radius
  visibility: public
---

**What happened.** The learniq competitor round produced a 60-change plan across seven repos. The dedupe step (`learniq-spec-index.md`) indexed learniq's 44 specs, 23 open and 61 archived changes, and nothing else. Three sibling-repo changes in the plan turned out to exist already: portaliq `portal-writer-crossref-guard` was PR #607 merged 2026-09-18 (commit 809fde2); OpenRegister `notification-quiet-hours-primitive` was `NotificationDeliveryWindowService` plus a `critical: bool` bypass on `x-openregister-notifications`, archived change `2026-07-13-notification-delivery-windows`; OpenRegister `webhook-outbound-primitive` was `WebhookService` (HMAC), `WebhookLog`, `WebhookRetryJob`, 55 listener events, and the `notificatie-engine` spec says so in prose. All three were caught by the build lanes (`git show origin/development:<path>` before writing), so nothing was duplicated, but the plan carried three phantom items and the matrix rated learniq `no` on rows the platform already answered.

**Why it matters.** A capability map rates the APP against competitors, but the fleet's capabilities live in four repos (nextcloud-vue, openregister, integriq, portaliq). A `no` on a platform-shaped row must be checked in the platform repo, not only in the app. Same class as [[check-for-a-parallel-fix-before-building-one]] and [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]], one level up: the coverage was in another repository.

**How to apply.** Before a cross-repo change plan: for each target repo, list `openspec/specs/*`, `openspec/changes/*` and `openspec/changes/archive/*`, and grep the key nouns of every sibling-app row there too; a plan row aimed at repo X needs a `covered_by` check in repo X. In the matrix, mark platform-shaped rows with the owning repo and rate them against that repo's development branch.
