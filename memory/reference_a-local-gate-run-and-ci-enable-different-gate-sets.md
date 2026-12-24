---
name: a-local-gate-run-and-ci-enable-different-gate-sets
description: "learniq build 2026-09-26: 13 lanes ran composer check:strict, npm lint/format/l10n and run-hydra-gates.sh green, then a one-time CI read found 35 of 51 PRs red on NEW findings: check:schema-l10n keys (26 PRs), hydra gate-101 demo-data seed rows (19), gate-51 property titles and coverage drops (5 each), gate-7 no-admin-idor on 4 portaliq PRs. gate-101 never ran locally. Read CI once per PR at the end of a lane."
metadata:
  node_type: memory
  type: reference
  originSessionId: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f
  modified: 2026-09-26T13:12:43.275Z
  hub: hub_release-and-branch-protection
  visibility: public
---

**What happened.** Every lane in the learniq build followed CLAUDE.md's verification order and reported green locally: `composer check:strict` exit 0, `npm run lint`, `format`, `test:l10n`, and `hydra/scripts/run-hydra-gates.sh --scope-to-diff` "all applicable gates green". A one-time read of CI across the 51 PRs afterwards found 15 fully green and 35 red on findings the PR itself introduced. The gaps between local and CI: `check:schema-l10n` (a Frontend Check job, not in `npm run lint`) wants a catalogue key for every new schema string; hydra `gate-101 demo-data-coverage` (ADR-111: every schema needs a seed row) was enabled in CI and not in the local runner's applicable set; `gate-51 schema-property-titles`; the PHPUnit coverage guard; and `gate-7 no-admin-idor`, which is security-relevant and hit four portaliq controllers. An earlier reference already records that `format` and `test:l10n` are missing from the pre-push gate ([[check-strict-and-npm-lint-do-not-cover-every-required-ci-check]]); this adds the hydra gate set and the schema-l10n check.

**Why it matters.** "Local green" is the verification the process relies on because CI is not polled. When the local gate set is a subset of CI's, every PR reaches review with a red it could have fixed in the lane, and 35 PRs needed a second pass by 12 lanes.

**How to apply.** In every lane brief: after the push, read the PR's checks ONCE (`gh pr checks <n>` plus `--log-failed` on reds), classify NEW against INHERITED, fix NEW on the same branch, push once more, stop. Before that, run the checkers that CI runs and the local runner does not: `npm run check:schema-l10n`, the gate-101 and gate-51 scripts under `hydra/scripts/lib/`, and the gate-7 checker for any new controller method. Better: make the local runner's applicable set equal CI's (hydra issue), then this note retires.


**Addition 2026-09-29 (build-all programme):** the required `quality / Hydra Gates` job runs `hydra-gates@main` at FULL scope with `--require-full-coverage`, while lanes ran the vendored v1.16.1 diff-scoped. So one inherited finding (an icon used in the register but missing from src/icons.js, gate-60) turned every PR of a stack red in CI and was invisible locally: integriq #2277-#2288, planninq #748-#754, filinq #1266. Working reproduction: `~/memcap-work/build-all/planninq/ci-gates.sh`. Also found the same day: required npm checks missing from lane scripts (humaniq check:manifest-parity, integriq stylelint, portaliq check:reuse + build).

Addendum (c16bbb9a, 2026-09-27): gate-60 (`check_icon_vocabulary.py`) also scans the `icon` fields of schemas in `lib/Settings/*register*.json`, not only `src/manifest.json`; a diff-scoped run calling gate-60 N/A because no manifest changed is wrong when schemas were added (5 portaliq PRs red in CI). `SleepOutline` does not exist in vue-material-design-icons; pick schema icons only from names registered in `src/icons.js`.
