---
name: a-dark-token-on-body-never-reaches-an-alias-declared-on-root
description: "thematiq: custom-property aliases declared on :root (files.css --tq-files-*) resolve at :root, so a set's dark value set on body never reaches them; set the dark tokens on :root, with :not(#x) to beat the generated dark file"
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  visibility: public
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-18T04:48:53.342Z
---

18 Dec 2026, found by the build-officeeu-set lane on thematiq#3565: Office EU's dark values for Files text and lines did not apply. `css/workplace-apps/files.css` declares its aliases on `:root` (`--tq-files-*: var(--nldesign-...)`). A custom property that references another is resolved on the element that declares it, so the alias takes the `:root` value of the token. The set's dark override set the token on `body`, one level below, which the alias never sees.

**Rule:** a dark (or any scoped) value for a token that a `:root` alias reads must be set on `:root` itself, e.g. `:root:has(> body[data-themes*='dark'])`. That selector needs `:not(#x)` to beat thematiq's generated dark file, which uses `:root:is(:has(...))` and loads after the override.

**How to apply:** when a token "has the dark value" in DevTools on body but the element stays light, look for an alias declared higher up (on `:root`), and move the override there.

Related: [[an-app-sheet-sidebar-rule-loses-to-workplace-layout]], [[nextcloud-35-apps-render-under-content-vue-not-content]].
