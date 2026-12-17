---
name: a-check-that-reads-the-source-cannot-see-the-artifact
description: "Nine apps shipped complete translation catalogues no browser ever received; six ran an l10n check that passed throughout because it read the JSON, not the JS the browser loads"
metadata:
  node_type: memory
  type: reference
  originSessionId: cfdfe0e2-fd43-4091-800b-b816ea6eb5f1
  modified: 2026-08-22T21:54:37.576Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥 **A CHECK THAT VALIDATES THE SOURCE FILE CANNOT SEE THAT THE ARTEFACT THE RUNTIME LOADS DOES NOT EXIST.** Fleet sweep 2026-08-22: nine apps shipped complete `l10n/<locale>.json` catalogues — **8,137 translated strings** — that no user ever saw.

Nextcloud loads a catalogue in two formats and neither substitutes for the other:

- `l10n/<locale>.json` — read server-side by PHP `$l->t()`
- `l10n/<locale>.js` — `OC.L10N.register(<appId>, …)`, **the only thing the browser gets**

`GET /custom_apps/<app>/l10n/nl.json` → **404**. Raw JSON is not served from an app directory at all. With no `.js`, `t('<app>', …)` has nothing registered and returns the key, so **the whole interface renders English regardless of the user's language** while every server-rendered string is translated. Nothing errors, nothing logs.

**Six of the nine ran a `test:l10n` check that passed the entire time** — it reads the JSON, the half that was never broken. 🔑 **Ask what ARTEFACT the runtime actually consumes, and check that; validating the input proves nothing about the output.**

## The scale, and what the first fix missed

| | locale catalogues | reaching a browser |
|---|---|---|
| larpinq / shillinq / learniq / planninq | 37 | 0 |
| decidiq / buildiq | 38 | 0 |
| keepiq | 37 | 37, **all stale** — 595 keys + 17 corrections never shipped |
| hermiq / portaliq | 3 | 0 |

🔴 **My first pass generated only `en`/`nl`** — what humaniq happened to have — which would have left **35 languages per app still dark**. 🔑 **when porting a fix, re-measure the new context instead of assuming the shape generalises.**

Fix: `scripts/build-l10n-js.js` GENERATES every `l10n/*.js` from the JSON (discovers locales from the directory; reads the app id from `appinfo/info.xml`, since a catalogue registered under a pre-rename id is silently ignored), plus `check:l10n-js` in CI. Shipped to 9 apps + humaniq.

## Traps hit while rolling this out

- 🔴 **`git check-ignore -v` prints the matching rule even when it is a NEGATION**, so it exits 0 for a file that is NOT ignored. My "9 files are gitignored" reading was a false positive. 🔑 **test by exit code (`git check-ignore -q`), never by whether `-v` printed something.**
- 🔴 **`git reset HEAD -- .` before `git commit -- <paths>` unstages new files**, so untracked ones fail the pathspec and git aborts the whole commit. It aborted rather than committing half — verify with `git show --stat HEAD` after, not before.
- 🔴 **A JSON round-trip reformats a whole file.** `json.dump(indent=2)` rewrote 202 and 218 lines of tab-indented `package.json` to add two. 🔑 **for a 2-line change to someone else's file, insert textually and preserve their indentation.**
- Snap `gh` cannot read `/tmp` — `--body-file` needs a path under `$HOME`.
- Generated `l10n/` belongs in `.prettierignore` (the fleet convention already; larpinq was the only app missing it).

## The follow-up sweep found two things worth carrying forward (2026-08-23)

🔴🔥 **DO NOT REGENERATE A CATALOGUE WHEN THE GENERATED HALF IS AHEAD OF ITS SOURCE.** The nine apps fixed above had NO `.js` — nothing to lose. Eight others have both halves, each holding keys the other lacks: opencatalogi has **21,958 keys that exist only in `.js`**, openconnector 5,240. Running the generator there would have deleted them. None of the eight has a `.tx/config`, so those are hand-made translations, not re-pullable Transifex output. 🔑 **before adopting a generator, measure BOTH directions of drift** — filed as .github#558 for a per-app decision rather than guessed at.

