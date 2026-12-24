---
name: a-status-flag-shared-by-two-classes-leaks-into-the-older-reader
description: Reusing a status value for a new class of entries feeds them to every older reader that filters on that status alone; my absence test checked the wrong key form
metadata:
  node_type: memory
  type: reference
  originSessionId: a685307c-2d30-47c9-bc87-ffe41c354e83
  modified: 2026-10-02T11:38:21.832Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

thematiq#829 (2026-10-02) marked 453 internal variables `status: settable` in `scripts/mapping/variable-status.json`. The theme-variable loader from #821, `TokenRegistry::getSettableTokens()`, selected on `status === settable && token` only, so it listed all 453 as brand rows under their Nextcloud names. `getTokens()` went from 243 to 696, and the live token editor's Content tab gained 453 unlabelled rows. It shipped green.

Why the test missed it: it asserted `assertArrayNotHasKey('--nldesign-nc-dp-hover-color', getTokens())`, the TOKEN name. The leak was keyed by the VARIABLE name (`--dp-hover-color`). Absence was checked under one key form, and the leak used the other.

**How to apply:**
- When a new class reuses an existing status or flag value, grep every reader of that value (`git grep "'settable'"`) and check what else it filters on, before merging.
- Assert absence under every key form the data can take, and add a COUNT assertion on the old reader (`assertCount(45, getSettableTokens())`). A count catches a leak whatever the key.
- Found only because a payload measured 149 KB where ~40 was expected: measure sizes and counts of shared registries after changing their source.

Related: [[absence-in-the-place-i-looked-is-not-absence]], [[hub_tests-that-cannot-fail]].
