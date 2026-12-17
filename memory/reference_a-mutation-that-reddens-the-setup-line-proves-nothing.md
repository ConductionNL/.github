---
name: a-mutation-that-reddens-the-setup-line-proves-nothing
description: "A mutation check is only a proof when the RED lands on the assertion naming the requirement, not on a fixture or setup line"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-12T13:26:15.047Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

Found 2026-09-12 while mutation-checking a dossiq lens citation.

The mutation was `overdue:true` → `dueBefore:"@today"` on the Overdue lens. The
test **did** go red, and it would have been easy to write that up as the proof.
It was not one. The red landed on `listSettled(page, 'task-overdue')`, a SETUP
line: that instance's OpenRegister predates 2.1.4 and silently drops
`dueBefore`, so the lens collapsed to `scope=all` over 69 tasks paged at 25 and
the seeded row fell off page one. The test noticed a break, but not the break
the citation claims.

Retargeted to `overdue:true` → `isTerminal:false`. The list still shows the
seeded task, so setup still passes, and the only thing that can redden is
`firstQueryWith(asked, 'overdue')`: **the lens asks the engine, not a date.**
That is the assertion that names the requirement.

🔑 **Read WHICH line went red, never just that something did.** The known trap
is the mutation that lands and changes nothing, looking exactly like a pass
([[rewrite-the-served-bundle-to-watch-a-client-side-test-fail]]). This is its mirror: a mutation that reddens a fixture
looks exactly like a proof. Both leave the citation unbacked.

**Why:** a mutation big enough to break setup usually perturbs paging, seeding
or ordering as well, so it proves the test is *sensitive to something*, which
is not the claim. Choose the smallest mutation that leaves every fixture
standing and can only reach the assertion under test.

**How to apply:** name in the PR body the assertion that reddened, quoted, not
merely "the test failed". If the red is on a `beforeAll`, a `seed*`, a
`*Settled` or any locator the test needs before its subject exists, the
mutation is wrong and needs narrowing.

## The fix is usually the test's ORDER, not a third mutation

Same lens, third attempt. Both `dueBefore` and `isTerminal:false` reddened the
setup line, and the reason turned out to be general rather than a property of
either lever: **any mutation to a lens widens its result set.** `scope=all` is
69 tasks, `scope=all&isTerminal=false` is 27, and the page holds 25, so the
seeded row falls off page one before the assertion under test ever runs. No
choice of predicate escapes that.

🔑 When the claim is about **the request**, assert the request FIRST. The
request exists the moment the control is clicked, so `firstQueryWith(asked,
'overdue')` was moved above every row wait and `listSettled` moved below it as
the "the list answered" signal. Under any break, the first thing that can
redden is now the assertion naming the requirement.

Hunting a fourth mutation would have been the wrong move: the lever was never
the problem.

**Also worth copying:** the sibling test had PASSED its mutation, but only
because the widened list happened to keep its seeded row on page one. It got
the same reordering. Surviving by luck is not a property worth keeping.

## Mutate the VALUE, not the presence, when a schema has defaults

Fourth case, same run. Deleting `'status' => 'active'` from the service left
both tests GREEN: the substitution schema declares `"default": "active"`, so
OpenRegister refilled the field the service stopped sending. Changing it to
`'status' => 'ended'` reddened both.

🔑 So the clause IS provable, it simply cannot be broken by WITHHOLDING a key
that a schema default supplies. With OpenRegister schemas, prefer a mutation
that changes a value to a different valid enum member over one that removes the
key: removal is absorbed, substitution is observable.

## Assert a PRECONDITION before its dependents, or a fixture bug reads as a product bug

Found 2026-09-12 on `case-types-tabs.spec.ts:62`, and it is the sharpest form
of the ordering rule above.

The spec intercepted the caseType list to return an empty page, and it DID
carry a counted guard, `emptied`, whose message named the problem exactly. But
that guard was asserted **last**. The route had matched nothing, the real
backend answered with 28 rows, the empty-state assertion failed first, and the
failure blamed the COMPONENT for a precondition that had never been
established. It looked like a missing slot in the library.

🔑 **A precondition asserted after its dependents turns a fixture bug into a
phantom product bug.** Having the guard is not enough; it has to run first.

**Why the route matched nothing, which is its own trap.** The glob was
`**/apps/openregister/api/objects/*/caseType*`, and **a Playwright `*` does not
cross `/`**. OpenRegister addresses objects by NUMERIC register and schema id,
`/apps/openregister/api/objects/18/128?...`, so the pattern required a path
segment beginning `caseType` and never matched. An unmatched `page.route` is
SILENT: the request goes to the real backend.

And the near-miss that defeats the obvious check: `caseType` **does** appear in
those URLs, as a query parameter on the sibling *statusType* requests. So
grepping the network log for the token finds it and confirms nothing.

**How to apply:** count every interception AND assert the count before anything
that depends on it. When a route targets OpenRegister objects, match on the
numeric ids or use `**` rather than `*`, and verify the count rather than
assuming the glob.

## A written prediction of the red is a guess that reads as a finding

Second case, same day, dossiq `handler-vervanging-waarneming.spec.ts`. Two
citations carried an honest `🔴 NOT MUTATION-CHECKED` marker naming the
mutation point, and then also volunteered what would redden: "this test must
redden on the `createdBy` assertion".

Run at last, deleting `if ($createdBy !== '')` from
`SubstitutionService::create()` gave **1 failed, 1 passed**. The coordinator
test reddened as described. The handler test **could not**: in that test the
absentee and the registrar are the same account, so removing the branch leaves
the value identical.

🔑 The `NOT MUTATION-CHECKED` marker was honest and still misled, because the
prediction beside it was written from reading the code and reads like analysis.
A later reader treats it as established and stops looking.

**How to apply:** when marking a mutation as not yet run, name the mutation
POINT and stop. If a predicted outcome is genuinely useful, label it a
prediction and date it, so a run can contradict it visibly. Write predictions
down BEFORE observing, somewhere a wrong one stays visible as wrong, rather
than reinterpreting after the fact.

## A decorative assertion makes the real one look better supported

Two assertions dropped in one day for the same reason, both of which had been
added as extra rigour.

`CnAppNav`'s icon slot is `v-if mdiIconComponent` / `v-else-if
isUnresolvedIcon` / `v-else`: three MUTUALLY EXCLUSIVE branches. So "the right
glyph is absent" and "the fallback question mark is present" are ONE event, not
two. The presence assertion throws first, and the negative never ran. Proven by
the mutation: red on the positive, the negative never reached.

🔑 The cost is not the wasted line. **Two assertions side by side read as
stronger than the one actually doing the work**, so a reviewer counting
assertions overestimates the coverage, and the pair survives review that the
single claim might not have.

**How to apply:** before adding a second assertion "for safety", ask whether the
mechanism lets both states occur. If they are branches of one `v-if` chain, one
assertion closes it. Where the second is genuinely useful as a DIAGNOSTIC, fold
it into the first one's failure message instead, where it prints. And watch the
diagnostic print at least once: a message never seen is the same unbacked claim
as a prediction never run.

The opposite case exists and the mechanism decides, not a rule of thumb: a
webpack `devtool` is a single string whose value space has many members, so the
absence of `'source-map'` does not imply anything safe and `eval-source-map`
walks straight through. There the positive allowlist is what closes it.

Related: [[rewrite-the-served-bundle-to-watch-a-client-side-test-fail]], [[hub_tests-that-cannot-fail]].
