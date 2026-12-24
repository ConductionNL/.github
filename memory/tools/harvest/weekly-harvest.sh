#!/usr/bin/env bash
# Weekly memory harvest: sessions older than 7 days -> memory graph -> delete.
# Run by the memory-harvest.timer (Monday 09:00); safe to run by hand.
#   weekly-harvest.sh           full run
#   weekly-harvest.sh --dry     prepare only: show what would be harvested, delete nothing
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
MEMORY="$(cd "$HERE/../.." && pwd)"
RUN="$(date +%Y-%m-%d-%H%M)"
WORK="${HARVEST_WORKROOT:-$HOME/memory-harvest}/$RUN"
CLAUDE="${CLAUDE_BIN:-$HOME/.local/bin/claude}"
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"

mkdir -p "$HOME/memory-harvest"
exec 9>"$HOME/memory-harvest/.lock"
flock -n 9 || { echo "another harvest is running"; exit 0; }

mkdir -p "$WORK"
echo "== prepare ($WORK)"
python3 "$HERE/harvest_prepare.py" "$WORK"
rc=$?
if [ "$rc" -eq 3 ]; then rmdir "$WORK" 2>/dev/null; exit 0; fi
[ "$rc" -eq 0 ] || { echo "prepare failed ($rc)"; exit "$rc"; }
[ "${1:-}" = "--dry" ] && { echo "dry run: extracts in $WORK/extract, nothing deleted"; exit 0; }

BATCHES=$(find "$WORK" -maxdepth 1 -name 'batch-*.txt' 2>/dev/null | wc -l)
fill() { sed -e "s|{WORK}|$WORK|g" -e "s|{MEMORY}|$MEMORY|g" -e "s|{RUN}|$RUN|g" -e "s|{BATCHES}|$BATCHES|g" "$1"; }
fill "$HERE/brief.md" > "$WORK/BRIEF.md"

echo "== harvest ($BATCHES batches)"
cd "$MEMORY" || exit 1
timeout 4h "$CLAUDE" -p "$(fill "$HERE/coordinator.md")" \
	--model opus \
	--add-dir "$WORK" \
	--allowedTools "Read" "Write" "Edit" "Glob" "Grep" "Agent" \
		"Bash(python3 $MEMORY/tools/memory_graph.py:*)" \
		"Bash(python3 $MEMORY/tools/harvest/harvest_apply.py:*)" \
	--output-format text > "$WORK/coordinator.log" 2>&1
crc=$?
echo "coordinator exit $crc"

echo "== finish"
python3 "$HERE/harvest_finish.py" "$WORK" "$crc"
