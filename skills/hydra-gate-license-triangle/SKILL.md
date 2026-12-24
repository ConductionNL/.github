---
name: hydra-gate-license-triangle
description: Verify per-file `@license` PHPDoc tags in `lib/**/*.php` agree with the `license` field in `composer.json`. Catches drift like a PR that bumps composer.json to EUPL-1.2 while shipping new files with `@license MIT` headers. Gate-1 (SPDX) only checks PRESENCE of the tag; this gate checks the VALUES line up. Conduction convention is `EUPL-1.2` everywhere — a `licence` element set to `agpl` in `appinfo/info.xml` is the documented exception (Nextcloud appstore taxonomy, per ADR-014).
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, license, eupl, adr-014]
---

## Purpose

A Conduction app declares its license in three locations:

1. `composer.json` `.license` field
2. `appinfo/info.xml` `<licence>...</licence>` element (Nextcloud appstore signal)
3. Per-file `@license` PHPDoc tag in every `lib/**/*.php` file

Gate-1 (SPDX) verifies the per-file tag is PRESENT. This gate verifies the VALUE matches `composer.json`'s license declaration. Drift is observable when a PR bumps `composer.json` to `EUPL-1.2` but ships new files with `@license MIT` headers (or vice versa).

**Exception per ADR-014**: `appinfo/info.xml`'s `<licence>agpl</licence>` is the appstore-required signal that the app is published under EUPL-1.2 (the Nextcloud appstore taxonomy pre-dates EUPL). This gate does NOT check `info.xml` — only `composer.json` ↔ per-file `@license`.

## Check

```bash
# Read composer.json's declared license
COMPOSER_LIC=$(python3 -c "import json; print(json.load(open('composer.json')).get('license',''))")
# Find any lib/**/*.php file whose @license differs (scoped to PR diff via _in_scope)
find lib -type f -name '*.php' | while read php; do
    FILE_LIC=$(grep -oE '^[[:space:]]*\*[[:space:]]*@license[[:space:]]+[^[:space:]*]+' "$php" | head -1 | awk '{print $3}')
    [ -n "$FILE_LIC" ] && [ "$FILE_LIC" != "$COMPOSER_LIC" ] && echo "DRIFT: $php = $FILE_LIC, composer = $COMPOSER_LIC"
done
```

Drift entries land in `/tmp/hydra-gate-license-triangle.log` as one line per offending file.

## Fix action

For each drift entry:

1. **If composer.json is correct (EUPL-1.2) and the file is wrong** — edit the file's `@license` tag to match: `* @license   EUPL-1.2 https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12`
2. **If the file is correct (EUPL-1.2) and composer.json is wrong** — edit composer.json's `license` field. Note: this also affects every other file in lib/ — verify the whole project agrees first.
3. **If both are wrong** — escalate. License declarations are a legal artifact; ADR-014 says Conduction convention is `EUPL-1.2`. Drift to anything else needs a deliberate decision.

## Known pitfalls

- The gate parses the per-file `@license` value with awk `{print $3}` on a line like ` * @license EUPL-1.2 <url>`. If your `@license` tag is on a non-standard line shape (e.g. inline with other text), the parser misses it. Use the canonical shape: one ` * @license   <SPDX-id> <url>` line in the PHPDoc.
- The gate is scope-aware (ADR-020) — pre-existing files outside the PR diff are not checked. Inherited debt in unchanged files is informational.

## Rationale

Without this gate, gate-1 happily passes a PR shipping `@license MIT` files alongside `composer.json` claiming EUPL-1.2 — both files have @license tags, just different values. Discovery happens at appstore-submission time or via REUSE compliance audit, days/weeks after the merge.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds drift; per-finding detail is in `/tmp/hydra-gate-license-triangle.log` so the builder/reviewer can read line-by-line. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.

Evals live in [evals/evals.json](evals/evals.json) — 3 scenarios (positive drift / negative match / info.xml carve-out) exercised by `/home/wilco/hydra/.claude/skills/hydra-gates/eval_runner.py`. Re-run via:

```bash
python3 .claude/skills/hydra-gates/eval_runner.py .claude/skills/hydra-gate-license-triangle/evals/evals.json
```
