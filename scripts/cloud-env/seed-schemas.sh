#!/bin/bash
# Seeds a running stack with many schemas that each have their own table (ConductionNL/.github#1372), to reproduce
# behaviour that only shows with about 1,900 schema tables, as on cloud.zuiddrecht.nl (openregister#19943).
#   bash scripts/cloud-env/seed-schemas.sh [count] [user]
# count defaults to 1900. It creates one register "seed-many" with <count> schemas "seed-many-N", turns on a table per
# schema (magic mapping with autoCreateTable) and writes one object into each schema, which creates its table.
# It then creates a non-admin test user (default "seeduser", random password in $STACK_DIR/users/<user>.pass) and prints
# the register and schema slugs to request. Safe to run again: existing schemas are kept, missing ones are added.
# Reads STACK_DIR (default /opt/stack) and STACK_PORT (default 8080) like stack.sh; for the Postgres stack use
#   STACK_DIR=/opt/stack-pg STACK_PORT=8081 bash scripts/cloud-env/seed-schemas.sh 1900
N=${1:-1900}
USERNAME=${2:-seeduser}
ST=${STACK_DIR:-/opt/stack}
PORT=${STACK_PORT:-8080}
BASE=http://127.0.0.1:$PORT/index.php/apps/openregister/api
AUTH="admin:$(cat "$ST/admin-pass")"
api() { curl -s -u "$AUTH" -H 'OCS-APIREQUEST: true' -H 'Content-Type: application/json' "$@"; }
"$ST/serve.sh" >/dev/null 2>&1
command -v jq >/dev/null || { echo "seed-schemas: jq is needed" >&2; exit 1; }

# Each request signs in with a password hash, about 0.5 s, so the calls run PAR at a time (php -S has 8 workers).
PAR=${SEED_PARALLEL:-6}
export AUTH BASE
create_schema() {
	i=$1
	curl -s -o /dev/null -u "$AUTH" -H 'OCS-APIREQUEST: true' -H 'Content-Type: application/json' -X POST "$BASE/schemas" \
		-d "{\"title\":\"Seed many $i\",\"slug\":\"seed-many-$i\",\"properties\":{\"name\":{\"type\":\"string\"},\"note\":{\"type\":\"string\"}}}"
}
export -f create_schema
# Only the missing slugs are created: a second POST with an existing slug makes a duplicate schema, not an error.
slugs() { api "$BASE/schemas?_limit=100000" | jq -r '.results[] | select(.slug | test("^seed-many-[0-9]+$")) | .slug'; }
MISSING=$(comm -13 <(slugs | sort) <(seq 1 "$N" | sed 's/^/seed-many-/' | sort) | sed 's/^seed-many-//')
[ -z "$MISSING" ] || echo "$MISSING" | xargs -P "$PAR" -I{} bash -c 'create_schema {}'
mapfile -t IDS < <(api "$BASE/schemas?_limit=100000" | jq -r --argjson n "$N" '[.results[] | select(.slug | test("^seed-many-[0-9]+$")) | {n: (.slug | ltrimstr("seed-many-") | tonumber), id}] | unique_by(.n) | map(select(.n <= $n)) | .[].id')
[ "${#IDS[@]}" -eq "$N" ] || { echo "seed-schemas: ${#IDS[@]} of $N schemas exist" >&2; exit 1; }
echo "seed-schemas: ${#IDS[@]} schemas"

SCHEMAS=$(printf '%s\n' "${IDS[@]}" | jq -s -c .)
CONF=$(printf '%s\n' "${IDS[@]}" | jq -R '{key: ., value: {magicMapping: true, autoCreateTable: true}}' | jq -s -c '{schemas: from_entries}')
REG=$(api "$BASE/registers/seed-many" | jq -r '.id // empty')
if [ -z "$REG" ]; then
	REG=$(api -X POST "$BASE/registers" -d "{\"title\":\"Seed many\",\"slug\":\"seed-many\",\"schemas\":$SCHEMAS,\"configuration\":$CONF}" | jq -r '.id // empty')
else
	api -X PUT "$BASE/registers/$REG" -d "{\"title\":\"Seed many\",\"slug\":\"seed-many\",\"schemas\":$SCHEMAS,\"configuration\":$CONF}" >/dev/null
fi
[ -n "$REG" ] || { echo "seed-schemas: could not create the register" >&2; exit 1; }

create_object() {
	curl -s -o /dev/null -u "$AUTH" -H 'OCS-APIREQUEST: true' -H 'Content-Type: application/json' -X POST \
		"$BASE/objects/seed-many/seed-many-$1" -d "{\"name\":\"seed $1\",\"note\":\"first\"}"
}
export -f create_object
seq 1 "$N" | xargs -P "$PAR" -I{} bash -c 'create_object {}'

"$ST/signed-in.sh" --create "$USERNAME" >/dev/null || { echo "seed-schemas: could not create $USERNAME" >&2; exit 1; }
echo "seed-schemas: $N schemas in register seed-many; non-admin user $USERNAME (password in $ST/users/$USERNAME.pass)"
echo "seed-schemas: time it with: curl -u $USERNAME:\$(cat $ST/users/$USERNAME.pass) -H 'OCS-APIREQUEST: true' '$BASE/objects/seed-many/seed-many-1?_limit=1'"
