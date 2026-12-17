---
name: the-sitemap-is-not-the-list-of-all-pages
description: "conduction.nl's sitemap.xml omits the /nl/ locale, so every full-site sweep that used it as the page list measured English only and reported green while Dutch was broken"
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  visibility: public
---

conduction.nl ships two locales, and `sitemap.xml` lists **163 English routes
and zero Dutch ones**. Docusaurus does not add `/nl/` to it. Three separate
"all 163 pages" sweeps in one day therefore measured **half the site** and
reported green.

What was actually live behind that green, measured 2026-09-19 on
www.conduction.nl: `/nl/quality/` 72 invisible elements, `/nl/terms/` 88,
`/nl/support/` 7, `/nl/apps/` 22 unreachable controls at 390px. Every Dutch
page still carried the raw palette colours and bare `1fr` grids that English
had already been migrated off, because the migration was scoped to the files
the sweep had named.

🔑 **Derive the page list from the BUILD, not from a published index.** A
sitemap is a publishing artefact with its own rules about what belongs in it;
a build directory is what visitors can actually reach. `find build -name
index.html` gave 391 Dutch routes where the sitemap gave 0. Mirroring the
English list into `/nl/<route>/` and checking each against the build gave a
comparable 163, all of which existed.

🔑 **The locale is a separate set of SOURCE files.** `i18n/nl/**` is not a
translation layer over the English pages, it is a parallel copy, so a fix to
`src/pages/terms.mdx` does nothing for `/nl/terms/`. Any styling or layout
change has to be applied twice, and a sweep that cannot see the second copy
cannot tell you that.

🔑 **The control is what made this legible.** Running the sweep against the
live site BEFORE the deploy produced 167 invisible elements and 24 lost
controls on four pages. A sweep that returns zero is worthless until you have
watched it return non-zero on something you know is broken. The first version
of this sweep returned `0 findings, 4 unreachable` because
`page.evaluate(fn, a, b)` takes only one argument: without the control that
would have read as a clean site.

Related: [[ink-and-surface-must-flip-together-in-dark-mode]] (the fix this
sweep was checking), [[a-bare-1fr-grid-track-refuses-to-shrink]],
[[i-asked-for-a-subset-and-then-reasoned-about-the-whole]] (same shape: the
sample was mistaken for the population), [[a-sweep-over-empty-directories-reports-clean]].
