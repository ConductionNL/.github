---
name: arcade-contributor-week-2026-09
description: "The conduction.nl mini-game arcade and the Contributor Week beer giveaway, sixteen games live since 2026-09-19; where the games live, how each one is hidden, and what carries them."
metadata:
  node_type: memory
  type: project
  originSessionId: 27101462-b364-425a-a41f-9e1dcf8f185e
  modified: 2026-09-19T02:59:17.251Z
  hub: hub_programmes
  visibility: public
---

**Live.** Sixteen mini-games on conduction.nl (twelve since 2026-09-18, all sixteen and all hidden since 2026-09-19). The giveaway closes **Friday 25 September 2026, 17:00 CEST** (Nextcloud Contributor Week). Highest total score in a public post carrying a screenshot of the game-over card and **#IReadTheKit** wins a box of Amsterdam beer, shipped in Europe, 18+. Rules page: `/arcade` and `/nl/arcade`. No leaderboard, no account, no score endpoint: scores live in `localStorage` under `conduction:minigames`, so the whole competition is people posting screenshots.

**Where the code is.** Every game is a preset component (`design-system/docusaurus-preset/src/components/`), each with a pure `engine.js` (no DOM, no clock, injected seed) plus its own render component, and `__tests__/engine.test.js` next to it. That split is why the rules are testable at all.

🔑 **Nothing is visible until it is found.** `HiddenGame` (preset, with `matchers.js` tested separately) wraps every product-page game and renders nothing at all until its own unlock fires. Kinds: `clicks`, `hold`, `type`, `konami`, `select`, `link`, plus `#play-<id>` in the URL as the escape hatch the arcade page documents. A found game stays found per browser (`conduction:minigames-found`). The `clicks` target is `data-hidden-target="app-glyph"` on `DetailHero`'s glyph.

| Game | Page | Component | Way in |
|---|---|---|---|
| Stamp rush | Decidiq | `StampRush` | 3 clicks on the glyph |
| Deadline defender | Dossiq | `DeadlineDefender` | konami |
| Blueprint rush | Buildiq | `BlueprintRush` | type `build` |
| Record run | Connext | `RecordRun` | `link` ("Take a break") |
| Lock pick | Keepiq | `LockPick` | hold the glyph 1400ms |
| Paint by tokens | Thematiq | `PaintByTokens` | type `paint` |
| Black it out | Filinq | `Redaction` | select text and pause |
| Monster run | La Frankendesk post | `MonsterRun` | type `alive` |
| Dice duel | Larpinq | `DiceDuel` | type `nat20` |
| Match the bank | Shillinq | `Reconcile` | **5** clicks on the glyph |
| Make the connection | Integriq | `PipeFit` | `link` |

Five knocks on Shillinq rather than three is deliberate and tested: one page's riddle must not open another's. The original five (hex rain, canal boats, hex-vaders in the cookie CLI, logo memory, kade cyclist) are unchanged and unhidden.

🔑 **A game lives in its page's hero and replaces the mock.** `DetailHero` and `FeaturedCard` take a `game` prop (preset 3.46.0). `HiddenGame` marks its states with `data-hidden-game="found"` / `"opener"`; the hero hides its visual with the sibling selector `[data-hidden-game='found'] + .illustration`, and widens that column to 1.28fr via `:has()` (progressive). An unclicked `link` opener leaves the mock alone, which is why the two values are distinct. An app page passes it inline; a post passes `heroGame: <name>` in frontmatter, resolved by `src/theme/BlogPostPage/heroGames.jsx` (mirrors `heroVisuals.jsx`). `FeaturedCard` drops the game when the card is a link, because the anchor swallows the clicks. Record run stays on Connext, which uses the landing `Hero`.

🔑 **The roster is the source of truth.** `themeConfig.minigamesRoster` in the website's `docusaurus.config.js` lists what the site ships, with per-locale labels, and `GameModal` counts "found" and the total **against that list**. Adding a game means: preset component + export, roster entry, `HiddenGame` mount on both the EN and NL page, Dutch strings in `i18n/nl/code.json`, and a line on both arcade pages. Miss the roster and the dialog reads `6 / 5 found, 120%`; miss the NL page and the game simply is not there in Dutch. The arcade page names a game by its **roster label**, which is not always the component's own title ("Monster run" vs "The monster goes for a run").

🔑 **Campaign copy lives in `themeConfig.minigamesShare`** (`hashtag`, `prize`, `prizeHref`, `prizeLinkLabel`), per locale because themeConfig is never translated. When the giveaway ends, remove the prize lines; the share buttons stay.

🔑 **The game-over card is a two-column grid from 880px** (preset 3.44.2): headline and progress left, total and share right, the sixteen games across the bottom in two columns of eight. In one column it was ~1,060px tall and pushed Play again off a laptop screen. Adding games makes it taller, so check the card, not only the roster. The panel also carries `max-height` + `overflow-y`, which is why a height assertion is the wrong test: ask the panel whether `scrollHeight > clientHeight`.

E2E: `e2e/product-page-games.spec.js`, 26 tests. The card can be opened without playing, by dispatching `connext:gameend` after hydration. Each unlock is driven through a real browser, every game is asserted **absent** before it is found, one riddle is asserted not to open another's game, a found game survives a reload, and the arcade list is checked against the roster. Runs against production with `E2E_BASE_URL=https://www.conduction.nl` (serially: Cloudflare throttles parallel bursts and a throttled response looks like a broken page).

Apps still without a game: Hermiq, Humaniq, LaunchPad, Learniq, OpenCatalogi, OpenRegister, Pipelinq, Planninq, Portaliq, Stackiq, Versioniq. ZaakAfhandelApp is deliberately skipped: Dossiq's deadline defender already covers that ground.

Related: [[design-system-release-and-branch-flow]], [[docusaurus-translate-renders-icu-plurals-raw]].

**Changes after 2026-09-19 (harvested from 27101462).** Preset 3.48.0 (a colleague's release, 2026-09-2x) DELETED `RecordRun` and replaced it on Connext with `FullStack`, a falling-block game of app tiles, unlocked by typing `stack`; the roster stays at sixteen. The site kept importing `RecordRun` and the build still passed, because `HiddenGame` renders nothing server-side: only the e2e (which solves each riddle) can catch a dead game import, so run it on every preset bump. The same release reversed the persistence rule: a found game now stays open **only for the visit that found it** (a product page pinned on a game stops explaining the product); both arcade pages and the e2e were changed to match. Larpinq's unlock is now `20` (Ruben), not `nat20`; Keepiq's hint names the logo and the ~1400 ms hold; the Dossiq hint says "Konami lovers" without spelling the code. 3.48.0 also reworked several game internals (blueprint rush rail-and-tray, lock pick lean-to-feel, redaction marks secrets via `data-token` type), so e2e tests should assert mechanics and `data-*` hooks, not copy. The giveaway deadline passed with the campaign posts never published (`scratchpad/social-posts.md` of that session).
