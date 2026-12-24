---
name: house-styles-are-checked-on-a-default-page-set
description: Ruben 15 Dec 2026 - every thematiq house style is checked for working buttons and WCAG AA on a fixed default set of heavily used Nextcloud pages (Files, Talk, Notes, Tables, Calendar, Deck, Contacts, Mail, settings), not only on our own apps' boards
metadata:
  type: feedback
  hub: hub_ui-layer-traps
  visibility: public
---
Ruben, 15 Dec 2026, on Talk on cloud.conduction.nl (set conduction-new): the text was unreadable, the buttons were broken, and "it looks like we didn't check if these pages were correctly working and WCAG compliant. We should have a default set of pages (notes, talk, files, tables) that we check for functioning with thematiq and house styles."

What was measured there:
- bullet lists in Talk messages were almost white on a light lilac bubble;
- the sidebar tabs (Participants, Shared items) were clipped;
- thematiq's hex avatar mask landed on loose positioned elements, so small hexagons floated over names and empty space.

Nobody had styled or checked Talk. The pixel rounds only compared our own apps with the design-system boards.

**Rule:** a thematiq change or a new set is only done when the default page set passes for that set. The pages are:
- Files (list, folder, sidebar Details and Sharing);
- Talk (conversation list, a conversation with lists, code, quote and link, the sidebar tabs, the call menu);
- Notes, Tables, Calendar, Deck, Contacts, Mail;
- personal settings, the app menu and the user menu.

The check is axe WCAG 2.1 AA, buttons named and not clipped or covered, and the hex mask only on real avatars.

**How to apply:** the check is built by lane env-core-apps-conformance in thematiq (`npm run test:core-apps`). The laptop runs it on the conduction demo (:8810), because cloud workers cannot render Nextcloud. Put this rule in every thematiq and house-style brief. Related: [[the-drawn-boards-are-the-ui-canon]], [[the-shared-browser-caches-app-js-across-renders]].
