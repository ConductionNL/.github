---
name: a-hash-url-in-a-history-mode-spa-lands-on-the-index
description: "43 e2e navigations across 19 learniq specs used #/… against a createWebHistory router, so every one rendered the Dashboard — and the tests that \"passed\" were the ones asserting nothing"
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-26T22:21:26.142Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

**2026-08-25, learniq.** Seven e2e tests failed waiting for `.course-builder__header`. The cause was not those seven.

learniq's router is `createWebHistory` (`src/main.js:186`). Every spec navigated with `page.goto('/index.php/apps/learniq/#/courses/…/builder')`. **In history mode the fragment is ignored**: the router resolves the PATH `/index.php/apps/learniq/` and renders the index — the Dashboard. 43 navigations across 19 files never reached the view they named.

🔑 **The failing tests were the only honest ones.** They asserted something route-specific, so they had no choice but to fail. The rest do:

```js
await page.goto('/index.php/apps/learniq/#/eportfolio/portfolios/…/build')
expect((await page.innerText('body')).trim().length).toBeGreaterThan(0)   // Dashboard satisfies this
```

`eportfolio.spec.ts` states the claim it was not making: *"A non-existent id is enough to prove the ROUTE resolves the registered PortfolioBuilder component."* It never rendered. **67 `innerText('body')` assertions of that shape** in one suite. Fixed in learniq#610 — which is expected to turn green tests red, because those greens described the Dashboard.

## 🔴🔥 How I disproved a correct hypothesis with evidence that supported it

I formed this theory early, then **rejected it**, reasoning: *"many PASSING specs also navigate to deep hash routes — if history mode broke hash navigation, far more than 7 would fail."*

That is exactly backwards. The passing tests pass **because** they land on the Dashboard and assert only that a body exists. They were the strongest evidence FOR the theory, and I counted them against it.

🔑 **Before treating "X passes" as evidence against a theory, ask what X actually asserts.** A test that cannot fail is not a datum about the system; it is a datum about the test. I had spent the whole session finding instruments that report success without checking anything, and then used a population of exactly those instruments as a control group.

I only got it right by reading the artifact instead of reasoning: Playwright's `error-context.md` page snapshot showed `course-builder` **0 occurrences**, `Administrator · Dashboard` **1**. ⚠️ Count inside the `# Page snapshot` block ONLY — the same file embeds the test source, where `course-builder` appears 11 times, so a naive grep of the file says the opposite of the truth.

## Two other wrong causes on the way

- **A missing shard table.** `oc_openregister_table_14_20` (schema 20 = `Course`) genuinely does not exist — `relation does not exist` — but all 5 occurrences are at seed time in a CLI context (`url: "--"`), **none during the test window**. Real bug, wrong bug.
- **Prop forwarding.** I suspected route params never reached the component through `CnPageRenderer`. It forwards correctly: `inheritAttrs: false` + `v-bind="{ ...$attrs, ...resolvedProps }"`.

🔑 **The server log from CI is downloadable** — artifact `nextcloud-log-e2e` — and so is `playwright-report`. Two `gh api .../artifacts/{id}/zip` calls answered what an hour of inference could not.

## 🚧 STILL LIVE 2026-08-27 — twelve spec files, and they are all GREEN

The fix was applied to five specs (talk-classroom-spaces, course-authoring-ux,
detail-pages, index-pages, accessibility-conformance), each of which carries the
warning in prose. **It was never applied to the rest.** Four more were fixed
2026-08-27 (report-card, groepsplan, progress-tracking, adaptive-release) —
found because converting their skips to `requireFixture()` made them navigate
for the first time and they landed on the dashboard immediately.

`grep -rn "apps/learniq/#" tests/e2e/` still returns **twelve files**. Every one
of them passes today, *while asserting against the dashboard*.

🔑 **A SKIPPING SCENARIO NEVER NAVIGATES, SO A BROKEN URL COSTS NOTHING AND
SHOWS NOTHING.** That is why this survived: the hash was wrong for as long as
the tests existed, and only seeding the fixtures made them go anywhere. Expect
the same pairing elsewhere — a stand-down hiding a second defect underneath it.

⚠️ Fixing the remaining twelve WILL turn several red, for real reasons. That is
the point, but it wants its own change rather than being folded into an
unrelated one.

Related: [[a-stand-down-is-where-defects-hide]], [[a-skip-cannot-tell-absent-from-broken]], [[a-cancelled-check-is-not-a-failed-check]], [[a-pr-green-describes-only-its-first-commit]], [[would-the-instrument-say-the-same-thing-if-it-were-broken]]
