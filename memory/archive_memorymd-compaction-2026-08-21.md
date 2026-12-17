---
name: memorymd-compaction-2026-08-21
description: Verbatim bullets trimmed from MEMORY.md on 2026-08-21 to meet the index size cap — full inline elaborations preserved here
metadata:
  node_type: memory
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-21T12:47:24.699Z
  hub: hub_history
  visibility: public
---

# MEMORY.md compaction archive — 2026-08-21

Original verbose index bullets, preserved verbatim before compression. The linked reference files remain the canonical detail.

## Release plumbing
- 🔴🔥**A RELEASE WORKFLOW THAT RELEASES ITS OWN BUMP — 91% of opencatalogi's last 100 dev commits were the loop, ~1 cycle/10min, version never advancing** → [release-loop](reference_a-release-workflow-that-releases-its-own-bump.md). The bump commit has `[skip ci]`; **the MERGE commit does not.** 🔑**it never looks like a loop — each run is a legit release; the damage is that dev never settles and CANCELS ITS OWN CI.** Fixed in .github#532. ⚠️**`gh run list --commit` LAGS — empty ≠ never ran.**
- 🔴🔥**PROSE CONTAINING THE TAG A SCANNER KEYS ON — a comment writing `<version>` literally made the release read `" in the"` as the version; the rewrite WARNING about it reproduced the bug and read `")[^"`** → [prose-tag](reference_prose-containing-the-tag-a-scanner-keys-on.md). 🔑**assert on the EXTRACTED VALUE, not on how the file looks** — it was XSD-valid in both broken states. ⚠️**sed is line-based and unaffected; grep is not — two readers of the "same" field disagreed.**
- 🔴**A 153-CHAR LABEL DESCRIPTION vs GitHub's 100 KILLED OPENSPEC-SYNC FLEET-WIDE** (5 of 7 repos red) — .github#529. 🔑**truncate ALL branches, not just the constant you found.** · **nldesign was the LAST app on the legacy release trio; its tag named a tree whose info.xml was 4 minors adrift.**

## Dependency & registry traps
- 🔴🔥**A VENDORED SINGLETON BLANKS THE APP WHILE `npm ls` SHOWS ONE COPY — nc-vue inlines dexie in its DIST; 4.4.5 vs 4.4.4 aborts boot, no component mounts, all checks green** → [vendored-singleton](reference_a-vendored-singleton-blanks-the-app-and-npm-ls-shows-one.md). 🔑**blank page + green CI = runtime abort, OPEN THE CONSOLE.** ⚠️**`splitChunks` `enforce:true` defeats tree-shaking**; 15 apps declare dexie, NONE import it. nc-vue#719.
- 🔴🔥**`npm audit`'s `fixAvailable` CAN PROPOSE A DOWNGRADE — newman 6.2.2 → "2.1.2" (published 2014), and `npm install` applies it** → [fixavailable-downgrade](reference_npm-fixavailable-can-propose-an-ancient-version.md). 🔑**compare against `npm view <pkg> version` FIRST.** ⚠️ same shape 2× more in one session.
- 🔴🔥**28 nc-vue WIDGETS SELF-REGISTER from their own `index.js` — grepping the central `registerDashboardWidgets.js` finds 6 and makes 65 WORKING widgets look dead** → [self-register](reference_a-widget-key-can-self-register-so-grep-misses-it.md). 🔑**`grep -rl "registerDashboardWidget(" components/*/index.js`, then CONFIRM IN A BROWSER.** ⚠️`'[a-z-]+':` misses UNQUOTED keys.
- 🔴**`@vitest/ui` PEERS vitest at an EXACT version** — bumping vitest alone silently fails to resolve and the audit numbers come back IDENTICAL. · **cyclonedx 5 closes the shell-injection high (range `>=2.1.0 <5.0.0`); 6 additionally demands a CLEAN `npm ls`** the fleet's stylelint chain cannot give.
- 🔴**eslint-config 9 ⇒ eslint ≥10 ⇒ the WHOLE eslint-8 plugin set must go.** A stale `eslint-plugin-vue@9` hoists over v9's copy, every `.vue` fails to parse, and **eslint counts a parse failure as ONE finding** so the Vue layer goes unchecked. 🔑**proof it worked = REAL Vue rule findings.** ⚠️`eslint-plugin-import` hid in `dependencies`, not devDeps.

## CI instruments that lie
- 🔴🔥**THE FIX A CHECKER SUGGESTS CAN BREAK A *PASSING* GATE (l10n parity)** → [gate-tension](reference_the-obvious-fix-for-one-gate-breaks-a-passing-one.md). 🔑**baseline EVERY gate before/after** · **never trade a passing gate for a red one.** ⚠️**`eslint --fix` INTRODUCED errors — do the few by hand.**
- 🔑**A verdict counts only when `status=="completed"`, LATEST run for that sha, FILTERED BY EVENT, with a JOB-COUNT FLOOR.** `gh` turns ABSENCE into success; **NOT MEASURED ≠ PASSED.**
- 🔑**ACTIONS ECHOES THE STEP'S SOURCE — read the failed STEP NAME.** · **phpcs 4 exit codes are a BITMASK** · **parity is a failing TEST set, not a JOB set.**
- 🔴🔥**A STALE DEPENDABOT BRANCH TESTS THE BUMP AGAINST CODE ALREADY FIXED — I NAMED THE WRONG CAUSE IN 3 PR BODIES** → [stale-dependabot](reference_a-stale-dependabot-branch-blames-the-bump.md). 🔑**run the OLD version against CURRENT code first.** ⚠️**probe in a THROWAWAY copy.**

## Safety rules (git / agents) — quiet-push bullet
- 🔴🔥**`git push -q` WITH NO UPSTREAM PUSHES NOTHING — a commit line is not proof of a push; the checks API 422 was the only tell** → [quiet-push](reference_a-quiet-push-with-no-upstream-does-nothing.md). 🔑**`git ls-remote origin <branch>`.** ⚠️**a SUPERSEDED check run stays attached to the sha — read the LATEST run per name by `started_at`.** ⚠️**nc-vue: name it `hotfix/…` FROM THE START; GitHub cannot re-point an open PR's head.**

## Decidesk "Back to Six"
- 🔴🔥**IDOR *AND* `gate-7: PASS` ON THE SAME DIFF** → [coi-idor](reference_conflict-of-interest-endpoints-are-idor-and-gate7-passed.md). 🔑**follow the id into the SERVICE.**
- 🔴🔥**A `read`-ONLY AUTH BLOCK CLOSED create/update** → [read-only-block](reference_a-read-only-authorization-block-broke-writes-again.md). 🔑**ask if the CALLER already authorized (`_rbac:false`).**
- 🔴🔥**MY AUTO-MERGE GATE WAS WRONG 3 WAYS** → [merge-gate-stale](reference_pr-merge-gate-reads-stale-and-uncomputed-state.md). 🔑**every gate change needs a must-PASS *and* must-FAIL control.**

## Speech / voice composer
- 🔴🔥**THE BROWSER SPEECH ENGINE IS A CLOUD ENGINE — label engines by WHERE THE AUDIO GOES.** · 🔴🔥**REGISTERED IS NOT REACHABLE** → [registered-not-reachable](reference_registered-is-not-reachable.md). ⚠️**a published port is INERT on `internal: true`.** · 🔴🔥**A `data()` THAT READS A COMPUTED KILLS THE PAGE** → [data-computed](reference_a-vue-data-that-reads-a-computed-kills-the-page.md).