🔴 **AN APP-ID RENAME BREAKS THE DEV MOUNT, AND THE SCAN THAT FINDS IT DEPENDS ON WHICH BRANCH EACH REPO IS ON.** Nextcloud resolves an app by DIRECTORY name, so after a rename `/apps/{old}` 500s and `/apps/{new}` 404s — unreachable in both spellings. Round one (.github#556) caught four; round two (#557) caught four MORE, invisible the first time only because those repos were checked out on branches predating their rename. 🔑 **compare against each repo's `development`, not its working tree.**

🔑 **An e2e must ask the instance where an app is served, not assume.** The catalogue spec hardcoded `/custom_apps/<app>/…` — right on a dev box, wrong in CI, which checks apps out under `apps/`. Reading `OC.appswebroots[appId]` makes it correct in both AND strictly stronger: an app that does not resolve at all has no webroot entry, which is exactly how the decidesk→decidiq mount drift surfaced.

⚠️ **A generated-artifact glob will eat your own state file.** `build-l10n-js.js` discovers locales via `l10n/*.json` and read the ratchet's `l10n/.schema-l10n-baseline.json` as a locale, failing for having no `translations`. Dotfiles are never locales — skip them.

## Closing the programme: my own two false alarms (2026-08-24)

🔴🔥 **A TEST CAN FAIL ON A PAGE IT NEVER REACHED, AND SAY SOMETHING SPECIFIC AND WRONG.** The browser-catalogue spec reported `"portaliq" must have a catalogue registered in the browser`. The catalogue was fine — scenario 1 passed the whole time (served, 200, registered under `"portaliq"`). Scenario 2 was probing the **login page**: portaliq's `playwright.config.ts` declares no `globalSetup` and no `storageState`, because most of its specs drive the PUBLIC portal, so `/index.php/apps/<app>/` redirected to core login — a page that HAS `OC` defined (so the wait succeeded) and no app catalogue. 🔑 **a true negative and a wrong page produced the identical message; assert you are ON the subject before asserting about it.** Fix: sign in when redirected, then assert the URL is not `/login`.

🔴🔥 **I DESCRIBED AN ASSERTION'S WORLDVIEW AS THE COMPONENT'S BEHAVIOUR.** buildiq's App-store e2e polled for cards OR the unavailable-hint and declared "never neither", so I filed an issue saying the view renders nothing in the empty case. It does not: `TemplateGallery.vue` has a third branch — `v-else-if="githubCards.length === 0 && githubSearched"` renders an `NcEmptyContent`. The defect was in the SPEC, not the app, and had already been fixed on `development` (43f9833, landed after my branches were cut). 🔑 **read the template's own `v-if/v-else-if` chain before concluding a state is unrendered** — the locators a test polls are not an inventory of the states a component has.

⚠️ **`gh pr merge` can report failure over a real success.** hrmq#162 and stackiq#712 printed `MERGE FAILED` from the local `--delete-branch` step (worktree already using the branch; remote ref already gone) while both had actually merged. 🔑 **re-read `gh pr view --json state` after a merge error rather than trusting the command's exit.** Related: judge a PR by the LATEST run per check name — superseded runs report FAILURE and portaliq#220's aggregate "Quality Report" was red from a cancelled run while the live one was green.

⚠️ **A waiter whose own command line contains its pattern never exits.** `until ! pgrep -f merge2.sh; do sleep; done` matched its OWN wrapper process, so three background waiters deadlocked and two more blocked on a file they would never see written.

⚠️ **A stale local checkout fails the live check.** The final sweep reported planninq's `nl.js` as a 404 — I had left that working tree on a 10-day-old branch while investigating, and the container mounts the tree. Same lesson as the mount drift above, pointing the other way: **verify against `development`, and put the tree back when you are done poking at it.**

Related: [[display-string-is-not-the-stored-value]], [[the-instrument-reported-success-four-times]]
