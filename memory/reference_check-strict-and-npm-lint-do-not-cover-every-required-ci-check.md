---
name: check-strict-and-npm-lint-do-not-cover-every-required-ci-check
description: "CLAUDE.md's pre-push gate (composer check:strict + npm run lint) omits the required CI checks `Frontend Check (format)` (prettier --check) and `Frontend Check (test:l10n)`, so a PR can be fully green locally and still land three red checks"
metadata:
  node_type: memory
  type: reference
  originSessionId: f737b107-b14a-4455-8b30-9acb0adae439
  modified: 2026-09-19T15:27:33.267Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

**2026-09-19, buildiq PR #894.** I reported a PR as fully green having run exactly
what CLAUDE.md prescribes. CI came back with **3 failing checks**: `quality /
Frontend Check (format)`, `quality / Frontend Check (test:l10n)`, and
`quality / Quality Report` (the summary, which fails because the other two do).

The two gate commands do not contain those checks. Measured on buildiq:

| Command | What it actually runs |
|---|---|
| `npm run lint` | `eslint src tests scripts` — **no prettier** |
| `composer check:strict` | `lint phpcs phpmd psalm phpstan test:all gates` — **no prettier, no l10n** |
| `npm run format` | `prettier --check "**/*.{js,ts,vue,css,scss}"` — required in CI, run by neither |
| `npm run test:l10n` | `node tests/l10n/check-l10n.js` — required in CI, run by neither |

## Why this matters more than a missing lint rule

CLAUDE.md's verification order says `check:strict` plus `npm run lint` is the
whole pre-push suite, and that "merge on local green stays the policy". Both
sentences are true only if local green means what CI means. Here it does not, so
following the instruction exactly still produces a red PR — and the failure is
attributed to the change rather than to the gate's coverage.

`format` is the likelier of the two to bite, because prettier disagrees with
eslint about things eslint does not check at all, and nothing in the prescribed
loop ever runs it.

## How to apply

- 🔑 Before pushing a JS/Vue/CSS change in a fleet app, also run:
  `npm run format` and `npm run test:l10n`. Add them to whatever you treat as
  the pre-push suite; `check:strict` is not it.
- 🔑 The general move: **read the repo's CI workflow for the list of REQUIRED
  checks and diff it against what the local gate command runs**, rather than
  trusting a prose description of "the full suite". See
  [[the-instrument-answers-about-something-adjacent]].
- Both are read-only (`prettier --check`, not `--write`), so they are safe to run
  in a checkout another agent is using — though the result then describes that
  agent's working state, not yours.
- Worth fixing in `apps-extra/.claude/CLAUDE.md` so the prescribed loop matches
  the required checks. Related gap found the same day:
  [[claude-md-mandates-a-diff-check-script-that-does-not-exist]].

**Confirmed again 2026-09-22 on buildiq, and the gap is far wider there than
in dossiq.** Required by `code-quality.yml` and in NEITHER `composer
check:strict` NOR `npm run lint`: `format`, `test:l10n`, `check:l10n-js`,
`check:schema-l10n`, `check:manifest`, `check:gitignore`, `check:nc-floor`,
`stylelint` and `Lockfile Sync`. Two of them (`check:l10n-js`,
`check:schema-l10n`) genuinely failed on a lane's first pass, so this is not
theoretical. The list is PER REPO: read the workflow in the repo you are in,
diff it against the command you ran, and run the difference.

**2026-09-22, integriq: a required-check list can live in a workflow INPUT,
not a job.** A lane read `.github/workflows/code-quality.yml` for job names,
ran three of the six frontend legs, and `check:schema-l10n` went red on
`development`, taking `Quality Report` with it. The list was line 428:

```yaml
frontend-checks: '["build", "check:specs", "test:l10n", "format", "check:schema-l10n", "check:l10n-js"]'
```

🔑 Reading the workflow for JOB names is not reading it for CHECKS. Grep the
workflow for the `-checks:` inputs it passes to the shared workflow too.
`check:schema-l10n` is a ratchet with baseline `{"uncovered": 0}`, so ANY new
schema string reddens it.
