---
name: hydra-gate-security-change-has-tests
description: Enforce that PRs touching security-sensitive files (auth, CSRF, session, permission, URL parsing, cryptographic helpers) also touch at least one file under `tests/`. Observed 2026-07-03 on opencatalogi#85 (WOO-516 SSRF hardening) and opencatalogi#86 (WOO-515 DELETE UUID collision scope) — both shipped security-adjacent changes with zero test files touched, and both had blockers surface only via manual code review. Diff-scoped per ADR-020 — legacy security debt in untouched files never blocks a PR. **Enforcement requires `--scope-to-diff` mode** (full-repo runs silently PASS because there is no diff to classify). Invoked by the builder before push (in diff mode), the reviewer's mandatory block, and the fixer during a retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, security, testing, adr-005, adr-008]
---

## Purpose

Security-adjacent changes without tests are the single most common source of "we found a subtle bug on round 2 of review" in Conduction app PRs. Both opencatalogi#85 (default-port normalization, IPv6 alias parsing) and opencatalogi#86 (uncaught `DoesNotExistException` on scope-mismatch) shipped without test files touched — and both had real blockers that only surfaced in manual review.

This gate implements the simplest possible enforcement: **if the PR touches security-sensitive code, it must also touch tests.** It does not check the tests are *good* — it only checks presence, so that the author has to make a deliberate decision to skip.

## What triggers the gate

A file in the PR diff is considered security-sensitive when its path OR its content matches any of:

**By path** (any `.php` under `lib/`):
- `*/Auth/*`, `*Auth*.php`
- `*/Session/*`, `*Session*.php`, `*/Csrf/*`, `*Csrf*.php`
- `*/Permission/*`, `*/Rbac/*`, `*/Authorization/*`

**By content** (any `.php` under `lib/`, `.vue`/`.js`/`.ts` under `src/`):
- `#[NoAdminRequired]`, `#[AuthorizedAdminSetting]`, `@NoAdminRequired`, `@NoCSRFRequired`, `#[PublicPage]`
- `parse_url`, `parse_str`, `hash_equals`, `password_verify`, `random_bytes`
- `IUserSession`, `->getUID()`, `getSecureRandom`
- `csrf`, `CSRF`, `requesttoken`

Any changed file matching triggers the "security PR" classification.

## The check

```bash
./scripts/run-hydra-gates.sh --scope-to-diff [--base origin/development] [app-dir]
# gate-47 line: [gate-47] security-change-has-tests: PASS | FAIL — N security-touching change(s) without a test co-change
```

Under `--scope-to-diff`:

1. Collect the PR's changed file list (via `git diff --name-only $BASE...HEAD`).
2. Partition into security-touching (per rules above) vs other.
3. If any security-touching files are present, verify the SAME PR diff also touches at least one file under `tests/` (`.php` or `.spec.*`).
4. If not, the gate fails with the security-touching file list — the author must add at least one test or explicitly opt out (see below).

Failures list is written to `/tmp/hydra-gate-security-change-has-tests.log`.

## Opt-out (deliberate)

A PR touches security-sensitive code but genuinely requires no test — e.g. a pure docstring-only PR, a one-line comment update, or a config-key rename with no behavioural change. The escape hatch:

```
# In the PR body OR in the commit message of the head commit:
[hydra-gate-security-change-has-tests exclude] <reason>
```

The reason must be at least 20 characters. The gate greps the head commit message and the PR body via `HYDRA_GATE_PR_BODY` (set by the reviewer/orchestrator).

## Fix guidance

Two paths:

1. **Add a test** — even a single happy-path assertion for the change is enough. For URL-canonicalization changes (opencatalogi#85), a table-driven `DirectoryServiceSelfInstanceTest::testIsSelfInstance` with one row per edge case is the canonical shape. For exception-translation changes (opencatalogi#86), a `->willThrowException(new DoesNotExistException(...))` mock + assert on the response.
2. **Use the opt-out** — but document why. Reviewers will read the reason and can push back if it's flimsy.

## Guardrails

- Never block a full-repo run — this gate is a no-op outside `--scope-to-diff` mode; enforcement requires a base ref.
- Never report a file outside the PR diff as a violation — classification is diff-scoped per ADR-020.
- Never treat an opt-out with a `<reason>` shorter than 20 characters as satisfied — the length threshold is deliberate.

## Related

- ADR-005 (security) — the ADR this gate operationalises.
- ADR-008 (testing) — the coverage expectations.
- ADR-020 (`gate-scope-to-pr-diff`) — why untouched legacy files don't block.
