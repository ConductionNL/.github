---
name: an-undeclared-field-is-invisible
description: A metadata field that a consumer refuses to infer produces no error when omitted — 87 of 177 tools declared no subject/action and nothing failed
metadata:
  node_type: memory
  type: reference
  originSessionId: 50a863ee-db9c-4b52-9004-08648059a923
  modified: 2026-08-19T08:18:27.425Z
  hub: evergreen-refs
  visibility: public
---

🔴 **AN UNDECLARED FIELD IS INVISIBLE — AND "REFUSES TO GUESS" IS WHAT MAKES IT SO.**

Measured 2026-08-19 on `/apps/hermiq/api/agents/tools`: **87 of 177 tools
declared no `subject` or `action`.** Nothing was failing. No error, no warning,
no red test.

The cause is a *good* design decision: `ToolRegistryFacade::describeTools()`
returns `null` rather than inferring a subject from the tool id, on the stated
grounds that "a consumer can render 'no declared subject' honestly, but it
cannot tell an inferred subject from a real one." Correct — **and it means an
omission has no symptom.** The tool just arrives at the grant matrix
ungroupable and renders as a one-off row.

🔑 **A field that is optional-by-omission needs a test that makes the omission
LOUD**, or it rots at fleet scale. The fix shipped with
`testEveryDescriptorDeclaresASubjectAndAnAction` (mirroring an existing
`reach` test) — and the control run mattered: removing one declaration failed
it with the exact id, then restored.

⚠️ **`right: special` was the visible tell.** 7 hermiq tools rendered with it —
that is the id heuristic *admitting it could not parse them*. A derived field
with an "unknown" bucket is where undeclared data goes to hide. Look for the
bucket, then count what is in it.

## Do NOT flatten a vocabulary to CRUD just because most of it is CRUD

Three tools genuinely are not: `sendMail` → `mail/send` (irreversible, reaches
a third party), `requestToolAccess` → `toolAccess/request` (asks a HUMAN to
escalate privilege), `delegateAgent` → `agent/delegate` (hands the caller's
authority away). `upsertContact` keeps `upsert` because declaring `update`
alone would let a grant reading "may update contacts" also create them.

**Filing a privilege-escalating tool under `create` is a security statement,
not a naming one** — it puts the thing that escalates privilege in the same
grant bucket as the things it escalates privilege to.

## The hazard I checked before declaring anything

The facade's own docblock warns descriptors "are handed to the LLM as function
definitions … which strict provider APIs reject outright", and `listTools()`
*does* return them verbatim. But `ToolLoop::buildFunctionInfos()`
**RECONSTRUCTS** rather than forwards — `FunctionInfo` is built from name,
invoker, description and parameters only, and reads no other key. So the extra
keys cannot reach a provider payload. 🔑 **A warning in a docblock describes the
risk at ONE layer; trace the actual consumer before believing it applies to
yours.**

See [[a-filter-on-a-non-property-matches-nothing]] and
[[declared-config-enforced-nowhere]] — same family: declared-vs-read.
