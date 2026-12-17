---
name: nldesign-error-fill-foreground-contrast
description: "nldesign inverts NC's --color-error semantics (saturated fill, not pale) so every NcButton type=\"error\" / NcChip error loses contrast; summer-breeze hit 1:1 (invisible Delete button). Fixed by css/error-contrast.css (nldesign#40)."
metadata:
  node_type: memory
  type: reference
  originSessionId: d31d822d-acee-4ae2-9341-c888bdf430c1
  hub: hub_ui-layer-traps
  visibility: public
---

**Nextcloud's contract:** `--color-error` is the error **fill** (stock light theme: pale `#FFE7E7`); `--color-error-text` is the readable text painted **on** it (stock: dark `#8A0000`). `NcButton type="error"`, `NcChip variant="error"` and `NcNoteCard --note-theme` all render `background: var(--color-error); color: var(--color-error-text)`.

**Every nldesign token set inverts this** — it maps `--color-error` to a *saturated brand red*. Consequences:
- **summer-breeze** aliases BOTH names to `--summer-color-error` → foreground == background → **1:1 contrast, invisible label** (the widget editor's Delete button, reported 07-12).
- Other sets keep NC's dark `--color-error-text` on a saturated fill → ~2.4:1, also fails AA.

**You cannot fix this on the token** — both names are overloaded:
- `--color-error-text` is ALSO painted on the page background (`NcTextArea` error helper text) → must stay dark;
- `--color-error` is used as a saturated accent in **~96 places in nc-vue** (badges, dots, borders, and as `color:`) → cannot go back to pale. ⚠️ Those 96 usages are therefore **already wrong on stock Nextcloud** and only look right *because* nldesign re-saturates the token. Don't "fix" nldesign toward stock without migrating them.

**Fix (nldesign#40):** `css/error-contrast.css` pins `color: #fff` on `.button-vue--vue-error, .nc-chip--error` only — the components painting on the fill. Injected globally next to `icon-contrast.css` in `Application.php` (same "functional fix shared by all design systems" slot). Guard = `tests/Unit/ErrorForegroundContrastTest.php`: every token set's error red must clear 4.5:1 against white. It immediately caught the **default `nextcloud` set** (`#e9322d` = 4.23:1) → darkened to `#d32f2f` (4.98:1), which also improves it as text on light bg. The 16 municipal brand reds all pass untouched (4.53–7.20:1) — they're brand-locked, don't change them.

⚠️ Still unfixed: `NcNoteCard --error` sets `--note-background: var(--color-error)` → a fully saturated red card under nldesign (stock is pale). Not addressed.

The existing `ContrastService::PAIRS` audit only covers primary/text and primary/bg — the error pair was unaudited, which is why this shipped. [[ncvue-card-widget-chrome-and-title-controls]]
