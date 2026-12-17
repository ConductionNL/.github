---
name: an-e2e-run-over-a-tree-you-are-editing-describes-no-commit
description: A 17-minute Playwright run against the bind-mounted working tree reported a failure caused by a half-applied edit — a state that existed for seconds and was never a commit
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-26T09:50:09.496Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

🔴 **AN E2E RUN AGAINST THE BIND-MOUNTED WORKING TREE MEASURES WHATEVER THE TREE
WAS AT THE MOMENT EACH TEST RAN — WHICH, IF YOU ARE EDITING, IS NO COMMIT AT ALL.**

2026-08-26. Started the 205-test api-direct suite (17 minutes, one worker) and
carried on editing `FlowTriggerValidator` while it ran. Test 46 —
`delegated-identity` POSITIVE CONTROL — failed with `runAs: undefined`.

The mechanism was exact, not vague. There was a window where `validateNode()` had
been changed to

```php
$stamped = $this->validateDelegation(...);
if ($stamped === $config) { return null; }
$node['config'] = $stamped;
```

while `validateDelegation()` still returned `void`. So `$stamped` was `null`,
`null !== $config`, and the node's config was **overwritten with null** — the
whole trigger config wiped, `runAs` gone. Exactly the reported symptom.

That state existed for perhaps ninety seconds and was never committed. Re-running
the spec on the finished code: 6/6.

🔑 **The failure was real, reproducible from the artefact, and about nothing.**
That is what makes it expensive: it looks precisely like a regression, and the
first instinct is to debug the code rather than the clock.

## What to do instead

- **Do not edit the bind-mounted tree while a long suite is running against it.**
  Either finish the edits first, or run the suite against a checkout the edits
  cannot reach.
- **Before believing any failure from such a run, check the timestamps.** Compare
  the test's position in the run against when the file was last written. `[N/205]`
  plus the run's start time gives a usable estimate.
- **Re-run the single failing spec on the settled tree before diagnosing.** It
  costs seconds and answers the question the whole-suite run cannot.

## The neighbouring trap, same session

Earlier the same day, `GET /api/objects/8/20` returned **404 five times in a row**
and then **200 five times in a row**, with no deploy in between. The peer's fix
(#2860) was already merged and on disk; PHP's opcache had simply not picked it up
yet. I had begun writing a diagnosis of a live bug that was already fixed.

🔑 **On a bind-mounted dev instance, "the code on disk" and "the code being
executed" are different facts.** `apachectl -k graceful` is the cheap way to make
them agree before measuring anything.

See [[bind-mount-app-for-testing]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
