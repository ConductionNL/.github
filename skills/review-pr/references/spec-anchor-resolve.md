# Spec-Anchor Resolve (Step 20)

Additional mandatory check inside Step 20 (verify-subagent-claims): resolve every `@spec openspec/...` tag surfaced in the diff. Where Step 20 covers subagent-claim verification broadly, this sub-step is specifically for spec traceability targets.

## Why

`hydra-gate-spec-coverage` (gate-16) verifies that changed methods CARRY a `@spec` tag. `hydra-gate-spec-anchor-existence` (gate-29) — landed 2026-07-03 — verifies the tag's TARGET resolves. This orchestrator-side check is Juan Claude's mandatory equivalent for pipeline reviews, and the review-pr skill's equivalent for interactive reviews.

Reference case: opencatalogi PR #85 shipped `@spec openspec/specs/federation/spec.md#requirement-directory-self-detection` where the requirement had never been written down. Gate-16 accepted the tag; the reviewer had to catch the phantom anchor manually. Gate-29 catches this mechanically; this step is the review-pr backstop for cases the gate can't statically resolve (renamed sections, non-Markdown targets, cross-repo `@spec` references).

## The check

For every changed file in the PR diff, extract `@spec openspec/...` tags. For each tag (skip `@spec exclude` variants):

```bash
# Parse the tag: openspec/{path}[#{fragment}]
target=$(echo "$tag" | grep -oP 'openspec/\S+')
path=$(echo "$target" | cut -d'#' -f1)
fragment=$(echo "$target" | cut -d'#' -sf2)

# Resolve relative to repo root.
[ -f "$REPO_ROOT/$path" ] || echo "PROBLEM: file not found → $target"

# If fragment + Markdown: grep for matching heading.
if [ -n "$fragment" ] && [[ "$path" == *.md ]]; then
    # Kebab-case the fragment; compare against `## <Heading>` slugified
    python3 -c "
import re, sys
frag = sys.argv[1]
with open(sys.argv[2]) as f:
    for line in f:
        m = re.match(r'^\s*#{1,6}\s+(.+?)\s*\$', line)
        if m and re.sub(r'[^a-z0-9]+', '-', m.group(1).lower()).strip('-') == frag:
            print('OK')
            sys.exit(0)
sys.exit(1)
" "$fragment" "$REPO_ROOT/$path" \
        || echo "PROBLEM: anchor not found in $path → #$fragment"
fi
```

## What to do with problems

- **File not found** → likely a typo, stale reference to a moved spec, or aspirational anchor. Flag as CRITICAL and propose a fix: either add the referenced spec file/change in this PR, or convert to `@spec exclude <reason>` with a reason that includes an issue ref OR ≥ 40 chars per ADR-020 amendment.
- **Anchor not found** → the file exists but the section doesn't. Likely a renamed heading or aspirational anchor. Same fix paths.

Both problems are `severity: blocker` in Strict mode, `severity: concern` in Standard/Quick — spec traceability degrades gracefully but shouldn't ship silently broken.

## Cross-repo `@spec` references

Some `@spec` tags reference specs in other repos (`openspec/specs/federation/spec.md` where `federation` is actually cross-cutting across multiple apps). The resolver treats those as unresolvable and defers to human judgment — a note in the analysis brief tells the subagent to skip cross-repo `@spec` targets, and Step 20's orchestrator check surfaces them for human review.

## Non-goals

- Doesn't validate the CONTENT of the spec — the anchor exists is enough for this check. Whether the spec's Requirement text matches the code is a separate concern (belongs in `hydra-gate-spec-quality`, not this gate).
- Doesn't verify `@spec exclude` reason quality — that's ADR-020 amendment territory, enforced by gate-16's helper regex.

## Integration

Feeds into Step 21's presentation: `{PR_MAP}[PR_NUMBER].findings` gains any `source: "spec-anchor-resolve"` entries with the standard finding shape. The verdict body notes if any anchor problems were found and links to the ADR-020 amendment for the resolution options.
