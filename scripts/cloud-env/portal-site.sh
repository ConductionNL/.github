#!/bin/bash
# Usage: scripts/cloud-env/portal-site.sh <site id> [app ...]
#   for example: scripts/cloud-env/portal-site.sh mijn-commonground keepiq stackiq pipelinq
#
# Serves a shipped portaliq example site on the sandbox stack (ConductionNL/.github#1397), so a worker can
# screenshot a portal page against its board. Safe to run again: every step checks before it writes.
#   1. starts the stack (/opt/stack/serve.sh) and enables portaliq plus the apps named after the site id, each from
#      its checkout under /home/user (enable-app.sh); an app without a checkout is skipped with a warning
#   2. installs the example site with portaliq's own command (occ portaliq:example-site:install <site>), which never
#      changes content that is already there
#   3. binds the host <site>.localhost to the site: a verified entry in the portal's domains, written through
#      OpenRegister's objects API as admin, and the host added to Nextcloud's trusted_domains. Chromium resolves
#      every *.localhost name to 127.0.0.1, so http://<site>.localhost:8080/index.php/apps/portaliq/site opens it
#      the way a visitor on the portal's own domain does, without ?portal= in the address
# Prints both addresses at the end. The site also answers on
# http://127.0.0.1:8080/index.php/apps/portaliq/site?portal=<site>, but only the host binding survives the site's
# own links, which do not carry ?portal=.
#
#   4. with PORTAL_CLIENT=<uid>: creates that Nextcloud user (signed-in.sh --create), gives it the address
#      <uid>@example.com and an active client-administrator account on the portal (occ portaliq:account:provision),
#      so the portal's own sign-in form accepts <uid>@example.com with the password in /opt/stack/users/<uid>.pass;
#      with pipelinq enabled it also makes a client organisation and the user as its contact person, through
#      pipelinq's own create, which is how the portal knows which client's rows the user reads; with stackiq
#      enabled, one active environment of that client, and one active pipelinq contract (keepiq handovers: not yet)
# Screenshots, signed out or signed in as that client, at 1440 or 390 px: scripts/cloud-env/portal-shot.sh.
#
# Not done yet (next step of .github#1397): example rows in the apps the site's pages read, written through their
# own APIs, so the signed-in pages show figures instead of their empty states.
set -u

SITE=${1:-}
[ -n "$SITE" ] || { echo "usage: $0 <site id> [app ...]"; exit 2; }
case "$SITE" in *[!a-z0-9-]*) echo "portal-site: a site id is lower-case letters, digits and dashes"; exit 2 ;; esac
shift

ST=${STACK_DIR:-/opt/stack}
PORT=${STACK_PORT:-8080}
BASE="http://127.0.0.1:$PORT/index.php"
HOST="$SITE.localhost"
OCC="$ST/occ.sh"

[ -x "$OCC" ] || { echo "portal-site: no stack at $ST; run scripts/cloud-env/stack.sh first"; exit 1; }
"$ST/serve.sh" >/dev/null

for APP in portaliq "$@"; do
	if "$OCC" app:list --output=json 2>/dev/null | APP="$APP" python3 -c 'import json, os, sys; sys.exit(0 if os.environ["APP"] in json.load(sys.stdin).get("enabled", {}) else 1)'; then
		continue
	fi
	if [ -f "/home/user/$APP/appinfo/info.xml" ]; then
		"$ST/enable-app.sh" "$APP" "/home/user/$APP" | tail -1
	else
		echo "portal-site: no checkout of $APP under /home/user, not enabled"
	fi
done

"$OCC" portaliq:example-site:install "$SITE" || { echo "portal-site: the example site $SITE did not install"; exit 1; }

