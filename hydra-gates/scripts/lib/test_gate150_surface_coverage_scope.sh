#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# gate-150 (surface-coverage): acceptance through the real runner. The census
# and ratchet rules live in test_check_surface_coverage.py; this suite pins what
# only the runner can get wrong: the base it hands the helper, the verdict word,
# the promotion switch, and a run without a base read as a pass.
#
#   ARM 1  a new manifest page no e2e spec reaches: WARNING, naming the page
#   ARM 2  ARM 1 with HYDRA_GATE_SURFACE_COVERAGE_BLOCKING=1: FAIL
#   ARM 3  the same page with a spec that opens it: PASS, with the census line
#   ARM 4  no delta base: NOT APPLICABLE, with the stock printed

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
RUNNER="${SCRIPT_DIR}/../run-hydra-gates.sh"

_fail_n=0
_ok()  { printf '  ok:   %s\n' "$1"; }
_bad() { _fail_n=$((_fail_n + 1)); printf '  FAIL: %s\n' "$1"; }

if ! command -v node > /dev/null 2>&1; then
    echo "FAIL: node is not on PATH; the effective manifest cannot be built, so this suite would assert nothing."
    exit 1
fi

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gate150-scope.XXXXXXXX")"
trap 'rm -rf "${WORK}"' EXIT
APP="${WORK}/app"
mkdir -p "${APP}/appinfo" "${APP}/src/manifest.d" "${APP}/tests/e2e"

cd "${APP}" || exit 1
git init --quiet .
git config user.email fixture@example.invalid
git config user.name Fixture
printf '<?xml version="1.0"?>\n<info>\n    <id>fixture</id>\n    <version>1.0.0</version>\n</info>\n' > appinfo/info.xml
printf '{"version":"1.0.0","menu":[],"pages":[{"id":"Cases","route":"/cases","type":"index"}]}\n' > src/manifest.json
printf "import { test } from '@playwright/test'\ntest('cases', async ({ page }) => {\n\tawait page.goto('/apps/fixture/cases')\n})\n" > tests/e2e/cases.spec.ts
git add -A && git commit --quiet -m "base"
git branch -M base

_branch() { git checkout --quiet base && git checkout --quiet -b "$1"; }
_archive_page() {
    mkdir -p src/manifest.d
    printf '{"pages":[{"id":"Archive","route":"/archive","type":"custom"}]}\n' > src/manifest.d/20-archive.json
}

_branch planted
_archive_page
git add -A && git commit --quiet -m "a page no spec reaches"

_branch clean
_archive_page
printf "import { test } from '@playwright/test'\ntest('archive', async ({ page }) => {\n\tawait page.goto('/apps/fixture/archive')\n})\n" > tests/e2e/archive.spec.ts
git add -A && git commit --quiet -m "a page with its spec"

_run() {  # <branch> [extra runner args...]
    local _b="$1"; shift
    git -C "${APP}" checkout --quiet "${_b}"
    mkdir -p "${WORK}/logs-${_b}"
    HYDRA_GATE_LOG_DIR="${WORK}/logs-${_b}" bash "${RUNNER}" "$@" "${APP}" 2>&1
}

_verdict() {
    printf '%s\n' "$1" | grep -E '^\[gate-150\] surface-coverage: (PASS|FAIL|WARNING|SKIPPED|NOT APPLICABLE)' | head -1
}

echo "-- ARM 1: a new page no spec reaches: WARNING --"
_out="$(_run planted --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *WARNING*) _ok "a new unreached page warns" ;;
    *)         _bad "expected WARNING, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -qF '  new page:Archive (/archive) arrives with no e2e spec that reaches it.'; then
    _ok "the finding names the page and its route"
else
    _bad "the finding does not name page:Archive"
fi

echo "-- ARM 2: the promotion switch blocks --"
_v="$(_verdict "$(HYDRA_GATE_SURFACE_COVERAGE_BLOCKING=1 _run planted --base base)")"
case "${_v}" in
    *FAIL*) _ok "HYDRA_GATE_SURFACE_COVERAGE_BLOCKING=1 makes it FAIL" ;;
    *)      _bad "expected FAIL with the switch on, got: ${_v:-<no verdict>}" ;;
esac

echo "-- ARM 3: the page with its spec: PASS with the census line --"
_out="$(_run clean --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *PASS*) _ok "a new reached page passes" ;;
    *)      _bad "expected PASS, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -qF '[gate-150] surface-coverage: 2 of 2 surface(s) reached by an e2e spec (page 2/2); base 1 of 1; 0 finding(s).'; then
    _ok "the census line counts the stock and the base"
else
    _bad "no census line in the PASS output"
fi

echo "-- ARM 4: no delta base: NOT APPLICABLE with the stock --"
_out="$(_run planted)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *"NOT APPLICABLE"*"stock: 1 of 2 surface(s)"*) _ok "a run without a base is not applicable and prints the stock" ;;
    *)                                            _bad "expected NOT APPLICABLE with the stock, got: ${_v:-<no verdict>}" ;;
esac

echo
if [ "${_fail_n}" -eq 0 ]; then
    echo "gate-150 surface-coverage: all arms passed"
    exit 0
fi
echo "gate-150 surface-coverage: ${_fail_n} arm(s) failed"
exit 1
