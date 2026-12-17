---
name: php-foreach-byref-over-coalesce-silently-discards
description: "PHP: `foreach ($a['k'] ?? [] as &$e)` iterates a TEMPORARY — every write is silently discarded, no warning, no fatal. The `??` makes it an expression, not a variable."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-02T18:37:38.704Z
  hub: evergreen-refs
  visibility: public
---

2026-08-02. A reseed script substituted `$bindings` into flow definitions and
every substitution vanished. The line:

```php
foreach (($f['edges'] ?? []) as &$e) { $e['config']['source'] = $SRC; }
```

🔑 **`($f['edges'] ?? [])` is an EXPRESSION, not a variable.** By-reference
iteration needs a variable; over an expression PHP 8.4 binds the reference to a
**temporary copy** — and does it **silently**. No warning, no notice, no fatal.
Every write lands in a value that is discarded at the end of the loop.

Proved in-container, same data, one character apart:

    coalesce-expr form:  {"config":{"source":""}}       <- writes lost
    plain-variable form: {"config":{"source":"BOUND"}}  <- writes applied

**Fix:** assign first, then iterate the variable.

```php
$edges = $f['edges'] ?? [];
foreach ($edges as &$e) { ... }
unset($e);
$f['edges'] = $edges;
```

**Why it cost real time:** the symptom appeared downstream as a *validation
refusal* ("the source field must name a configured source"), so the obvious
suspect was the new save-time preflight — which was working perfectly. The bug
was two layers up in a `??` that reads as pure defensiveness. Same family as
[[spec-wording-a-noop-satisfies]]: the failure surfaced somewhere other
than where it lived.

**How to apply:** any `foreach (… ?? …) as &$x` is a bug. More generally, when a
mutation "doesn't take", verify the write landed *in the array you later read*
before suspecting the consumer. A one-line before/after dump settles it.

Related: [[or-saveobject-put-semantic-nulls-omitted]].
