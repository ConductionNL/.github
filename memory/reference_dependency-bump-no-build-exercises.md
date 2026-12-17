---
name: dependency-bump-no-build-exercises
description: "hydra's nextcloud-test image was unbuildable for two months — a PHP 8.5 bump broke the NC install, hidden because every build pulled the pre-bump PUBLISHED image instead of rebuilding"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-07-29T11:52:41.077Z
  hub: evergreen-refs
  visibility: public
---

2026-07-29, found while attempting hydra's first builder dispatch. `hydra-builder`
could not be built at all:

```
This version of Nextcloud is not compatible with PHP>=8.5.
You are currently running 8.5.6.
```

hydra#293 (2026-05-27) bumped `images/nextcloud-test/Dockerfile` from
`php:8.3-cli-bookworm` to `php:8.5-cli-bookworm`. Nextcloud stable32 **refuses to
install on PHP ≥ 8.5**, so `occ maintenance:install` exits non-zero and the layer
fails. Fixed by pinning back to 8.3 (hydra#398).

## 🔑 Why it hid for two months

`hydra-builder` consumes the image via
`COPY --from=codeberg.org/conduction/hydra-nextcloud-test:stable32`. The
**published** image predated the bump, so every builder build pulled that good
copy rather than rebuilding from the Dockerfile. **No build ever executed the
broken instruction.** It surfaced only when the published image became
unavailable and a local rebuild was forced.

**A dependency bump that no build exercises is not verified.** A digest pin that
only ever resolves through a cached publish is a pin in name only. Same family as
[[semrel-green-release-publishes-nothing]] and the stubbed-library trap
in [[api-green-is-not-ui-green]]: *a plausible signal the plumbing
quietly disconnects.*

## Two signals that were already in the file

- The comment **directly above** the `FROM` still said "Resolves to
  php:8.3-cli-bookworm".
- `images/builder/Dockerfile:46` still documented that everything runs PHP 8.3.

The bump changed the pin without changing either. 🔑 When an automated bump edits
a pinned line, grep for prose that restates the pinned value — comments do not
get bumped.

## Related environment facts

- The Codeberg container registry for `conduction` returns **no packages** — base
  images referenced as `codeberg.org/conduction/*` may simply not resolve. Build
  locally from `images/nextcloud-test/Dockerfile` and tag it with the expected
  reference so `COPY --from` finds it.
- ⚠️ Docker Desktop's `credsStore: desktop.exe` helper intermittently fails with
  `error getting credentials - err: exit status 1`; a plain retry of the same
  `docker pull` usually succeeds.
