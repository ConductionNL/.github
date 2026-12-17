---
name: grep-for-a-setting-matched-the-comment-about-it
description: "Grepping a YAML key and taking the FIRST hit read the comment explaining the key's default instead of the setting 21 lines below. It invented a fleet-wide gap that did not exist, and I ran a 15-minute e2e suite and asked the user a question off the back of it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 665d8963-ec5e-441c-a3cd-88ca88920f25
  modified: 2026-08-30T16:21:33.919Z
  hub: hub_ci-probe-design
  visibility: public
---

⚠️🔥 **`grep -E 'key' file | head -1` finds the COMMENT about the key, because
well-documented config explains a setting *above* where it sets it.**

Measured 2026-08-30 across 14 fleet apps. To find which apps run Playwright:

```bash
grep -E 'enable-playwright' "$f" | head -1 | sed 's/.*enable-playwright: *//'
```

In `scholiq/.github/workflows/code-quality.yml` the first hit was **line 215**:

```yaml
      # `enable-playwright` defaults to FALSE in the shared workflow, and this
```

…while the actual setting sat at **line 236**: `enable-playwright: true`. The
sed stripped nothing useful, the value came back empty, and my script printed
`<not set -> default false>`.

## What the wrong answer cost

It reported that shillinq, decidiq and learniq — **149 spec files between them**
— had never run e2e. Acting on that I: ran a 15-minute local suite against a
loaded dev box, chased 25 load-induced `page.goto` timeouts, and **asked the
user to choose between three options for a problem that did not exist.** All
three apps had `enable-playwright: true` and were passing E2E on development
the whole time.

**Anchor on the syntax, not the substring:**

```bash
grep -E '^\s+enable-playwright:' "$f"      # a setting line, never a comment
```

A `#` cannot precede a key at the start of a YAML mapping line, so anchoring to
leading-whitespace-then-key excludes every comment by construction.

## The second instrument in the same failure

I "confirmed" the gap with `gh run list --json name | select(.name|test("E2E"))`
and got nothing — because **E2E is a JOB inside the `Code Quality` workflow, not
a workflow of its own.** Two independent queries agreed, and both were wrong in
the same direction, which is exactly what made the conclusion feel safe. Read a
job with `gh run view <id> --json jobs`, never `gh run list --json name`.

Same family as [[would-the-instrument-say-the-same-thing-if-it-were-broken]]
and [[a-fake-validates-the-query-you-wrote]]: ask what the command
would print if the thing were *present*, before believing it is absent.