# The portal object of the site, read and written as admin through OpenRegister's objects API.
PASS=$(cat "$ST/admin-pass")
api() { curl -s -u "admin:$PASS" -H 'OCS-APIRequest: true' -H 'Content-Type: application/json' "$@"; }
PORTAL=$(api "$BASE/apps/openregister/api/objects/portaliq/portal?slug=$SITE&_limit=2")
read -r ID HAS < <(printf '%s' "$PORTAL" | HOST="$HOST" python3 -c '
import json, os, sys
rows = json.load(sys.stdin).get("results", [])
if len(rows) != 1:
    print("- 0"); sys.exit()
row = rows[0]
has = any(d.get("hostname") == os.environ["HOST"] and d.get("verified") is True for d in (row.get("domains") or []))
print(row.get("id") or row.get("@self", {}).get("id"), int(has))
')
[ "$ID" != "-" ] || { echo "portal-site: found no single portal with slug $SITE"; exit 1; }

if [ "$HAS" = "0" ]; then
	BODY=$(printf '%s' "$PORTAL" | HOST="$HOST" python3 -c '
import datetime, json, os, sys
row = json.load(sys.stdin)["results"][0]
domains = [d for d in (row.get("domains") or []) if d.get("hostname") != os.environ["HOST"]]
domains.append({"hostname": os.environ["HOST"], "verified": True,
                "verifiedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
print(json.dumps({"domains": domains}))
')
	CODE=$(api -X PATCH "$BASE/apps/openregister/api/objects/portaliq/portal/$ID" -d "$BODY" -o /dev/null -w '%{http_code}')
	[ "$CODE" = "200" ] || { echo "portal-site: writing the domain to the portal answered $CODE"; exit 1; }
fi

if ! "$OCC" config:system:get trusted_domains | grep -qx "$HOST"; then
	N=$("$OCC" config:system:get trusted_domains | wc -l)
	"$OCC" config:system:set trusted_domains "$N" --value="$HOST" >/dev/null
fi

if [ -n "${PORTAL_CLIENT:-}" ]; then
	"$ST/signed-in.sh" --create "$PORTAL_CLIENT" >/dev/null || { echo "portal-site: could not create $PORTAL_CLIENT"; exit 1; }
	"$OCC" user:setting "$PORTAL_CLIENT" settings email "$PORTAL_CLIENT@example.com"
	"$OCC" portaliq:account:provision "$SITE" "$PORTAL_CLIENT" --audience client --client-role administrator \
		--email "$PORTAL_CLIENT@example.com" --verified-email || { echo "portal-site: no portal account for $PORTAL_CLIENT"; exit 1; }

	# The portal links the account to a client through the operator's contact person with the same address
	# (clientLink: pipelinq contact -> client). Both are made through pipelinq's own create, which also files the
	# Nextcloud contact; an existing contact with the address is kept.
	if "$OCC" app:list --output=json 2>/dev/null | python3 -c 'import json, sys; sys.exit(0 if "pipelinq" in json.load(sys.stdin).get("enabled", {}) else 1)'; then
		FOUND=$(api "$BASE/apps/openregister/api/objects/pipelinq/contact?email=$PORTAL_CLIENT@example.com&_limit=1" \
			| python3 -c 'import json, sys; print(len(json.load(sys.stdin).get("results", [])))')
		if [ "$FOUND" = "0" ]; then
			CLIENT_ID=$(api -X POST "$BASE/apps/pipelinq/api/contacts-sync/create" \
				-d "{\"objectType\":\"client\",\"object\":{\"name\":\"Gemeente Voorbeeld ($SITE)\",\"type\":\"organization\",\"email\":\"ict@$SITE.example\"}}" \
				| python3 -c 'import json, sys; print(json.load(sys.stdin).get("object", {}).get("id", ""))')
			[ -n "$CLIENT_ID" ] || { echo "portal-site: pipelinq made no client"; exit 1; }
			api -X POST "$BASE/apps/pipelinq/api/contacts-sync/create" \
				-d "{\"objectType\":\"contact\",\"object\":{\"name\":\"$PORTAL_CLIENT\",\"email\":\"$PORTAL_CLIENT@example.com\",\"client\":\"$CLIENT_ID\",\"role\":\"ICT-beheerder\"}}" \
				| python3 -c 'import json, sys; sys.exit(0 if json.load(sys.stdin).get("success") else 1)' \
				|| { echo "portal-site: pipelinq made no contact"; exit 1; }
			echo "portal-site: $PORTAL_CLIENT is the contact person of pipelinq client $CLIENT_ID"
			# stackiq keeps a client's environments as its own OpenRegister objects; one active environment
			# gives the start page its users and storage figures.
			if "$OCC" app:list --output=json 2>/dev/null | python3 -c 'import json, sys; sys.exit(0 if "stackiq" in json.load(sys.stdin).get("enabled", {}) else 1)'; then
				api -X POST "$BASE/apps/openregister/api/objects/stackiq/clientEnvironment" \
					-d "{\"name\":\"DAWO Gemeente Voorbeeld\",\"host\":\"dawo.$SITE.example\",\"kind\":\"instance\",\"source\":\"manual\",\"client\":\"$CLIENT_ID\",\"clientName\":\"Gemeente Voorbeeld ($SITE)\",\"status\":\"active\",\"hostingLocation\":\"NL\",\"usersTotal\":148,\"usersActive30d\":121,\"usersActiveToday\":64,\"storageUsedBytes\":412316860416,\"clientSince\":\"2024-03-01\"}" \
					| python3 -c 'import json, sys; sys.exit(0 if json.load(sys.stdin).get("id") else 1)' \
					&& echo "portal-site: stackiq environment dawo.$SITE.example added for that client"
			fi
			# One contract: pipelinq's salesContract starts as a draft and is activated through its own lifecycle.
			CONTRACT=$(api -X POST "$BASE/apps/openregister/api/objects/pipelinq/salesContract" \
				-d "{\"title\":\"DAWO hosting en beheer\",\"contractNumber\":\"CG-2024-017\",\"clientRef\":\"$CLIENT_ID\",\"clientName\":\"Gemeente Voorbeeld ($SITE)\",\"billingInterval\":\"monthly\",\"valuePerInterval\":1550,\"currency\":\"EUR\",\"startDate\":\"2024-03-01\",\"endDate\":\"2027-02-28\",\"autoRenew\":true,\"noticePeriodDays\":90}" \
				| python3 -c 'import json, sys; print(json.load(sys.stdin).get("id", ""))')
			if [ -n "$CONTRACT" ] && api -X POST "$BASE/apps/openregister/api/objects/$CONTRACT/transition" -d '{"action":"activate"}' \
				| python3 -c 'import json, sys; sys.exit(0 if json.load(sys.stdin).get("status") == "active" else 1)'; then
				echo "portal-site: active pipelinq contract CG-2024-017 added for that client"
			else
				echo "portal-site: the pipelinq contract was not made active"
			fi
		fi
	else
		echo "portal-site: pipelinq is not enabled, so $PORTAL_CLIENT is linked to no client"
	fi
fi

CODE=$(curl -s -o /dev/null -w '%{http_code}' -H "Host: $HOST:$PORT" "$BASE/apps/portaliq/site")
echo "portal-site: $SITE answers $CODE on http://$HOST:$PORT/index.php/apps/portaliq/site"
echo "portal-site: also on $BASE/apps/portaliq/site?portal=$SITE"
[ "$CODE" = "200" ]
