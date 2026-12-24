#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
#
# Analyse an app's lib/ against an openregister release, and fail on calls to
# OCA\OpenRegister symbols that release does not have (unknown methods, unknown
# named parameters, wrong argument counts).
#
# Why: apps exclude OCA\OpenRegister from their own phpstan run, so a renamed
# parameter or a removed method in openregister only showed at runtime (22 and
# 23 Dec 2026: opencatalogi could not be enabled against OR 2.2.0-beta.5/6).
#
# Usage: check.sh <app-dir> [<openregister-ref>]
#   <openregister-ref>  a release tag (v2.2.0-beta.7), a prefix of one (v2.1.),
#                       or empty for the newest release that is not a nightly
#                       dev build (betas and release candidates count).
# Needs: gh (authenticated), php, curl, sha256sum, tar; PHPSTAN may name a
#        phpstan binary or phar, otherwise the phar is downloaded.
# Exit: 0 no finding, 1 findings, 2 could not run (never a pass).

set -euo pipefail

APP_DIR=$(cd "${1:?usage: check.sh <app-dir> [<openregister-ref>]}" && pwd)
REF=${2:-}
WORK=$(mktemp -d)
trap '[ -n "${KEEP:-}" ] && cp "$WORK/out.json" "$WORK/err.log" "$KEEP"/ 2>/dev/null; rm -rf "$WORK"' EXIT

fail_run() { echo "::error::openregister-compat could not run: $*"; exit 2; }

TAGS=$(gh api "repos/ConductionNL/openregister/releases?per_page=100" \
	--jq '.[] | select(.draft == false) | .tag_name') || fail_run "cannot list openregister releases"
if [ -z "$REF" ]; then
	TAG=$(printf '%s\n' "$TAGS" | grep -v -- '-dev\.' | head -1)
else
	TAG=$(printf '%s\n' "$TAGS" | grep -F -- "$REF" | grep -v -- '-dev\.' | head -1)
	[ -n "$TAG" ] || TAG=$(printf '%s\n' "$TAGS" | grep -F -x -- "$REF" | head -1)
fi
[ -n "$TAG" ] || fail_run "no openregister release matches '${REF}'"
VERSION=${TAG#v}
echo "openregister release: ${TAG}"

ASSET="openregister-${VERSION}.tar.gz"
BASE="https://github.com/ConductionNL/openregister/releases/download/${TAG}"
curl -fsSL "${BASE}/${ASSET}" -o "${WORK}/${ASSET}" || fail_run "cannot download ${ASSET}"
curl -fsSL "${BASE}/${ASSET}.sha256" -o "${WORK}/${ASSET}.sha256" || fail_run "the release has no ${ASSET}.sha256"
EXPECTED=$(awk '{print $1}' "${WORK}/${ASSET}.sha256")
ACTUAL=$(sha256sum "${WORK}/${ASSET}" | awk '{print $1}')
[ -n "$EXPECTED" ] && [ "$EXPECTED" = "$ACTUAL" ] || fail_run "sha256 of ${ASSET} does not match its .sha256"
mkdir -p "${WORK}/or"
tar -xzf "${WORK}/${ASSET}" -C "${WORK}/or"
OR_LIB=$(find "${WORK}/or" -maxdepth 3 -type d -name lib -path '*openregister*' | head -1)
[ -n "$OR_LIB" ] && [ -d "$OR_LIB/Service" ] || fail_run "${ASSET} holds no openregister lib/"

PHPSTAN=${PHPSTAN:-}
if [ -z "$PHPSTAN" ]; then
	curl -fsSL https://github.com/phpstan/phpstan/releases/latest/download/phpstan.phar -o "${WORK}/phpstan.phar" \
		|| fail_run "cannot download phpstan"
	PHPSTAN="php ${WORK}/phpstan.phar"
fi

# Static reflection only: openregister's lib/ and the Nextcloud public API
# (OCP_DIR, e.g. a server's lib/public or the nextcloud/ocp package) are
# scanned, never loaded, so a class that extends an OCP class cannot crash the
# analysis. Only OCA\OpenRegister findings are reported, so the rest of the
# app need not resolve here: its own phpstan job covers it.
SCAN="    - ${OR_LIB}"
if [ -n "${OCP_DIR:-}" ]; then
	[ -d "$OCP_DIR" ] || fail_run "OCP_DIR ${OCP_DIR} is not a directory"
	SCAN="${SCAN}
    - ${OCP_DIR}"
fi
cat > "${WORK}/phpstan.neon" <<NEON
parameters:
  level: 2
  paths:
    - ${APP_DIR}/lib
  scanDirectories:
${SCAN}
  reportUnmatchedIgnoredErrors: false
  treatPhpDocTypesAsCertain: false
NEON

set +e
$PHPSTAN analyse -c "${WORK}/phpstan.neon" --no-progress --error-format=json --memory-limit=2G > "${WORK}/out.json" 2> "${WORK}/err.log"
set -e
# A crashed or partial run is not a pass: phpstan's own errors (a fatal in a
# worker, a file it could not read) mean the findings list is incomplete.
# shellcheck disable=SC2016 # the PHP code is single-quoted on purpose
php -r '$d = json_decode((string) file_get_contents($argv[1]), true); if (!is_array($d) || ($d["totals"]["errors"] ?? 1) !== 0) { exit(3); }' "${WORK}/out.json" \
	|| { head -c 4000 "${WORK}/out.json"; tail -20 "${WORK}/err.log"; fail_run "phpstan crashed or gave an incomplete result"; }

# Keep only messages about OpenRegister symbols: a call on an OCA\OpenRegister
# class, a parameter of one of its methods, or a class it no longer has.
# shellcheck disable=SC2016 # the PHP code is single-quoted on purpose
php -r '
$d = json_decode((string) file_get_contents($argv[1]), true);
$n = 0;
foreach (($d["files"] ?? []) as $file => $f) {
	foreach ($f["messages"] as $m) {
		if (stripos($m["message"], "OpenRegister") === false) { continue; }
		if (!preg_match("/(Unknown parameter|unknown method|Call to an undefined|invoked with|not found|does not accept|expects .*given|Access to undefined)/i", $m["message"])) { continue; }
		$n++;
		printf("::error file=%s,line=%d::openregister %s: %s\n", str_replace($argv[2] . "/", "", $file), $m["line"], $argv[3], $m["message"]);
	}
}
fwrite(STDERR, "openregister-compat: {$n} finding(s) against {$argv[3]}\n");
exit($n > 0 ? 1 : 0);
' "${WORK}/out.json" "${APP_DIR}" "${TAG}"
