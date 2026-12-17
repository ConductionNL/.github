---
name: a-two-way-l10n-merge-silently-reverts-words
description: "Merging development into an integration branch with a 'theirs wins' l10n key merge silently put back old Dutch for 5 words (learniq, 4 Nov 2026); use a 3-way key merge"
metadata:
  node_type: memory
  type: reference
  hub: hub_build-deps-e2e
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-04T19:29:05.612Z
  visibility: public
---

On 4 Nov 2026 learniq's build lane resolved `l10n/nl.json` conflicts with a script where the incoming side won on every key. Merging development into the integration branch then silently restored the old Dutch for 5 words that #2060 and #2064 had changed ("klaar" became "afgerond" again). The PR branches themselves were right; only the integration branch, the one being tested, was wrong.

**Why:** a two-way merge of a key-value catalogue can't tell "the other side changed this key" from "the other side still has the old value". Whole-file l10n conflicts are common because new keys all land at the end of the file.

**How to apply:** merge catalogues 3-way against the merge base: take the incoming value only when that side changed the key. The script is `~/memcap-work/build-all/coverage/build/merge-l10n-3way.py`; run `npm run l10n:build` afterwards. After any l10n merge, diff the changed values against the PR branches, not just the key count. Related: [[a-wip-save-with-git-add-u-drops-new-files]].
