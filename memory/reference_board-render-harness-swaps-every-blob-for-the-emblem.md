---
name: board-render-harness-swaps-every-blob-for-the-emblem
description: The Zuiddrecht board render script serves every /_blob image as the colour emblem, so rendered boards lie about logos and watermarks
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---
`render-board.cjs`, copied between lanes in ~/memcap-work/zuiddrecht/pix/tools-*, answers every `/_blob/<hash>` request in a `.dc.html` board with the colour emblem file. So every logo, wordmark and watermark in a rendered board PNG shows as the coloured shield.

On 06 Oct I sent the core-pages lane to swap the login wordmark for the emblem and to tint the watermark. Both requests were based on such a render. The real NcLogin board uses 65a308e3 ("Logo in kleur", the wordmark) above the card and ea1cfb3e (the grey shield, Ruben's 05 Oct choice) as the watermark. The lane caught it by reading the alt texts in Main.dc.html.

**How to apply:** before asking for a logo or image fix from a rendered board, grep the board's `.dc.html` for `_blob/` and map each hash with Main.dc.html's alt texts. The sidebar boards (AppZijbalk, DqZijbalk) use eb7275ad, the Beeldmerk emblem. See [[design-canvas-artboards-need-a-local-render-check]].
