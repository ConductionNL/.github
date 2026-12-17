---
name: a-negation-standing-in-for-an-identity
description: "A negated assertion is only dangerous when it carries a requirement clause that names ONE value; as a fixture guard it is fine, and the measured exposure is small"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-12T13:46:31.392Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

Three negated assertions were caught hiding defects in one day (2026-09-12),
and the obvious rule drawn from them, "watch for `not.toBe(...)`", is too
blunt to act on. Measured on dossiq before anyone swept:

**59 negated equality assertions in the suite.**

- **6 `not.toBe(200)`**, the refusal family where a 500 passes as happily as a
  403. **None carries a requirement claim today.** One is prose describing the
  old defect, one is the anonymous probe #2476 deliberately left uncited,
  three are in a spec with no `@e2e` citations at all, one has no citation
  above it.
- **36 `not.toBe('')`**, and almost all are **fixture guards**: "the object we
  just created has an id, so the assertions below address something". That is
  a legitimate use. It asserts the fixture produced something, not that a
  requirement holds.

🔑 **The dangerous shape is a negation standing in for an IDENTITY**: the
scenario names one principal or one value, and the assertion accepts any
non-empty string. `expect(kccEmployeeId).not.toBe('')` where the manifest
seeds the token `"@me"` passes on a build that resolves it to a literal, or to
the case's handler. The same shape as `not.toBe(403)` hiding a 500.

**How to apply:** when a negation carries a REQUIREMENT CLAUSE rather than
guarding a fixture, ask how many values satisfy it. If the requirement names
one value, assert that value. Do not sweep on the pattern alone.

**And say the exposure when you measure it.** Here it is currently nil beyond
the one already fixed. Reporting "59 negated assertions" without that would
have sent someone into a day's sweep with nothing at the end of it.

Related: [[hub_tests-that-cannot-fail]], [[a-mutation-that-reddens-the-setup-line-proves-nothing]].
