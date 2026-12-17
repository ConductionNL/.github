---
name: the-dev-container-runs-an-older-app-than-development
description: "I 'verified' an opencatalogi fix locally and its NEGATIVE CONTROL passed too — the container ran 2.0.11, predating the whole rework. Check the installed version before trusting any local run."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-01T21:11:57.687Z
  hub: hub_ci-stale-world
  visibility: public
---

🔴🔥 **The shared dev container does not necessarily run what `development` has.**
I ran a failing spec locally against `localhost:8080`, it passed, and I nearly
reported the fix as verified. Then I ran the NEGATIVE CONTROL — the same spec
with my change reverted — and it passed too. Both runs had tested code that
predated the change entirely.

opencatalogi on the container was **2.0.11**; `development` was **2.0.14** and
carried a 1,500-line `PublicationQueryService` rework. The tell was one grep:

```bash
grep -c "_relations_contains" <app>/lib/Service/PublicationQueryService.php   # 0 = old code
grep -oE "<version>[^<]+" <app>/appinfo/info.xml
```

🔑 **Before trusting ANY local e2e run, check the installed app version against
the branch you think you are testing.** The app dir is bind-mounted, so `js/`
can also be a stale BUILD of current source — check `ls -t js/*.js` against
`src/` mtimes and rebuild before running (this bit me the same day on learniq).

🔑 **A negative control is what caught it.** A test that passes proves nothing
until you have seen it fail for the reason you claim. Run the control whenever a
local pass would license a merge. See
[[would-the-instrument-say-the-same-thing-if-it-were-broken]] and
[[i-measured-the-wrong-version-three-times]].

🔴 **When the environment cannot reproduce the failure, do not "fix" the test.**
My candidate change edited an e2e fixture so the assertion would pass. Had the
product genuinely been unable to surface the row, that would have buried a real
defect under a green suite — the exact thing this whole backlog is made of.
Discard it, report the mechanism precisely, and say what you could not test.

⚠️ Some app dirs under `apps-extra/` have **no `.git`** (bind-mounted installs,
not checkouts). `[ -d <app>/.git ]` answers "no local checkout" for a directory
that is very much there and is what the container serves. Test for the directory,
then check `appinfo/info.xml` for what it actually is.
