---
name: eslint-clean-is-not-prettier-clean
description: Fleet apps run eslint AND a separate prettier --check; passing one says nothing about the other, and only CI fails.
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---

Most fleet apps run **two** independent formatters and CI fails on either:

- `"lint": "eslint src tests scripts"`
- `"format": "prettier --check \"**/*.{js,ts,vue,css,scss}\""` — surfaces in CI as
  **`quality / Frontend Check (format)`**, which also reds `quality / Quality Report`.

A new file can be fully `eslint --fix`-clean and still fail `prettier --check`.
That cost a CI round-trip on larpinq and again on filinq during the ADR-114
Reports rollout, both on `tests/e2e/app-chrome.spec.ts`.

**They do not conflict.** Running `prettier --write` and then `eslint` leaves
eslint at exit 0 in every app checked, so the order is: prettier first, eslint
second, then verify BOTH.

Two traps around it:

1. **Not every app has the prettier script.** planix (planninq) has only
   `lint`, and running prettier there actively fights the Nextcloud eslint style
   (prettier rewrote the file into double quotes and semicolons, producing 84
   eslint errors). So *check `package.json` first* rather than always running it.
2. **`prettier --check` on `src/manifest.json` may already fail on
   `development`** (integriq, openconnector). The manifest is usually NOT in the
   format glob (`{js,ts,vue,css,scss}` has no `json`), so leave it alone —
   reformatting it churns ~2000 unrelated lines.

Amending and force-pushing the fix is **blocked** by the
`block-fleet-force-push` hook. Land it as a follow-up `style(...)` commit.

Related: [[eslint-src-never-linted-tests-and-scripts]] — the same apps' `eslint src` once never linted
`tests/` at all.

## 🔴🔥 2026-09-08: THEY DISAGREE **BY CONSTRUCTION**, SO ESLINT IS NOT WEAK EVIDENCE, IT IS NONE

Three separate dossiq PRs were caught by `npm run format` after passing
`npx eslint` on the same tree, in one evening. The mechanism, which makes it
predictable rather than bad luck:

**`eslint-config-prettier` is installed.** It exists to switch eslint's
formatting rules OFF so prettier owns them. So an eslint pass says nothing at
all about formatting: not "probably fine", *nothing*, by design.

    npx eslint src tests    → 0     ← cannot fail on formatting
    npm run format          → fails ← the only instrument for it

They are also **separate CI jobs**, so a local sweep that runs one and not the
other reproduces neither.

🔑 The verification list must contain `npm run format` explicitly. This is the
same shape as every gate lesson in this repo: **a check that cannot fail on X
looks exactly like a check that passed on X.**

⚠️ Each of the three was a one-file cosmetic fix costing a CI round trip, so the
cost is not the diff, it is the loop.
