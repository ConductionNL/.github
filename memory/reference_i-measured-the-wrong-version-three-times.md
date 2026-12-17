---
name: i-measured-the-wrong-version-three-times
description: Three wrong diagnoses in one session, each from testing a real artifact that answered about a different world than the one in question
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

🔴🔥**I PUBLISHED THREE WRONG CAUSES IN ONE SESSION. EVERY ONE CAME FROM
MEASURING A REAL ARTIFACT THAT WAS ANSWERING ABOUT A DIFFERENT WORLD.**

**1. hermiq#359 — "composer-patches 2.x cannot apply our patches."** Wrong. The
patches are written for llphant **1.0.x**; the PR's branch is from 2026-08-17,
when hermiq required `^0.9.3`, so it resolves **0.9.12**. `development` requires
`^1.0` and resolves 1.0.1, where both patches apply **clean**. 1.x shells out to
GNU `patch` (fuzzy, survived the mismatch); [2.x dropped `patch` and applies with
`git`](https://docs.cweagans.net/composer-patches), which has NO fuzz. So it is
**a stale base meeting a stricter patcher — a rebase, not a migration.**
🔑**the discriminator was the CONSTRUCTOR SIGNATURE in the patch's context**
(`private readonly LoggerInterface $logger = new NullLogger()` in 1.0.1 vs
`?LoggerInterface $logger = null` in 0.9.12) — a fact about the world that
separates the two hypotheses, not an argument for one.

**2. nextcloud-vue "2.0.5 added @vue-flow".** Wrong version — I read
`package.json` on `main`, which trails published releases (semantic-release
bumps at publish without committing back). npm: 2.11.1 = 34 deps, no vue-flow;
**2.15.0** = 38, adds all four.

**3. "openregister#2634 is blocked by the ruleset's approval requirement."**
Wrong. `gh pr merge` said **"Pull Request is still a draft"**. The ruleset was
the explanation already in my hand, so I stopped looking.

🔑**BEFORE TESTING A FIX, PIN THE VERSION THE FAILING ENVIRONMENT ACTUALLY
RESOLVES** — read it from the failing log or the lock, not from the tag, the
default branch, or the repo's own `package.json`. A tag tarball is not
necessarily the `dist` reference (packagist gives an exact commit;
`theodo-group/LLPhant` even redirects to `LLPhant/LLPhant`).

Peer's parallel instance the same day: `gh api /repos/.../contents/...` with no
`?ref=` defaults to the DEFAULT branch, so a fleet-wide sweep measured stale
`main` copies while the fleet works on `development`. Effective branch rules need
`/repos/{o}/{r}/rules/branches/{branch}` — the classic protection endpoint 404s
when protection is a RULESET, and reports that as "not protected".
