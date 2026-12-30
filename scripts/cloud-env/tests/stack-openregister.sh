#!/bin/bash
# Checks stack.sh's OpenRegister step against a stub Nextcloud: the occ below records the calls and keeps the
# enabled apps in a state file, so no database or web server is needed. Needs php, git, curl and network access
# to github.com; downloads the newest openregister -dev tarball (about 90 MB) twice.
#   bash scripts/cloud-env/tests/stack-openregister.sh
# Scenarios:
#   1. a fresh sandbox enables the newest -dev release of openregister main
#   2. a second run with that release already in place downloads nothing and runs no upgrade
#   3. a cached sandbox holding an older release is moved to the newest one and its migrations run (occ upgrade)
# Each check's second argument is evaluated later by check(), so its $-expressions are single-quoted on purpose.
# shellcheck disable=SC2016
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
NC=$T/nextcloud
ST=$T/stack
mkdir -p "$NC/config" "$T/home"
FAIL=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=1; fi; }

cat >"$NC/occ" <<'OCC'
<?php
$nc = __DIR__;
$stateFile = "$nc/state.json";
$state = is_file($stateFile) ? json_decode(file_get_contents($stateFile), true) : ['installed' => null];
$args = array_slice($argv, 1);
file_put_contents("$nc/occ.log", implode(' ', $args) . "\n", FILE_APPEND);
$info = "$nc/custom_apps/openregister/appinfo/info.xml";
$code = is_file($info) && preg_match('#<version>([^<]+)</version>#', file_get_contents($info), $m) ? $m[1] : null;
switch ($args[0] ?? '') {
	case 'status':
		echo json_encode(['installed' => true, 'versionstring' => '35.0.4',
			'needsDbUpgrade' => $state['installed'] !== null && $state['installed'] !== $code]);
		break;
	case 'app:list':
		if ($state['installed'] !== null) {
			echo "Enabled:\n  - openregister: {$state['installed']}\n";
		}
		break;
	case 'app:enable':
	case 'upgrade':
		$state['installed'] = $code;
		break;
}
file_put_contents($stateFile, json_encode($state));
OCC

run() {
	rm -f "$NC/occ.log"
	(cd "$T/home" && HOME=$T/home NC_ROOT=$NC STACK_DIR=$ST bash "$HERE/stack.sh")
}
installed() { php -r 'echo json_decode(file_get_contents($argv[1]), true)["installed"];' "$NC/state.json"; }

NEWEST=$(git ls-remote --tags --refs https://github.com/ConductionNL/openregister 'v*-dev.*' | sed 's#.*refs/tags/##' |
	awk -F. '{print $NF, $0}' | sort -rn | head -1 | cut -d' ' -f2)
echo "newest -dev release: $NEWEST"

echo "-- 1. fresh sandbox"
run
check "enabled at the newest release" '[ "$(installed)" = "${NEWEST#v}" ]'
check "tag recorded" '[ "$(cat "$ST/openregister.tag")" = "$NEWEST" ]'
check "custom_apps/openregister links the release" '[ "$(readlink "$NC/custom_apps/openregister")" = "$ST/openregister" ]'
check "enabled through enable-app.sh" 'grep -q "^app:enable --force openregister" "$NC/occ.log"'

echo "-- 2. second run, already current"
touch -d '2 minutes ago' "$ST/openregister/appinfo/info.xml"
# shellcheck disable=SC2034 # read inside the next check expression
MARK=$(stat -c %Y "$ST/openregister/appinfo/info.xml")
run
check "release not downloaded again" '[ "$(stat -c %Y "$ST/openregister/appinfo/info.xml")" = "$MARK" ]'
check "no upgrade and no re-enable" '! grep -qE "^(upgrade|app:enable)" "$NC/occ.log"'

echo "-- 3. cached sandbox with an older release"
OLD=2.2.0-dev.20261201000000
sed -i "s#<version>[^<]*</version>#<version>$OLD</version>#" "$ST/openregister/appinfo/info.xml"
echo "{\"installed\":\"$OLD\"}" >"$NC/state.json"
echo "v$OLD" >"$ST/openregister.tag"
run
check "moved to the newest release" '[ "$(installed)" = "${NEWEST#v}" ]'
check "occ upgrade ran" 'grep -q "^upgrade" "$NC/occ.log"'
check "tag recorded" '[ "$(cat "$ST/openregister.tag")" = "$NEWEST" ]'
check "the newest release has GenericInitializeActions" '[ -f "$ST/openregister/lib/AppHost/Repair/GenericInitializeActions.php" ]'

if [ "$FAIL" = 0 ]; then
	echo "all checks passed"
else
	echo "some checks failed"
	exit 1
fi
