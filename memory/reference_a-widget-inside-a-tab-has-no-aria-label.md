---
name: a-widget-inside-a-tab-has-no-aria-label
description: CnDetailPage sets aria-label to the manifest widget id only on top-level widgets, so `[aria-label="<id>"]` never matches a widget rendered as a child of the tabs widget
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

A dossiq e2e spec located its Communication panel with `page.locator('[aria-label="case-communication"]')`, reasoning that "CnDetailPage gives every widget `role=group` with `aria-label` set to the manifest widget id". Four of five tests then failed with "element(s) not found" against a tab that renders perfectly.

**Why:** the label is applied to the widgets `CnDetailPage` lays out itself. A widget declared as a child of a `tabs` widget is rendered by the tabs widget, and gets none. Live proof on the case page: `case-kpi-time-left`, `case-core`, `case-kpis-hours`, `case-flow-runs` and `case-panels` all carry the label; not one of the ten tab children does.

**How to apply:** address a tab's content through the open panel, `page.locator('[role="tabpanel"]:not([hidden])')`, after clicking the tab. Before believing a "missing element", open the page and dump the labels that DO exist. Related: [[fix-the-locator-not-the-spec-that-failed]], [[a-skip-hunting-a-tab-that-is-really-a-widget]].
