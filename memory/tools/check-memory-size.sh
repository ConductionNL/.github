#!/usr/bin/env bash
# Guard the MEMORY.md index against the silent-truncation failure mode.
#
# MEMORY.md is the only memory file loaded automatically, and it has a hard
# size budget. Past it the loader drops the TAIL, so the newest entry is the
# first thing lost and nothing reports it. This script makes that visible.
#
# Checks, in order of severity:
#   1. size against the budget
#   2. the canary comment is the last non-empty line
#   3. every [text](file.md) link resolves to a file that exists
#   4. every link that is NOT in the index is still reachable from a hub
set -u
cd "$(dirname "$0")/.." || exit 2
BUDGET=20000   # bytes; the loader's own limit is ~24 KB, this leaves headroom
rc=0

bytes=$(wc -c < MEMORY.md)
printf 'size: %s bytes (budget %s)\n' "$bytes" "$BUDGET"
if [ "$bytes" -gt "$BUDGET" ]; then
	echo "FAIL: over budget. Move the oldest entries of the largest section into its hub."
	rc=1
fi

last=$(grep -v '^[[:space:]]*$' MEMORY.md | tail -1)
if [ "$last" != "<!-- MEMORY-END -->" ]; then
	echo "FAIL: the canary must be the last non-empty line; found: $last"
	rc=1
fi

missing=0
while read -r f; do
	[ -f "$f" ] || { echo "FAIL: broken link $f"; missing=$((missing + 1)); }
done < <(grep -oE '\]\([a-z0-9_.-]+\.md\)' MEMORY.md | tr -d '](' | tr -d ')' | sort -u)
printf 'links: %s in the index, %s broken\n' \
	"$(grep -oE '\]\([a-z0-9_.-]+\.md\)' MEMORY.md | sort -u | wc -l)" "$missing"
[ "$missing" -eq 0 ] || rc=1

# graph rules: hubs reachable, every leaf has a hub, no new dead [[links]], member lists current
python3 tools/memory_graph.py check || rc=1

echo "exit $rc"
exit $rc
