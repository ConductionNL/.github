---
name: nc-vue-2364-deleted-the-suggest-feature-modal
description: nextcloud-vue 2.36.4 removed CnSuggestFeatureModal by team decision; the Features & roadmap CTA is an anchor now, so every getByRole('button') assertion broke fleet-wide
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

`@conduction/nextcloud-vue` **2.36.4** deleted `CnSuggestFeatureModal`. The
library says why where the modal used to be mounted:

> team decision 2026-09-04: the in-product suggestion modal is gone — the forge
> is where the conversation happens, in English

The Features & roadmap header CTA is now
`<NcButton v-if="resolvedSuggestUrl" :href="…" target="_blank">`. NcButton
returns the `"a"` tag when `href` is set, so **its role is `link`, not
`button`** — every `getByRole('button', {name: /Suggest feature/})` matched
nothing, on a page that renders perfectly well. Eight apps went red the moment
they took `^2.36.4`.

🔑 `resolvedSuggestUrl` = the host's `suggestUrl` override, else
`buildFeatureRequestUrl(forge, repo)`; `DEFAULT_FORGE.type` is **github**.

🔑 **Do not click it in CI** — it navigates to a real issue form on a real
forge. Read the `href` and assert `target="_blank"` + `rel=noopener` instead.

openregister's `features-roadmap-menu` spec still REQUIRED the modal, its
submit gating and its success/error toasts; those three requirements were
retired (openregister#3445) rather than deleted silently. `useSuggestFeatureAction`
still ships and still hands a slug to a callback, but nothing mounts behind it —
what the widget action-menu item DOES is an open question.

**2026-11-18:** demand flow as documented on docs.conduction.nl/strategy/users-are-the-moat: the in-app suggestion modal was removed on 4 Sep 2026, apps link straight to the GitHub issue form, then triage labels and `needs-spec` turn an issue into a spec. The triage workflow cannot put issues on the project board yet because it lacks a project-scoped token (.github#432).
