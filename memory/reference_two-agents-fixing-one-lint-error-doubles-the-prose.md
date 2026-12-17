---
name: two-agents-fixing-one-lint-error-doubles-the-prose
description: Two agents fixed the same phpcs WrongStyle errors concurrently; both merged cleanly and six docblocks ended up explaining themselves twice — git cannot detect a semantic duplicate
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T17:35:27.104Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

🔴 **TWO AGENTS FIXING THE SAME LINT ERROR PRODUCE A CLEAN MERGE AND A
DUPLICATED FILE.**

2026-08-19, openregister. Six controllers had the same phpcs
`PEAR.Commenting.FunctionComment.WrongStyle` error: a `//` rate-limit rationale
sitting BETWEEN attributes, which phpcs reads as the function comment.

Another agent and I both fixed it, independently, by moving the prose into the
docblock. Both PRs merged **without a conflict** — we wrote the paragraphs in
different words and put them in different places, so git saw two unrelated
additions. The result:

```
	 * A health probe is polled by monitoring on a schedule, so the rate-limit
	 * ceiling is generous — …                          ← theirs (description)
	 *
	 * @PublicPage
	 * @NoCSRFRequired
	 *
	 * The rate-limit ceiling is generous on purpose: a health probe is polled
	 * by monitoring on a schedule, …                    ← MINE (after the tags)
```

⚠️ **The lint error was gone in both versions, so no gate could see it.** phpcs
counts style violations, not redundancy. The only way to find it was to read the
file.

🔑 **Before fixing a whole CATEGORY of lint error across a repo, check whether
someone already did.** `git log --oneline origin/development -- <path>` and a
grep for the phrasing you are about to add cost seconds. On a fleet where
several agents work the same backlog, "clean merge" is not evidence that your
change was needed.

## Related trap the same session

**A rising error count on a shared branch is not evidence that you caused it.**
phpcs went 1 → 4 between two runs an hour apart, and I read it as damage from my
own edit. The three new errors were `$_unowned` docblocks in `SaveObject.php` —
a file my diff never touched, landed by someone else meanwhile. **Check WHICH
files before attributing a delta to yourself.**

## And the mirror image

I wrote a long comment explaining that the `MagicBulkHandler` inline IF was
**"NOT fixable inside a comment-only change"**, with three measurements. While I
was writing it, another agent fixed it:

```php
$existsColumns = ['`_uuid`', '"_uuid"'][(int)$isPostgres];
```

One statement, like the ternary it replaces, so the coverage ratchet sees no new
uncovered lines — the constraint I had failed to satisfy with `if/if` (+2) or
`match` (+3). **My note then described a defect the code no longer had**, which
is the same failure as
[[an-expression-of-a-pattern-matches-the-pattern]]: the FIX's own
comments make a fixed repo read as unfixed.
