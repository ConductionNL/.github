---
name: one-page-builder-for-all-widget-builders
description: "Ruben 7 Dec 2026: launchpad, buildiq and portaliq must reuse the same modals and the same way of building a page (one nc-vue kit), not their own editors"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 7 Dec 2026: all widget builders (launchpad, buildiq, portaliq) reuse the same modals and the same page-building flow. Measured that day: three separate editors (launchpad Views + WidgetPickerModal, buildiq page-editor/* + BlockLibraryPanel, portaliq editor/PageGridEditor + SiteEditMode) over the same `Cn*Widget` components.

**Why:** three pickers, three settings flows and three page formats for one job; extends his 11 Oct rule that pages are manifest config over abstract nc-vue widgets.

**How to apply:** build page/widget editing only in nextcloud-vue (CnPageEditor, CnWidgetPickerModal, CnWidgetSettingsModal, shared dialogs, a widget registry, one page JSON); apps only register widgets and switch dialogs on. Brief: WIDGET-KIT.md on the sig-pipeline/state branch; lane widget-kit-1.

Related: [[pages-are-manifest-config-over-abstract-widgets]]
