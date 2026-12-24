---
name: 2026-08-07-dependency-and-playwright-handover
description: "Handover for 2026-08-07: what landed in the dependency/CI-truthfulness sweep, and the 6 items that are BLOCKED — on the human, on a peer session, or on work too large for one session."
metadata:
  node_type: memory
  type: project
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-07T09:04:01.787Z
  hub: hub_history
  visibility: public
---

## Landed 2026-08-07 (all merged to `development`, each verified `state,mergedAt`)

- **Gate infra** `.github` #148/#149/#150/#151/#168/#173/#180/#181/#184
- **Fleet UNPINNED** — 18 repos, 0 `hydra-gates-ref` pins. At v1.3.0/v1.4.0 the
  gates job **failed outright and gated NOTHING**; 12 repos went failure→success.
- **CVE-2026-67434** (php_codesniffer OS command injection) closed **fleet-wide**
- **ADR-040 preludes** openbuild#138, procest#752, scholiq#288 + hermiq#163
- **zaakafhandelapp RETIRED** — 4 branches rescued, **2 reachable only from LOCAL
  TAGS** (31-language i18n + a translation-parity gate). A branches-only sweep
  would have destroyed them. 1.6 GB removed.
- **Dependency hygiene** — axe-core→devDeps ×12, dead remark ×4 (16 decls), dead
  runtime deps ×3, pipelinq `nextcloud/ocp`→require-dev, petstore nc-vue→2.2.0-vue3.6
- **softwarecatalog#450** — 4 **MISSING** mailer bridges; sendgrid/mailgun/postmark/
  ses threw `UnsupportedSchemeException` at **SEND** time
- **openconnector#1173/#1171** — NC floor 28→32, refs→stable32/33, IResult mock
- **scholiq#280** — Playwright enabled. **15 of 16 repos now have it ON.**
- **18 GB disk recovered** — `/` was at **100% / 82 MB free**, which silently
  corrupts tooling (`errno=28` reads exactly like a lint failure).
  `gate19-worktrees` had grown to **53 GB**. Sweep `node_modules`/`vendor` there
  periodically; some are root-owned (docker) and need `docker run … rm -rf`.

## BLOCKED — do not re-attempt without resolving these

1. **petstore#39 → `beta`** — pins **UNPUBLISHED** nc-vue `3.0.0-vue3.4`;
   `npm ci` on the UNCHANGED branch is `rc=1 E404`. **`beta` is human-gated** —
   the 08-05 authorisation covered `main` only. Needs the human.
2. **shillinq#440** — the last repo with Playwright off (**39 specs never run**).
   A **peer session owns it**; my duplicate push was correctly rejected and their
   branch verified unchanged. 5+ failures and **no `development` PR-run baseline
   exists**, so "is it a regression?" is not answerable. Leave it.
3. **Playwright GREEN fleet-wide** — enabled ≠ green. Several suites are honestly
   red by design (decidesk#410, openbuild#133, scholiq#280 all merged *while red*,
   deliberately). Getting them green is a **multi-session programme**, not a task.
4. **openconnector#1174** — `nextcloud/ocp: dev-stable29` vs an NC32 floor.
   Blocked by a measured chain: `ocp ^32 → psr/log ^3.0.2 → symfony/console must
   leave ^5.4`, and console is a **direct** require. Needs its own PR.
5. **Build-toolchain → devDeps (~72 decls, 16 repos)** — DEFERRED with
   measurement: **nothing installs production-only** and these apps ship a
   committed `js/`, so it is semantically correct with **zero measured effect**
   against 16 repos of lockfile churn. Needs a human call to override.
6. **OR#2184** — a commit titled *"untrack **generated** js/"* deleted files that
   are **not** generated (`webpack.config.js` says so verbatim); merging would
   404 the service worker and break web push.

## 🔑 Rules earned today

- **A repo's `development` PUSH run is NOT a baseline** — base auto-detects to
  `origin/development` which *is* HEAD ⇒ exit 99. Use its last **pull_request** run.
- **`git clone --branch X` sets a SINGLE-BRANCH fetch refspec**, so `git fetch`
  never creates `origin/<other>` — my push-verification reported 4 false
  "DID NOT LAND". Verify with **`git ls-remote`**.
- **Piping into `tail`/`head` DISCARDS exit status.** Capture `$?` directly.
- **`gh repo clone` into `/tmp` is broken here** (`git: 'remote-https' is not a
  git command`) and fails *silently* inside `&&`. Plain `git clone` works.
- A grep for a bare string **matches every comment ABOUT a thing** as readily as
  a use of it — cost false findings twice (gate-64, `@vue/compat`).

Related: [[nc33-expanded-iresult-mock-pins-suite]],
[[oversized-run-step-makes-workflow-unresolvable]], [[dead-gates]].
