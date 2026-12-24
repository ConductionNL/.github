---
name: a-test-reading-a-sibling-checkout-is-not-evidence
description: "StubApiDriftTest compares tests/Stubs against ../openregister, another session's live working tree; it reported drift in BOTH directions within an hour as that checkout changed branch"
metadata:
  node_type: memory
  type: reference
  originSessionId: a0b60fce-af86-49f9-983a-766437cd9f95
  modified: 2026-09-04T04:48:02.109Z
  hub: hub_ci-stale-world
  visibility: public
---

**`tests/Unit/Support/StubApiDriftTest` reads `../openregister/lib`, a SIBLING
WORKING TREE.** In this shared workspace that is another session's live checkout,
which changes branch without warning. Its verdict is a property of what someone
else has open, not of this repo.

Measured 2026-09-03, dossiq:

- 21:0x it said `StoreDescriptor` real takes **5** args, stub takes 4. Fixed the stub.
- 21:2x it said real takes **4**, stub takes 5. The sibling had moved to
  `fix/main-menu-forwards-is-admin`. Read as noise, the fix was **reverted**.
- CI then failed on it, on all six PHPUnit cells, because **CI clones openregister
  fresh**. The revert was wrong.

🔑 **The remote is the input that decides.** Not either local state:

```
gh api "/repos/ConductionNL/openregister/contents/lib/AppHost/Service/StoreDescriptor.php?ref=development" \
  --jq .content | base64 -d
```

That showed `public readonly array $types = []`. Five. The first fix was right.

**A test that answers differently twice is not flaky, it is reading a moving
input.** "Flaky, therefore ignorable" is the wrong inference and cost a CI round
here; the right one is "find the input and pin it".

Note the test is genuinely valuable (a stub that overstates the real class is
green locally and fatal against a real OpenRegister). It is the LOCAL verdict that
is worthless. When openregister gains a constructor arg, every dossiq PR opened
after it goes red on this cell until the stub catches up, so a red here is often
fleet-wide and not yours.

Related: [[a-stale-vendored-gate-package-invents-failures-and-hides-one]],
[[the-same-sha-run-twice-settles-flaky-versus-broken]], [[hub_ci-lies]].

- 31 Oct 2026, dossiq: `StatusEntryRequirementsGuardTest` loads `../openregister/vendor` whenever an openregister clone sits next to the dossiq clone, so `check:strict` went red because of the lane's directory layout (#4873). Keep app clones in separate parent directories.
- Nov 2026: the sibling openregister checkout needs its own `composer install`, or a dossiq PHPUnit run reports 16 false reds.
- dossiq's fake container answered only `RegisterMapper` while openregister now asks for `RegisterMapperInterface`, which gave 8 false failures (dossiq #5214).
