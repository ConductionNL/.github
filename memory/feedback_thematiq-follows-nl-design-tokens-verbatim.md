---
name: thematiq-follows-nl-design-tokens-verbatim
description: "Ruben's nldesign/thematiq rules (Feb 2026): follow the NL Design System token sets exactly with no own interpretation, draw a logo band or logo background only when the set defines one, and source real organisation logos online instead of drawing them"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: prompts-2026-02.md
  visibility: public
---

From building the nldesign (now thematiq) theme app, 2026-02-15 to 2026-02-17:
- "We really need to purely follow the NL Design tokens and apply no interpretation of our own" (2026-02-15), after Amsterdam rendered with a red background that no Amsterdam token defined. Token files were corrected to the source.
- Token files are generated from the official NL Design JSON, refreshed by a nightly workflow. `--nldesign-*` overrides Nextcloud; `--utrecht-*` is mapped in a separate overwrite file because it is temporary in NL Design. Incomplete sets are allowed: correctly defaulted `--nldesign-*` tokens mean a partial set simply overrides less.
- A logo band ("lint") exists only when the set defines its dimensions (rijkshuisstijl); a logo background colour only when defined. Recolour the logo only when the template asks for it. Deliberate exception: rijkshuisstijl keeps blue (2026-02-15).
- Organisation logos are found online from the organisation's own sources, never generated ("are we creating logos instead of searching online?", 2026-02-15 and 2026-02-16).
- Where a Nextcloud variable expresses the intent (page background), use the Nextcloud variable rather than an nldesign token (2026-02-17).
- The style picker is a dropdown, expecting 400+ sets, and switching sets offers to update Nextcloud's own theming colour, logo and background (2026-02-15).

**Why:** a government house style is a published standard; our guesses made themes unrecognisable to the organisation that owns them.
**How to apply:** when a theme looks wrong, first check the upstream token set before adding an override, and document every deliberate exception in the app docs.

Related: [[most-thematiq-token-sets-did-not-fully-style-an-instance]] [[app-theming-belongs-to-nldesign]] [[lasuite-parity-and-govt-theming]]

**Update (2026-11-17):** the current thematiq rule is that it does NOT ship organisations' logos; a set without a logo goes on `tests/Unit/fixtures/token-set-coverage-allowlist.json` with a reason, and no placeholder badge is drawn (applied to voorne-aan-zee, sittard-geleen, vidar in #1714/#1719). The Feb 2026 "source logos online" point applies to display, not to vendoring logo files into the repo.
