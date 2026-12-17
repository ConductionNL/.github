---
name: docusaurus-translate-renders-icu-plurals-raw
description: "Docusaurus translate()/<Translate> only substitutes {placeholder}; an ICU plural renders its own source to the reader, silently, in every locale."
metadata:
  node_type: memory
  type: reference
  originSessionId: 27101462-b364-425a-a41f-9e1dcf8f185e
  modified: 2026-09-18T13:32:05.711Z
  hub: hub_ui-layer-traps
  visibility: public
---

`translate({message: '{n, plural, one {...} other {...}}'})` does not expand. Docusaurus does simple `{placeholder}` interpolation, so the reader sees the message source, braces and keywords and all. **No error, no warning, no fallback**, and it happens in every locale, including the translated value in `i18n/<locale>/code.json`.

Shipped this way in the preset's `GameModal` ("{remaining, plural, one {# more game hidden somewhere...") and reached the live site; Ruben reported it from a screenshot on 2026-09-18. It was the only ICU string in the repo, which is why every other string looked fine and nobody suspected the i18n setup.

🔑 **Fix:** two messages with their own ids, picked in JS (`n === 1 ? translate(one) : translate(other, {n})`). Guard added: `docusaurus-preset/src/__tests__/no-icu-messages.test.js` fails on `{x, plural|select|selectordinal,` anywhere in `src/`, mutation checked against the original string.

Two neighbours found in the same pass, both the same shape (a string that can never be translated):
- **Hardcoded counts in copy**: "All five found" beside a dynamic `games` list. Take the count.
- **`themeConfig` is never translated.** Campaign copy passed through `createConfig()` reaches the component as-is, so a Dutch page showed an English prize line. Accept a per-locale map and pick `locale`, falling back to `en`.

Also: component *defaults* are user-visible text. The five game names were hardcoded English inside an otherwise fully Dutch dialog. Build them in a function so `translate()` runs per render, not at module scope.

Related: [[the-instrument-answers-about-something-adjacent]], [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]].
