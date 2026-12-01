#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# gate-102 (manifest-l10n-coverage), the all-keys half of ADR-137 Decision 10,
# over a REAL git history through the real runner. The manifest half has its
# planted/clean bundle; this half judges what a change ADDS to l10n/en.json,
# which needs a base. Rule-by-rule arms are in test_check_manifest_l10n_coverage.py.
#
#   ARM 1  a key added to en.json and missing in nl.json: FAIL, naming it
#   ARM 2  the new key in en and nl, missing in de: PASS, the de gap and the
#          older gap on a NOTE line (Ruben, 2026-12-01: en and nl are required)
#   ARM 3  ARM 2's tree with no delta base: PASS (nothing is new), gaps noted

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
RUNNER="${SCRIPT_DIR}/../run-hydra-gates.sh"

_fail_n=0
_ok()  { printf '  ok:   %s\n' "$1"; }
_bad() { _fail_n=$((_fail_n + 1)); printf '  FAIL: %s\n' "$1"; }

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gate102-locale.XXXXXXXX")"
trap 'rm -rf "${WORK}"' EXIT
APP="${WORK}/app"
mkdir -p "${APP}/l10n"

_bundle() {  # <file> <json translations object>
    printf '{"translations": %s, "pluralForm": "nplurals=2; plural=(n != 1);"}\n' "$2" > "l10n/$1"
}

cd "${APP}" || exit 1
git init --quiet .
git config user.email fixture@example.invalid
git config user.name Fixture
_bundle en.json '{"Cases": "Cases", "Archive": "Archive"}'
_bundle nl.json '{"Cases": "Zaken", "Archive": "Archief"}'
_bundle de.json '{"Cases": "Vorgänge"}'
git add -A && git commit --quiet -m "base"
git branch -M base

git checkout --quiet -b untranslated
_bundle en.json '{"Cases": "Cases", "Archive": "Archive", "Export decisions": "Export decisions"}'
_bundle de.json '{"Cases": "Vorgänge", "Export decisions": "Beschlüsse exportieren"}'
git commit --quiet -am "add an export button, no Dutch"

git checkout --quiet base && git checkout --quiet -b translated
_bundle en.json '{"Cases": "Cases", "Archive": "Archive", "Export decisions": "Export decisions"}'
_bundle nl.json '{"Cases": "Zaken", "Archive": "Archief", "Export decisions": "Besluiten exporteren"}'
git commit --quiet -am "add an export button in en and nl"

_run() {  # <branch> [extra runner args...]
    local _b="$1"; shift
    git -C "${APP}" checkout --quiet "${_b}"
    mkdir -p "${WORK}/logs-${_b}"
    HYDRA_GATE_LOG_DIR="${WORK}/logs-${_b}" bash "${RUNNER}" "$@" "${APP}" 2>&1
}

_verdict() {
    printf '%s\n' "$1" | grep -E '^\[gate-102\] manifest-l10n-coverage: (PASS|FAIL|WARNING|SKIPPED|NOT APPLICABLE)' | head -1
}

echo "-- ARM 1: a new key missing in nl: FAIL --"
_out="$(_run untranslated --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *FAIL*) _ok "the untranslated new key fails" ;;
    *)      _bad "expected FAIL, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -q 'FAIL l10n/nl.json: key added in this change is missing or empty: Export decisions'; then
    _ok "the finding names nl.json and the key"
else
    _bad "the finding does not name l10n/nl.json and 'Export decisions'"
fi

echo "-- ARM 2: the new key in en and nl, missing in de: PASS, reported --"
_out="$(_run translated --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *PASS*) _ok "a new key missing only outside en and nl does not fail" ;;
    *)      _bad "expected PASS, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -q '^\[gate-102\] NOTE: 1 new key(s) missing in a locale other than en and nl, and 1 older locale key gap(s), reported'; then
    _ok "the de gap and the older gap are reported on a NOTE line"
else
    _bad "no NOTE line counting the de gap and the older gap"
fi

echo "-- ARM 3: no delta base: nothing is new, PASS --"
_out="$(HYDRA_GATE_BASE_REF='' _run translated)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *PASS*) _ok "without a base no key is judged new" ;;
    *)      _bad "expected PASS without a base, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -q '^\[gate-102\] NOTE: 0 new key(s) missing in a locale other than en and nl, and 2 older locale key gap(s), reported'; then
    _ok "without a base every gap is reported"
else
    _bad "no NOTE line counting both gaps"
fi

echo
if [ "${_fail_n}" -eq 0 ]; then
    echo "test_gate102_locale_keys_scope.sh: ALL PASS"
    exit 0
fi
echo "test_gate102_locale_keys_scope.sh: ${_fail_n} FAILURE(S)"
exit 1
