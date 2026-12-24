---
name: advanced-foldout-order-and-main-menu-for-daily-work-only
description: "Ruben's app menu rule (30 Nov to 2 Dec 2026, ADR-126): footer holds only Documentation; Advanced foldout starts with Personal and Admin settings, then Store, Reports, Features & roadmap, Flows, then app entries; main menu only daily work; an entry ships only when its page works"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

The rule, merged as ADR-126 (hydra#800, 2 Dec 2026), which supersedes ADR-018, 044, 077, 079, 097, 110, 112 and 114:
- **Footer:** Documentation only.
- **Advanced foldout (`section: "settings"`), in order:** Personal settings, Admin settings (both drawn by `CnAppNav`), Store, Reports, Features & roadmap, Flows, then the app's own entries at the bottom.
- **Main menu:** only what people use every day. Configuration never goes there, including game settings (larpinq) and sync settings (pipelinq).
- **No "Restart tutorial" entry.** The replay lives in the personal settings modal.
- **Every app supplies its own reports.**
- **An entry ships only when its page works:** Store needs a page that lists items and can install them, Features & roadmap a `features.json` with at least one feature, Reports at least one report card.
- Named exceptions: keepiq has no Store, launchpad has no left panel.

**Why:** the bottom left had filled up with technical entries. The last rule came from a tester's report (opencatalogi#3208): ADR-114 made Store mandatory everywhere, so an entry shipped that did nothing. On 2 Dec, 16 of 18 apps had a Store with no built-in items.

**How to apply:** use this for any manifest or menu change. The gate-107 change that matches it (ConductionNL/.github#972) was still open on 14 Dec 2026, so check which version of the gate your branch runs: the old one enforces the ADR-114 placement.

Related: [[app-chrome-seven-items]], [[settings-foldout-mechanism]], [[every-app-menu-ends-with-mijn-filters]], [[a-route-removed-from-a-menu-must-stay-reachable-elsewhere]], [[hydra-adrs-compacted-into-fifteen-thematic-adrs]]
