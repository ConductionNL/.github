---
name: hydra-gate-connections-declaration
description: Validate lib/Settings/connections.json, the file an app uses to list its outside connections for integriq's connection registry (hydra#667, design D2). Four rules. The file matches integriq's JSON Schema, `app` equals the id in appinfo/info.xml, every connection key is unique, and every settingsUrl anchor of the form section-name is defined under src/ or templates/. Diff-scoped on the delta base. Ships as a warning, not blocking. Gate-116 in run-hydra-gates.sh. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, integriq, connections, settings]
---

## Purpose

An app lists its outside connections in `lib/Settings/connections.json`. Integriq reads that file and turns each entry into one row on the connections page, in the app's own Integrations page and in integriq's overview.

Integriq refuses a file it cannot trust, and the refusal is silent. The app just has no rows, and nothing on the page says why. This gate catches the same problems when the change is reviewed.

The contract is design D2 of `openspec/changes/connection-registry/design.md` in hydra.

## The four rules

1. **Schema.** The file validates against `scripts/schemas/connections.schema.json` in the gate package. That file is a vendored copy of integriq's `lib/Settings/connections.schema.json`. Its `$comment` names the integriq commit it came from, and the checker refuses to run on a copy that does not.
2. **App id.** `app` equals `<id>` in `appinfo/info.xml`. Integriq refuses a file whose app differs from the app it was read from.
3. **Unique keys.** A row is keyed by app and key, so a second connection with the same key overwrites the first.
4. **Anchors exist.** A `settingsUrl` ending in `#section-<name>` needs an element with that id somewhere under `src/` or `templates/`. Otherwise the link opens the settings page at the top.

For rule 4, a copy of the link itself does not count. `#section-zgw` in a manifest is a link, not the section. `section-zgw-extra` does not define `section-zgw` either. Files under `node_modules/`, `vendor/`, `dist/` and `build/` are ignored.

## Scope

This is a delta gate. It keys on the delta base, like gates 101 and 108, not on `--scope-to-diff`.

The declaration is judged when the change touches one side of a rule:

- `lib/Settings/connections.json` itself;
- `appinfo/info.xml`, for rule 2;
- anything under `src/` or `templates/`, for rule 4. You can rename a settings section without touching the declaration, and the link breaks all the same.

A change that touches none of these is **NOT APPLICABLE**, even when the file on the base already carries a finding. Inherited debt is not the change's problem. With no delta base the gate is also NOT APPLICABLE, never PASS.

## Verdicts

| Verdict | When |
|---|---|
| PASS | The file was judged and nothing was found. The run prints `[gate-116] [connections-declaration] checked 1 declaration file(s), 0 finding(s)`. |
| WARNING | Findings. They are listed in the run output and in `hydra-gate-connections-declaration.log`. The merge is not blocked. |
| FAIL | Findings, with `HYDRA_GATE_CONNECTIONS_DECLARATION_BLOCKING=1` set for the repo. Also: the checker, `node` or Ajv is missing, or the vendored schema is unreadable. Validation that did not happen is not a pass. |
| NOT APPLICABLE | No declaration, no delta base, or a change that touches no side of a rule. |
| SKIPPED (wiring) | The checker exited without its terminal `checked` line. A crash is not a finding. |

It ships as a warning under the fleet rule for new gates: the package resolves at `@main` for all 21 core apps, so a blocking gate would land everywhere the minute it merged. A repo that wants it to block sets `HYDRA_GATE_CONNECTIONS_DECLARATION_BLOCKING=1`.

## Fixing a finding

- **Schema.** Read the pointer in the message. `/connections/0 must NOT have additional properties (setingsUrl)` is a misspelled property. Keys are lowercase words joined by hyphens.
- **App id.** Set `app` to the id in `appinfo/info.xml`. When the app id is being renamed, both move in the same change.
- **Duplicate key.** Give the second connection its own key. Keys are frozen once shipped, so rename the new one, not the one already in production.
- **Missing anchor.** Give the settings section the id the link names, for example `<NcSettingsSection id="section-zgw" ...>`. Or change `settingsUrl` to the id that exists. Omit `settingsUrl` when the connection has no settings section.

## Running it

In a container or a local checkout, through the runner, with a base:

```bash
./scripts/run-hydra-gates.sh --base origin/development
```

The checker on its own, judging the file whatever changed:

```bash
node vendor/conduction/hydra-gates/hydra-gates/scripts/lib/check_connections_declaration.js .
```

Exit codes: 0 clean, 1 findings, 2 vendored schema unreadable or unsourced, 3 Ajv not resolvable, 4 nothing in scope. Ajv resolves from the app's `node_modules` first, so `npm ci` in the app is enough.

## Updating the vendored schema

Integriq owns the schema. When integriq changes it, copy the file into `hydra-gates/scripts/schemas/connections.schema.json` in ConductionNL/.github, and change the commit sha in two places together: the schema's `$comment` and `SOURCE_COMMIT` in `check_connections_declaration.js`. The checker's self-test fails when the two disagree.

## Tests

- `scripts/lib/test_check_connections_declaration.js`: one planted defect per rule, the near misses a widened or narrowed checker would get wrong, and the tooling arms.
- `scripts/lib/test_gate116_connections_declaration_scope.sh`: the runner over a real git history. Warning, not blocking, inherited debt, the two-sided anchor rule, no base, and the per-repo promotion.
