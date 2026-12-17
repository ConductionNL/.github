---
name: an-inserted-block-orphans-the-docblock-above-it
description: Scripted insertion before a declaration silently detaches the docblock above it — phpcs, phpstan and psalm all stayed green
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

# An inserted block orphans the docblock above it, and every linter says fine

**Happened 2026-08-29** in openregister, three times in one afternoon, while adding flow definition versioning.

Each time I anchored a scripted insertion on a *declaration line* — `protected ?string $status`, `public function advance(`, a `@param` line — and inserted **before** it. The docblock that belonged to that declaration stayed where it was, and my new block landed **between** them.

```php
	/**
	 * Current lifecycle status.      <- now documents NOTHING
	 * @var string|null
	 */
	/**
	 * The flow definition ...        <- my block
	 */
	protected ?string $definitionHash = null;
```

## Why no instrument caught it

- **phpcs** checks that a docblock *immediately precedes* a declaration. Mine did. It never asks whether the block above that is now stranded.
- **phpstan / psalm** read the attached block only. A stranded block is a comment.
- The third instance was the dangerous one: `advance()`'s docblock carried `@SuppressWarnings(PHPMD.StaticAccess)` and `@SuppressWarnings(PHPMD.BooleanArgumentFlag)`. Orphaning it would have **silently re-armed two phpmd rules** on a method written to need them.

Worse, in the `@param` case phpcs was actively *satisfied by nonsense*: I inserted a one-line `@param` after the FIRST line of a multi-line `@param`, splitting its continuation lines onto the wrong tag. phpcs reported clean.

## The rule

**Read `git diff` for every scripted insertion. The exit code and the linter are not evidence** — this is the same lesson as CLAUDE.md's rule 1, but the failure is quieter: nothing is malformed, only mis-attached.

- Anchor an insertion on the **end of the preceding member** (`}//end previousMethod()`), not on the start of the next declaration.
- For a new method, insert **after** the closing marker of an existing one.
- After inserting near a docblock, `sed -n` the region and look at it. A `*/` immediately followed by `/**` is the tell.

See also [[would-the-instrument-say-the-same-thing-if-it-were-broken]] — ask what phpcs would say if the docblock were detached. Answer: exactly the same thing.
