#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# gate-146 (dutch-identifier): acceptance over a REAL git history, through the
# real runner. A delta rule needs a base and a change, which a planted/clean
# bundle does not have. The rule-by-rule arms live in
# test_check_dutch_identifier.py; this suite pins what only the runner can get
# wrong: the verdict word, the delta base, and a crash read as a finding.
#
#   ARM 1  a change adds `aantalKlanten`: WARNING (never FAIL), naming it
#   ARM 2  a change adds English names only: PASS, with the census line
#   ARM 3  no delta base: NOT APPLICABLE, never PASS
#   ARM 4  a docs-only change: NOT APPLICABLE
#   ARM 5  a base git cannot resolve: SKIPPED (wiring), never a verdict

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
RUNNER="${SCRIPT_DIR}/../run-hydra-gates.sh"

_fail_n=0
_ok()  { printf '  ok:   %s\n' "$1"; }
_bad() { _fail_n=$((_fail_n + 1)); printf '  FAIL: %s\n' "$1"; }

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gate146-scope.XXXXXXXX")"
trap 'rm -rf "${WORK}"' EXIT
APP="${WORK}/app"
mkdir -p "${APP}/src/store" "${APP}/docs"

cd "${APP}" || exit 1
git init --quiet .
git config user.email fixture@example.invalid
git config user.name Fixture
printf 'export const cases = []\n' > src/store/cases.js
printf '# Fixture\n' > docs/readme.md
git add -A && git commit --quiet -m "base"
git branch -M base

_branch() { git checkout --quiet base && git checkout --quiet -b "$1"; }

_branch dutch
printf 'export const cases = []\nexport const aantalKlanten = 0\n' > src/store/cases.js
git commit --quiet -am "count clients"

_branch english
printf 'export const cases = []\nexport const clientCount = 0\n' > src/store/cases.js
git commit --quiet -am "count clients"

_branch docs
printf '# Fixture\n\nHaal de klant op.\n' > docs/readme.md
git commit --quiet -am "docs"

_run() {  # <branch> [extra runner args...]
    local _b="$1"; shift
    git -C "${APP}" checkout --quiet "${_b}"
    mkdir -p "${WORK}/logs-${_b}"
    HYDRA_GATE_LOG_DIR="${WORK}/logs-${_b}" bash "${RUNNER}" "$@" "${APP}" 2>&1
}

_verdict() {
    printf '%s\n' "$1" | grep -E '^\[gate-146\] dutch-identifier: (PASS|FAIL|WARNING|SKIPPED|NOT APPLICABLE)' | head -1
}

echo "-- ARM 1: a Dutch identifier added: WARNING, named --"
_out="$(_run dutch --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *WARNING*) _ok "a Dutch identifier warns" ;;
    *)         _bad "expected WARNING, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -q "src/store/cases.js:2: identifier 'aantalKlanten'"; then
    _ok "the finding names the file, line and identifier"
else
    _bad "the finding does not name src/store/cases.js:2 aantalKlanten"
fi

echo "-- ARM 2: English names only: PASS with the census line --"
_out="$(_run english --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *PASS*) _ok "English names pass" ;;
    *)      _bad "expected PASS, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -q '^\[gate-146\] dutch-identifier: checked 1 added line(s), 0 Dutch'; then
    _ok "the census line counts the added lines"
else
    _bad "no census line in the PASS output"
fi

echo "-- ARM 3: no delta base: NOT APPLICABLE --"
_v="$(_verdict "$(HYDRA_GATE_BASE_REF='' _run dutch)")"
case "${_v}" in
    *"NOT APPLICABLE"*) _ok "without a base the gate says it read nothing" ;;
    *)                  _bad "expected NOT APPLICABLE without a base, got: ${_v:-<no verdict>}" ;;
esac

echo "-- ARM 4: a docs-only change: NOT APPLICABLE --"
_v="$(_verdict "$(_run docs --base base)")"
case "${_v}" in
    *"NOT APPLICABLE"*) _ok "a change with no added code line is not a pass" ;;
    *)                  _bad "expected NOT APPLICABLE for a docs-only change, got: ${_v:-<no verdict>}" ;;
esac

echo "-- ARM 5: the checker cannot diff: SKIPPED, never a verdict --"
_out="$(cd "${APP}" && git checkout --quiet dutch && mkdir -p "${WORK}/logs-crash" \
    && HYDRA_GATE_LOG_DIR="${WORK}/logs-crash" python3 "${SCRIPT_DIR}/check_dutch_identifier.py" . --base no-such-ref 2>&1; echo "rc=$?")"
case "${_out}" in
    *"rc=2"*) _ok "an unresolvable base exits 2, which the runner reads as wiring" ;;
    *)        _bad "expected exit 2 for an unresolvable base, got: $(printf '%s' "${_out}" | tail -1)" ;;
esac

echo
if [ "${_fail_n}" -eq 0 ]; then
    echo "test_gate146_dutch_identifier_scope.sh: ALL PASS"
    exit 0
fi
echo "test_gate146_dutch_identifier_scope.sh: ${_fail_n} FAILURE(S)"
exit 1
