---
name: gate-9-admin-rule-never-matched-a-real-guard
description: "Gate-9's admin rule used [^)]* so it never matched isAdmin($uid) === false — 25 attribute-vs-body mismatches across 10 repos were invisible while every run said PASS"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-07T09:46:41.346Z
  hub: hub_gates-detection-logic
  visibility: public
---

2026-08-07. `check_semantic_auth.py`'s `no-admin-required-annotation-with-admin-body`
rule tested the `if` condition with:

```python
re.search(r"\bisAdmin\b[^)]*===\s*false", cond)
```

`isAdmin()` is essentially always called **with a UID** —
`$this->groupManager->isAdmin($this->userId) === false` — and that `)` stops
`[^)]*` before the comparison. So the rule had **never matched a real guard**.
Its own test fixture passed only because it called `requireAdmin()`, matched by
a different pattern; the whole `if (...isAdmin...) { deny }` branch was dead.

**25 findings across 10 repos** were hidden: `#[NoAdminRequired]` on methods
that enforce admin in the body — endpoints whose attribute says the opposite of
what they do. Confirmed real by reading them: openregister
`FederatedConfigController::trust/setTrust`, `CredentialController::registerApp`,
softwarecatalog `SettingsController` ×8, pipelinq `CtiController` ×4, procest,
larpingapp, decidesk, hrmq, openbuild. ✅ .github#198.

🔑🔥 **This is the same over-restrictive-character-class mistake the module was
WRITTEN to fix** — its docstring documents replacing a flat `[^}]*` body regex
(W28) for exactly this reason, then shipped `[^)]*` one function below. When a
codebase names a bug class in a comment, grep for the class, not the instance.

🔑 The condition slice is already bounded by its own matching paren, so `.*?`
with `re.DOTALL` is safe there. Yoda form (`false === …isAdmin(…)`) needs its
own alternative.

🔑 Fleet sweep, cheap: `find . -path "*/lib/Controller/*.php"` → run old and new
checker over all 761, `comm -13` the sorted outputs. Findings that appear only
under the new one are what the bug was hiding.

⚠️ Same PR: the self-auth exemption was matched against RAW source, so a
docblock saying "callers present a bearer token" exempted a method doing no such
thing (the gate-64 shape). Fixed by stripping **comments only** — NOT string
literals: `'Bearer '`, `'HTTP_AUTHORIZATION'` and the header name passed to
`getHeader()` live in literals in every real handler, and blanking them would
manufacture the false positives the gate exists to avoid.

Related: [[dead-gates]], [[stale-checkout-made-me-fix-a-gate-ci-never-runs]].
