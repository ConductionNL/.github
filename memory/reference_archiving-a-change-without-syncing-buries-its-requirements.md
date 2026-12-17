---
name: archiving-a-change-without-syncing-buries-its-requirements
description: "opsx archiving is a git mv, but the delta spec does NOT reach openspec/specs automatically; archive first and the requirements leave the canonical spec with nothing reporting it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5a10ff28-2812-4391-a2ff-66cc26a33b93
  modified: 2026-09-06T08:15:10.153Z
  hub: hub_release-and-branch-protection
  visibility: public
---

`/opsx-archive` moves `openspec/changes/<name>/` to `openspec/changes/archive/<date>-<name>/`.
It does **not** merge the change's delta spec into `openspec/specs/<capability>/spec.md`.
That is `/opsx-sync`, a separate step the archive skill only *offers*.

🔑 **Archive an unsynced change and its requirements vanish from the canonical
spec, silently.** Measured on humaniq 2026-09-06:
`openspec/specs/leave-management/spec.md` carried **zero** `REQ-LEAVE-POST`
anchors while the change defining them sat at 19/19. Nothing reports this: the
gates read `@spec` anchors in CODE (gate-46 spec-anchor-existence) and a
`@spec` pointing at an ARCHIVED change path still resolves, so a buried
requirement is invisible from both ends.

🔑 **Check before archiving:**

```bash
grep -c "REQ-<PREFIX>" openspec/specs/<capability>/spec.md
```

Zero with a completed change means sync first.

## The sync is mechanical, and less invasive than it looks

**54 of humaniq's 66 canonical specs already use the delta's own
`### Requirement:` heading form** (only 11 use `### REQ-NNN:`), so requirement
bodies carry over VERBATIM. No rewriting to fit.

- **Change creates the capability** (no `openspec/specs/<cap>/` yet): the delta
  becomes the canonical spec. Add the frontmatter (`capability`, `status: done`,
  `built_by: openspec/changes/archive/<date>-<name>`), the `# <cap>
  Specification` H1, the `**Status**` / `**Scope**` / `**OpenSpec changes**`
  block, and rename `## ADDED Requirements` to `## Requirements`.
- **Capability exists**: append every `### Requirement:` block at the END of the
  `## Requirements` section (before the next `## `), and add the change to the
  `**OpenSpec changes**` list pointing at its ARCHIVE path.

⚠️ A delta's `## MODIFIED Requirements` section may hold a requirement that does
not exist in the canonical spec at all, or that belongs to a different
capability. Read it; do not assume it replaces something.

Related: [[a-gate-finding-is-a-question-not-an-instruction]], [[retiring-a-schema-has-six-places-to-follow-it]], [[deriving-a-spec-tag-from-sibling-evidence]].

- Repeat, 4 Nov 2026: portaliq #1954 archived `portal-traffic-analytics` without syncing, believing its requirements already lived in the split portal-traffic-* specs. 17 to 19 requirements (including cookie consent) were left without a spec. The final measure caught it as 2 PtVerkeer states with no requirement plus a new free capability token. portaliq #1956 restored them. Before a no-sync archive, diff every requirement against the main specs, then rerun the capability regeneration.
