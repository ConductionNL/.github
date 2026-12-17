---
name: npm-unpublish-web-otp-without-authenticator
description: "How to run npm's 2FA-gated operations (unpublish, dist-tag rm) with a passkey and NO authenticator app — the three flags that all have to be right"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-15T18:40:26.241Z
  hub: evergreen-refs
  visibility: public
---

**Not every npm operation is 2FA-gated.** Measured on `@conduction/nextcloud-vue`
with a granular token that bypasses 2FA:

| operation | granular token |
|---|---|
| `deprecate` | ✅ works |
| `dist-tag add` | ✅ works |
| `dist-tag rm` | ❌ EOTP |
| `unpublish` | ❌ EOTP |

🔑 **`dist-tag add` is the escape hatch.** Re-pointing a retired tag at a current
version is strictly better than deleting it anyway — deleting strands whoever
follows it, moving carries them forward.

## For the genuinely gated ones, with a passkey and no authenticator

**All three of these have to be right, and each one fails differently:**

```
printf '\n' | script -qec \
  "npx -y npm@11 unpublish <pkg>@<ver> --auth-type=web --browser=false" /dev/null
```

- **npm@11** — npm 10.9.8 throws bare `EOTP` and offers **no link at all**.
  (npm 12 works too but demands Node ^22.22.2; 22.22.0 is not enough.)
- **a pty** (`script -qec`) — without one npm never offers the web flow.
- **`--browser=false`** — otherwise npm aborts with *"Set the BROWSER
  environment variable"* trying to launch a browser that does not exist in WSL.
- **ENTER on stdin** — npm blocks on *"Press ENTER to open in the browser..."*
  and its poll window lapses while it waits.

⚠️ **The URL is REDACTED to `***` on the error path AND in `~/.npm/_logs`.** It
is only printed in full on the success path, while npm is polling. Read it from
the live output.

⚠️🔥 **The window is ~5 minutes and `E404 ... /-/v1/done?authId=***` is what an
UNAPPROVED expiry looks like** — not a permissions problem. Four links expired
this way simply because they were issued before the human was at the keyboard.
🔑 **Issue the link as the LAST action of a turn, then hand back immediately** —
never issue one and then do minutes of other work.

Same flags apply to `npm login --auth-type=web` (which is NOT enough on its own
for unpublish — a logged-in web session still gets `EOTP`; the OTP challenge is
per-operation).

⚠️ **Run from a scratch dir, never `$HOME`** — in `$HOME`, `~/.npmrc` counts as
the *project* config and outranks the user config, giving 401 with a valid
token. See [[ncvue-semrel-publish-and-manual-fallback]].
