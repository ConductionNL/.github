---
name: pages-are-manifest-config-over-abstract-widgets
description: "Ruben 11 Oct 2026 for the screens work: make nextcloud-vue widgets as abstract and configurable as possible so most app pages are plain manifest configuration; contact person and organisation screens should be (almost) identical in pipelinq, dossiq and shillinq"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-11T08:53:24.040Z
  hub: working-style
  visibility: public
---

On 11 Oct 2026, after the round-6 report, Ruben said: "contact person and contact organisations screen should be (almost) identical for pipelinq, dossiq and shillinq" and "continue working on implementing the screens, keep in mind that we should aim to get widgets as abstract and configurable as possible so that most of the pages come down to simple manifest configurations".

**Why:** the app lanes kept solving board gaps with app-specific Vue components (dossiq FirstTodayWidget, PersonalQueueView, TaskDetailView; pipelinq PipelineBoard header, WerkplekContactStart; portaliq PortalSettings, PortalSummaryCard). Each one is a page the library cannot reuse, a second place for the same pattern, and a drift risk across apps. The same business object (a contact person, an organisation) looks different per app.

**How to apply:** when a board needs something the library cannot express, the default is a configurable library widget or a manifest key, not an app component; an app component needs a reason written in the PR. Shared concepts (contact person, organisation, and likely case/ticket lists, queues, dashboards) get one manifest pattern used by every app that has them, with only the schema/register and labels differing. Audit existing custom components and move them into configurable widgets where the pattern recurs. Related: [[the-drawn-boards-are-the-ui-canon]], [[ui-rounds-merge-on-local-green-and-pixel-diff]].

**Applied 16 Dec 2026 (launchpad):** the dashboard "Discussion" (the dashboard's Talk conversation, openregister-leaf-integrations REQ-LEAF-002) had been built as a fixed panel above the grid in `src/views/Views.vue`, showing an empty "No conversation linked" box on every shared dashboard. Ruben: make it a widget, on no dashboard unless added; the fixed panel goes (pool lane `lp-discussion-widget`). Rule of thumb: a feature that shows content on a dashboard is a widget, never page chrome.
