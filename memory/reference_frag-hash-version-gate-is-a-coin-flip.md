---
name: frag-hash-version-gate-is-a-coin-flip
description: "ADR-037 folds an md5 of register.d fragments into the import version as `+frag.<hash>`, then gates with version_compare — so whether a genuine change imports depends on how two md5 hashes sort alphabetically"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-04T06:06:32.000Z
  hub: or-gotchas
  visibility: public
---

2026-08-04, investigating chronically slow `occ upgrade` on the shared dev instance.

ADR-037 lets apps drop `lib/Settings/register.d/*.json` fragments. To make
OpenRegister re-import when a fragment changes, `SettingsService::loadSettings()`
folds a signature into the version it passes to `importFromApp()`:

```php
$currentAppVersion .= '+frag.'.substr(md5($fragmentSig), 0, 8);
```

OpenRegister then gates with
`version_compare($incoming, $existing, '<=') === true` → skip.

🔑🔥 **`version_compare` does not treat `+...` as semver build metadata — it
compares it as more version parts, lexically.** So the gate's answer depends on
how the two md5 hashes happen to sort:

```
incoming 1.0.0+frag.abc12345  existing 1.0.0+frag.def67890  -> RE-IMPORT
incoming 1.0.0+frag.def67890  existing 1.0.0+frag.abc12345  -> SKIP
```

A real fragment change is skipped roughly half the time, and an unchanged config
re-imports roughly half the time. It is a coin flip in both directions.

⚠️ **Correctness is saved by a fallback, performance is not.** `ImportHandler`
(~line 1722) computes `$versionSaysSkip` and then STILL applies the update if
`schemaContentDiffers()` says the stored schema differs — added for #2075/#2082,
where a skipped-but-changed schema dropped columns and 500'd every read. So a
wrongly-skipped import is caught by content comparison; a wrongly-triggered one
is pure wasted work on every upgrade.

✅ `schemaContentDiffers()` itself is CORRECT and converges — measured: run one
skipped 35 schemas and updated 4; the immediately following run reported **0**
"content differs". So the differ is not the problem.

**Where the time actually goes**: `occ maintenance:repair` runs ~120 steps across
all apps. On this instance it stalls in OpenCatalogi's `InitializeSettings` →
`SettingsService::loadSettings()` ("Loading OpenCatalogi configuration… 0/2"),
which re-imports the whole publication register. Repair alone exceeds 7 minutes;
a full `occ upgrade` did not complete in 6 attempts.

**Fix direction** (not yet implemented): compare the fragment signature as an
EQUALITY check on a stored hash, not as a version ordering. `version_compare` is
the wrong tool for a digest — digests have no order. Keep the content-differs
fallback regardless; it is the only thing making the current scheme safe.

See [[or-broker-hostlocked-proxy-cannot-be-injected]] for the other
place a routing signal was misread as a verdict.
