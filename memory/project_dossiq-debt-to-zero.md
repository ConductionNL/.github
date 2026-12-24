---
name: dossiq-debt-to-zero
description: "dossiq annotation debt cleared to zero 2026-09-04 (eslint 823→0, phpcs 435→0) and the demo-data path fixed end to end; four defects found by doing it"
metadata:
  node_type: memory
  type: project
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T19:34:11.034Z
  hub: hub_programmes
  visibility: public
---

✅ **2026-09-04.** dossiq `development` at zero annotation debt, E2E green, no
open PRs into `development` beyond the release treadmill.

| check | before | after |
|---|---|---|
| eslint | 823 warnings | **0** |
| phpcs | 435 warnings | **0** |
| E2E | 1 failed on every CI run since 09-03 | **171 passed, 0 failed** |

**Merged:** dossiq #1796 (proposals retired → [[proposals-are-cases]]),
#1808 (annotation debt + demo re-install), #1812 (apexcharts removed),
#1814 (demo references resolve), #1816 (install() complexity);
openregister #3410 (importer reports `unchanged`).

**Four defects found by doing the debt, none of them the debt itself:**

1. 🔴 **`NcButton` used 3× in `CaseTypeList.vue`, registered nowhere.** Those
   buttons could not render. `vue/no-undef-components` had been reporting it as
   one warning among 822.
2. 🔴 **The demo import reported failure on every re-install**, breaking the
   promise its own UI makes ("safe to run more than once"). The importer could
   not distinguish "nothing needed storing" from "everything failed", which is
   what openregister#3410 fixes → [[read-the-exit-code-not-the-summary-line]].
3. 🔴 **The demo dataset shipped 360 of 360 references dangling** →
   [[the-demo-dataset-shipped-360-dangling-references]].
4. 🔴 **`composer phpmd` was OOM-killed and reported it as a pass** →
   [[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]].

**The through-line, worth carrying:** every instrument lied at least once. A
printed summary (eslint `0 errors`, exit 2), a sibling checkout, a pre-commit
hook that undid an edit inside the commit that made it, a `CONFLICTING` PR
showing four green checks while running none of the real ones, and an
OOM-killed linter. **Read `$?`, count the checks, ask the remote.**

🔑 **The e2e rig lives at `~/e2e-dq/`** (compose.yaml + provision.sh, kept
OUTSIDE the session scratchpad because /tmp is wiped). `docker compose -p dq-e2e`
on :8666, then `bash ~/e2e-dq/provision.sh`. It runs `occ upgrade` before
seeding: copying a newer app build over a running instance puts Nextcloud into
upgrade-required mode, where every request answers 503 and globalSetup cannot
log in. The suite CREATES case types, so a rig that has run it twice no longer
resembles CI's fresh instance: `down -v` between judgement runs.

⚠️ **This box is much slower than CI** (a 90s spec timeout fails here and takes
8.8s there), and it shares CPU with other sessions' Playwright runs. A timeout
here is not a defect; an assertion failure is.
