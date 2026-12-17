---
name: boards-for-restyled-apps-follow-the-real-dom
description: "Ruben 16 Dec 2026 - boards for Nextcloud apps we only restyle with thematiq CSS (Talk, Files, Mail, Calendar, Tasks, Notes, Tables, Deck, Contacts, settings) must map every part to an element the real app renders, with a build map per app, so the design can be built pixel perfect"
metadata:
  node_type: memory
  type: feedback
  hub: hub_ui-layer-traps
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-16T13:58:47.916Z
  visibility: public
---

16 Dec 2026. Fable drew Conduction-set boards for ten classic Nextcloud apps (design-system #1531–#1540) from its knowledge of Nextcloud 34. Its working files held no screenshots or markup of the running apps. Ruben: "have Fable research the current screens that we will be altering with css to make its screens realistic and able to be built (keep in mind that I love the designs, but we should be able to replicate our designs pixel perfect later on)."

**Rule:** for an app we do not own, thematiq can only restyle. It can use CSS, pseudo-elements and tokens. It cannot add, remove or reorder DOM nodes, or change text. A board for such an app is therefore drawn from the running app, the demo on :8810 with every core app installed.
- Each board part maps to a real selector, in the real order and nesting.
- Parts with no real element are redrawn as what the DOM renders, or dropped. Ruben, 16 Dec 13:45: "we can't change talk, let's adjust the screens". So boards for apps we do not own contain NO "needs markup" items and no upstream wishes.
- Per app there is a build map, `screens-src/conduction/<App>App.buildmap.md`: board part, real selector and state, exact CSS (properties, token names, px), notes.
- Keep the design's look. The constraint is structure, not style.

**Target the production version.** cloud.conduction.nl runs Nextcloud 35.0.3 with Talk 25. On 16 Dec the demos and LIVE-LANE sandboxes still ran Nextcloud 34 with Talk 24, so the first DOM research measured the wrong markup: Talk 25 renders a row time that Talk 24 lacks. Build maps target the version production runs. Lane demo-nc35 moves the demos and sandboxes to 35.

**WCAG gate before build** (Ruben, 16 Dec 14:20): every board, normal and dark, passes axe (wcag2a/2aa/21a/21aa/22aa) and has targets of at least 24 px (inline text links exempt) and a drawn focus state before its app is built. Check with `~/memcap-work/environments/sweep/boards-wcag.mjs <board-prefix>` against the local preview; the design PR lists the axe result per board and merges only when clean. The first run on Talk (#1542) found aria-prohibited-attr, label-content-name-mismatch, color-contrast and aria-checked on `.tk-radio`: until then only Fable's contrast tables had been checked.

**No review hold** (Ruben, 16 Dec ~15:10 CET): "I'm okay with the designs as long as they adhere to WCAG and actual NC pages." Once a design PR passes the coordinator's own boards-wcag rerun and has a real-DOM build map, the coordinator merges it without waiting for Ruben's look. Design PRs come from a `feature/*` head, because design-system main refuses `design/*` heads.

**How to apply:** every design brief for an app we only restyle includes "research the real DOM first, deliver a build map". The thematiq lane then implements from the build map, not from the picture. Ruben reviews such boards locally (a preview server on :8765 serving the design-system clone's preview/) before they are merged to identity. Related: [[the-drawn-boards-are-the-ui-canon]], [[house-styles-are-checked-on-a-default-page-set]], [[thematiq-sets-inherit-and-stay-token-first]].
