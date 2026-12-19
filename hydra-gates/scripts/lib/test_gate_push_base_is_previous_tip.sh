#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_gate_push_base_is_previous_tip.sh — on a push, the delta base is the
# push's previous tip (github.event.before), not the first mainline name that
# happens to resolve.
#
# WHAT THIS GUARDS
# ----------------
# The auto-detect chain tries origin/HEAD -> origin/development -> origin/main.
# Once a fleet app's mainline became `main` with `development` frozen, a push
# to main resolved to the stale origin/development and judged every file the
# two branches differ in (integriq main, 15 Dec 2026: 382 changed files, gates
# 16/122/123 red on inherited code). The control below builds exactly that
# shape: development two commits behind, a push to main that changes ONE file.
set -euo pipefail
PKG="$(cd "$(dirname "$0")/../.." && pwd)"
T="$(mktemp -d)"; trap 'rm -rf "${T}"' EXIT
g() { git -C "$1" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "${@:2}"; }
git init -q --bare "${T}/remote.git"
git init -q -b main "${T}/app"
mkdir -p "${T}/app/lib"
echo '<?php' > "${T}/app/lib/A.php"; g "${T}/app" add -A; g "${T}/app" commit -qm one
g "${T}/app" remote add origin "${T}/remote.git"
g "${T}/app" push -q origin main:development
echo '<?php // b' > "${T}/app/lib/B.php"; g "${T}/app" add -A; g "${T}/app" commit -qm two
BEFORE="$(g "${T}/app" rev-parse HEAD)"
echo '<?php // c' > "${T}/app/lib/C.php"; g "${T}/app" add -A; g "${T}/app" commit -qm three
g "${T}/app" push -q origin main
g "${T}/app" fetch -q origin
printf '{"before":"%s"}' "${BEFORE}" > "${T}/event.json"

fail=0
OUT="$(cd "${T}/app" && GITHUB_EVENT_NAME=push GITHUB_EVENT_PATH="${T}/event.json" timeout 600 "${PKG}/bin/hydra-gates" --app-dir . 2>&1 || true)"
if grep -qF "Delta base: ${BEFORE} (github.event.before (push))" <<<"${OUT}"; then
    echo "ok:   a push takes its previous tip as the delta base"
else
    echo "FAIL: a push did not take github.event.before as the delta base:"; grep 'Delta base' <<<"${OUT}" | head -3 || true; fail=1
fi
if grep -qF '1 changed file(s)' <<<"${OUT}"; then
    echo "ok:   the push is judged on the one file it changed"
else
    echo "FAIL: the push was not scoped to its one changed file"; fail=1
fi

# Control: without a push event the chain is unchanged (origin/development).
g "${T}/app" checkout -qb feature/work; echo '<?php // d' > "${T}/app/lib/D.php"; g "${T}/app" add -A; g "${T}/app" commit -qm four
OUT2="$(cd "${T}/app" && env -u GITHUB_EVENT_NAME -u GITHUB_EVENT_PATH timeout 600 "${PKG}/bin/hydra-gates" --app-dir . 2>&1 || true)"
if grep -qF 'Delta base: origin/main (auto-detected)' <<<"${OUT2}"; then
    echo "ok:   without a push event the auto-detect chain still applies"
else
    echo "FAIL: the non-push chain changed:"; grep 'Delta base' <<<"${OUT2}" | head -3 || true; fail=1
fi
[ "${fail}" -eq 0 ] && echo "test_gate_push_base_is_previous_tip.sh: ALL PASS"
exit "${fail}"
