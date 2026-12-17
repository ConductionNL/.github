---
name: hydra-gate-composer-cooldown
description: Verify every app's `.github/dependabot.yml` declares a `composer` package-ecosystem entry whose `cooldown.default-days` is at least 2 and whose `cooldown.exclude` contains `conduction/*`. Composer has no native equivalent to npm's `min-release-age` (gate 84) — composer/composer#12847 tracks the upstream request, unreleased. This gate polices the interim control — GitHub Dependabot's own native cooldown key. Full-tree, mandatory once a repo has a composer.json — same posture as gate 84 for package.json, so the gate cannot go quiet on a repo that never adopted the config.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, composer, dependabot, supply-chain, adr-093]
---

## Purpose

Composer packages get no cooldown before the fleet trusts them — unlike npm,
where gate 84 enforces a native `.npmrc` `min-release-age` window. Composer
has no equivalent mechanism yet (`composer/composer#12847`), and the two
third-party install-time plugins evaluated as a stopgap were both rejected
(ADR-093, proposed): one requires `php ^8.4` and breaks `composer install`
on the PHP 8.3 leg every core app's CI matrix tests; the other is
PHP-compatible but, like the first, is a ~3-month-old single-maintainer
package.

What the fleet uses instead is GitHub Dependabot's own native `cooldown:`
key on the `composer` package-ecosystem entry. This gate verifies it is
configured, and configured correctly, in `.github/dependabot.yml`:

1. a `composer` package-ecosystem entry exists at all
2. its `cooldown.default-days` is `>= 2`
3. its `cooldown.exclude` contains `conduction/*`

**Mandatory, not skip-until-adopted.** Once a repo has a `composer.json` —
i.e. it is a PHP/Composer app in this fleet — it is expected to have
adopted this, the same posture gate 84 takes for any repo with a
`package.json`. A gate that only checks a setting IF it is already present
never catches the repo that never adopted it, which is "declared gate,
enforced nowhere" — the exact failure shape gate 84 itself replaced.

**Full-tree, not diff-scoped** — for the same reason gate 84 is full-tree:
a diff-scoped version would report nothing on the ~99% of PRs that never
touch `dependabot.yml`, and a gate silent on nearly everything cannot
establish fleet-wide conformance, which is the entire point of it.

## Check

```bash
python3 scripts/lib/check_composer_cooldown.py .
```

Reads `.github/dependabot.yml` relative to the given repo path with a
hand-rolled indentation-aware scanner (no PyYAML — `hydra-gates` ships zero
third-party Python packages). Findings print to stdout as `FAIL  <reason>`
lines; a terminal `checked N composer cooldown setting(s) [full tree]: M
failure(s)` line always prints last. Exit codes: `0` clean, `1` findings,
`4` not applicable (no `composer.json`).

## Fix action

For a `FAIL`, add or correct the composer entry in `.github/dependabot.yml`:

```yaml
  - package-ecosystem: "composer"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10
    cooldown:
      default-days: 2
      include:
        - "*"
      exclude:
        - "conduction/*"
```

- **No `.github/dependabot.yml` at all** — create it with at least this
  composer entry (mirror the fleet's existing npm entry's `target-branch:`
  convention if that file sets one).
- **`cooldown.default-days` missing or `< 2`** — set it to `2`. `0` does not
  weaken the window, it disables it.
- **`cooldown.exclude` missing `conduction/*`** — add it. Without it the
  cooldown does not fail loudly on a fresh first-party release, it silently
  delays our OWN packages the same as everyone else's — the inverse of what
  the exclude exists to prevent (gate 84 measured this exact failure mode on
  `@conduction/nextcloud-vue` on 2026-08-15: an install without the
  exclusion resolved 2.0.7 instead of 2.3.0, and exited 0).

## Known pitfalls

- The scanner does not handle flow-style YAML
  (`cooldown: {default-days: 2, exclude: [conduction/*]}`) or YAML
  anchors/aliases. None of the fleet's `dependabot.yml` files use either; if
  a scan comes back structurally empty in an abnormal way, the checker
  reports a wiring-shaped fault rather than a silent pass — see the "checker
  fault" case in the gate's shell registration (`_helper_finished` guard in
  `run-hydra-gates.sh`).
- This gate only inspects `.github/dependabot.yml` at the repo root —
  Dependabot itself only ever reads that one path, so there is no alternate
  location to miss.
- This gate has no opinion on `target-branch:`, `open-pull-requests-limit:`,
  `schedule:`, or the `npm`/`github-actions` ecosystem entries in the same
  file — only the `composer` entry's `cooldown.default-days` and
  `cooldown.exclude`. `npm`'s equivalent settings are gate 84's job.

## Rationale

Without this gate, a repo can add a `composer` package-ecosystem entry to
`dependabot.yml` with no `cooldown` block at all — or one with
`default-days: 1` and no exclude, exactly softwarecatalog's state before
this gate's own fleet rollout — and nothing catches it. Because the gate is
full-tree and mandatory, it also catches the case a diff-scoped gate would
miss entirely: a repo that never touches `dependabot.yml` again after
adopting the config, and a repo that never adopts it at all.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when a
  repo's composer cooldown entry is fully compliant
- [examples/fail.log](examples/fail.log) — what stdout looks like when it
  is missing or misconfigured; per-finding detail is in
  `/tmp/hydra-gate-composer-cooldown-config.log`

Evals live in [evals/evals.json](evals/evals.json) — 5 scenarios (compliant
pass, cooldown too low, missing exclude, no composer entry at all, no
`dependabot.yml` at all — one more than gate 84's own coverage, since this
gate has an extra "file absent" branch gate 84's `package.json` check
doesn't need). Re-run via:

```bash
python3 .claude/skills/hydra-gates/eval_runner.py .claude/skills/hydra-gate-composer-cooldown/evals/evals.json
```
