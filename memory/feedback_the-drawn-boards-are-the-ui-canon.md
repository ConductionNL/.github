---
name: the-drawn-boards-are-the-ui-canon
description: Ruben 9 Oct 2026 (decision 130): validate specs against the designs on identity.conduction.nl/screens; the board wins over the spec for UI
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---
For any UI choice, the app's drawn boards on identity.conduction.nl/screens (design-system `screens-src/zuiddrecht/<Prefix>*.dc.html`, registered in `apps/<app>.json`) are the canon. Build what the board shows; where a spec disagrees, amend the spec to the board and list the amendment in the PR.

**Why:** asked how filinq's upload dialog should work (spec vs existing UI), Ruben answered "validate the specs against the designs on https://identity.conduction.nl/screens/" instead of picking an option.

**How to apply:** check the boards before asking Ruben a UI question; only ask when no board covers it. Put the rule in every build-lane brief. Related: [[screens-on-identity-conduction-nl]], [[build-all-programme]].

**Brand block (Ruben, 9 Oct 2026):** the boards' brand block (emblem, organisation, app name) goes INSIDE Nextcloud's `#header`, teleported at the start, with a fallback to the navigation when `#header` is absent. Not an own app bar (two bars), not left in the navigation. He accepted the risk that this extension point is unsupported. nc-vue #1406.

**Exception, the hydra gate wins (Ruben, 10 Oct 2026):** where a board conflicts with a fleet hydra gate (ADR vocabulary), the gate wins and the board is redrawn. First case: the Dashboard nav icon is ViewDashboardOutline (gate-60, ADR-077), not the house the boards drew.

**23 Oct addition (Ruben):** "We should also update the boards there where needed": every decision of Ruben's that changes the UI (e.g. Catalogus removed, re-integratie as a saved view, rights columns) ships WITH a design-system board PR, so the canon follows the decision. Put it in every lane brief.

**5 Nov 2026, Ruben: side-state panels are in scope.** The panels at the foot of redrawn boards ("Meer standen op de zaakpagina", "Meer tegels en hun lege standen") are part of the canon: each state is built and measured from a fixture; compdiff does not exempt them.

**18 Oct 2026, Ruben: "We can make small board fixes if needed."** Where a board draws something the product cannot truthfully do (example data removable "met een klik", a letter "opgesteld met sjabloon" when documents don't record their template, an action that doesn't exist, one setting drawn in two places), a design lane amends the board in one design-system PR with before/after screenshots; where the board is right and the product is wrong, the board stays. Ruben's own later decision beats an older board (the "Dag afsluiten" card he removed on 11 Oct was taken off 73 boards in #298).
Measuring rules that follow (coordinator rulings, 18-19 Oct, not overruled): never loosen a product rule to make a board measurable (a branch that let handlers type a BSN by hand to reach DqBerichtVersturen was refused: a typo sends a government message to the wrong citizen); never drop or pad board elements to win pixels (description lines the board draws stay even when the number gets worse); a branch that adds the board's elements may be accepted on layout even when its pixel number rises.

- 21 Oct 2026 (Ruben, board vs live conflicts during the dossiq board-matching round): (1) cards and controls live has but the boards lack STAY, and the boards draw them; (2) board items live lacks are BUILT; (3) tab sets: LIVE tabs win and the boards are redrawn (contact and organisation boards went to live's 5 tabs). Board wording beats an app's own translation: decidiq's tabs read "Historie", and because decidiq had one translation for "History" the change applied app-wide. When a board fails WCAG, see [[where-a-board-fails-wcag-the-accessible-value-wins-and-the-board-changes]].

**Tie-break rules used in the Oct 2026 dossiq-to-zero run (standing constraint "boards are canon, users keep features, procedures are configuration and code stays generic"):**
- A board draws a feature live lacks: build it, generically and configurable (status-type phase, signing and delivery on the case type's document declaration), not app- or procedure-specific code.
- Live has a feature the board does not draw: users keep it and the board is redrawn (document-type pills, the ten case-list filters, the zaakplan buttons moved to a row menu).
- Board content and real example data disagree (names, counts, identifiers, a person's title): the data wins and the board is redrawn; the OpenRegister cast is the single truth for people and organisations across apps.
- A standard Nextcloud component wins over a board-drawn native control (checkboxes); a security or safety restriction is kept and the board gains a column.

**28 Oct 2026, Ruben's answers (AskUserQuestion, all Recommended):** (1) where a board ticks options by default (PqTicketOmzetten "inform the customer"), follow the board; (2) where the app turns an action off on purpose (pipelinq `convert: false` in the decisions card), keep it off and amend the board; (3) boards that draw figures no example set holds (DqTenant 24 users, 1.240 cases; PqCampagne 208 leads) are amended to the set's real figures, no bulk seeding at board scale; (4) where an app ships its own fixed-uuid seed rows (tender types, roles, payment providers) beside the example set's copies, the set adopts the app's rows so each shows once. Coordinator calls in the same spirit: boards follow the shared example people (Sanne at Lindelaan 14, Fatma as Woo-adviseur), and a feature live has but the board lacks gets a board row (Spaarpunten).

**3 Nov 2026, board vs ADR is decided per conflict, not by a blanket rule.** GATE-FIX found two board/ADR conflicts and Ruben answered each: (a) dossiq's "Mijn werk" menu icon: the board wins (InboxOutline), so ADR-077 was amended (hydra#762, replacing ClipboardAccountOutline so each concept keeps one icon; the .github vocabulary, nc-vue semanticIcons.js and pipelinq's "My Work" entry must follow in the same release or gate 60 fails); (b) dossiq's setup wizard: ADR-111 wins, the welcome step comes first and the board was redrawn (design-system#978). So the 10 Oct "the gate wins" line is not automatic: put each board/ADR conflict to Ruben (AskUserQuestion) with both options.

**Live-only extras go onto the boards (20-22 Oct 2026, dossiq board round):** Ruben's decision relayed to the lanes was "the live-only card actions go onto the boards": when live draws a working control or card the board lacks (Acties menu, Nieuwe map, Gepland vervolg, settings-dialog Nextcloud links, "changes are saved straight away" line), the board is updated in a design-system "live extras" PR (#316, #320, #324, #325, #337, #345, #346, #347) rather than the feature removed from the app. Where the board itself is wrong against product rules (DqBerichtVersturen "BSN (niet verplicht)" while dossiq requires it), the board is corrected (design-system #344). For an "extra on live" compdiff item, first ask whether it is a real feature.

**16 Dec 2026 exception (Ruben):** the Conduction house style keeps its cobalt header (#21468B) as thematiq paints it; the Conduction boards on /screens change to match (lane boards-conduction-header), not the theme.
