---
name: a-linter-with-no-config-lints-nothing-and-looks-like-a-lint-failure
description: eslint 10 with only a legacy .eslintrc.cjs exits 2 having linted zero files, and the red CI cell is indistinguishable from ordinary lint findings
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

`@nextcloud/eslint-config@9` pulls **eslint 10**, which reads flat config
(`eslint.config.*`) **only**. An app still carrying `.eslintrc.cjs` fails with:

```
ESLint couldn't find an eslint.config.* file.
```

It did not report findings and fail. It **linted nothing** and exited 2 — and
the red CI cell looks exactly like an ordinary lint failure, so nobody reads
the log. versioniq's whole Vue + TypeScript layer had been unchecked.

Turning it on surfaced **266 real problems** (212 auto-fixable).

⚠️ The peers are load-bearing and were **entirely absent** — `eslint` itself was
never declared, nor `vue-eslint-parser`, `@typescript-eslint/parser`,
`eslint-config-prettier`. Without that chain every SFC fails to parse, and
eslint reports a parse failure as ONE finding and lints nothing else in the
file: the Vue layer goes unchecked while the problem count looks small.

**How to apply:** an eslint red cell is a question, not a finding count. Read
the log for "couldn't find an eslint.config" before triaging any numbers, and
check the app actually declares eslint. `hrmq/eslint.config.mjs` documents
itself as the fleet's canonical shape — copy it, change only the last block.

Related: [[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[a-long-red-suite-trains-you-to-dismiss-real-defects]].
