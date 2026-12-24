---
name: styling-fixes-must-also-work-in-regular-nextcloud-theming
description: "Ruben 19 Oct 2026: board-look and Zuiddrecht/Cunningham styling fixes must also be applied to regular Nextcloud theming unless deliberately theme-specific; app screens are generic nc-vue components plus config (no Dq-specific page components), and the four index views (list, table, deck, map) are abstract in nc-vue for every app"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  visibility: public
---

Ruben, 19 Oct 2026, after a day of margin and theme fixes scoped to `.cn-look-board` and the Zuiddrecht theme:
> "most of the margin updates that we are making are cunningham or zuiddrecht specific but should be applied to regular nextcloud theming"
> "DqZakenKaart, DqZoekresultaten, DqKlachten ... should all be generic nc vue components with configurations that make them dossiq specific"
> "The four table views (list, table, deck and map) should definitely be abstract since we reuse them everywhere"

**Why:** a fix that only lives in one theme or look leaves every other install wrong. App-specific page components can't be reused by the other Conduction apps or the other dossiq pages.

**How to apply:**
- For each styling fix, check Nextcloud's default theme. Fix globally, using variables so themes recolour, unless the difference is deliberately board- or theme-specific. Say which in the branch.
- Before building a page component in an app, look for a generic nc-vue component. If there is none, build it in nc-vue with config, then configure it in the app.
- List, table, deck and map views live only in CnIndexPage. No app re-implements them.

Related: [[pages-are-manifest-config-over-abstract-widgets]], [[procedures-are-configuration-code-is-generic]], [[build-the-external-dependency-do-not-park]].
