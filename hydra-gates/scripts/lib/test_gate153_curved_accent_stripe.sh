#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
#
# gate-153 (curved-accent-stripe) through the real runner.
#
#   ARM 1  a change adds border-left to a rounded card: FAIL, naming file and line
#   ARM 2  the stripe was already there; the change touches another rule: PASS,
#          the stripe reported as INHERITED
#   ARM 3  no diff base: NOT APPLICABLE, never PASS
#
# The rule-by-rule arms (BEM base radius, inset box-shadow, the ADR-100 bar,
# neutral dividers, square tabs, wide stripes) are in
# test_check_curved_accent_stripe.py.

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
RUNNER="${SCRIPT_DIR}/../run-hydra-gates.sh"

_fail_n=0
_ok()  { printf '  ok:   %s\n' "$1"; }
_bad() { _fail_n=$((_fail_n + 1)); printf '  FAIL: %s\n' "$1"; }

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gate153.XXXXXXXX")"
trap 'rm -rf "${WORK}"' EXIT

_app() {  # <dir> <base css>: a fixture app in git, the base committed
    mkdir -p "$1/appinfo" "$1/css"
    printf '<?xml version="1.0"?>\n<info>\n    <id>fixture</id>\n</info>\n' > "$1/appinfo/info.xml"
    printf '%b' "$2" > "$1/css/app.css"
    git -C "$1" init -q
    git -C "$1" -c user.email=t@t -c user.name=t add -A
    git -C "$1" -c user.email=t@t -c user.name=t commit -qm base
}

_change() {  # <dir> <css>: commit a new version of css/app.css
    printf '%b' "$2" > "$1/css/app.css"
    git -C "$1" -c user.email=t@t -c user.name=t commit -qam change
}

_run() {  # <dir> [runner args]
    local d="$1"; shift
    mkdir -p "${WORK}/logs-$(basename "$d")"
    (cd "$d" && HYDRA_GATE_LOG_DIR="${WORK}/logs-$(basename "$d")" bash "${RUNNER}" "$@" . 2>&1)
}

_verdict() {
    printf '%s\n' "$1" | grep -E '^\[gate-153\] curved-accent-stripe: (PASS|FAIL|WARNING|SKIPPED|NOT APPLICABLE)' | head -1
}

echo "-- ARM 1: a change adds a stripe to a rounded card: FAIL --"
_app "${WORK}/adds" '.card { border-radius: 12px; }\n'
_base="$(git -C "${WORK}/adds" rev-parse HEAD)"
_change "${WORK}/adds" '.card { border-radius: 12px; }\n.card--overdue {\n  border-left: 4px solid var(--color-error);\n}\n'
_out="$(_run "${WORK}/adds" --base "${_base}")"
case "$(_verdict "${_out}")" in
    *FAIL*) _ok "an added stripe fails" ;;
    *)      _bad "expected FAIL, got: $(_verdict "${_out}")" ;;
esac
if printf '%s\n' "${_out}" | grep -q 'css/app.css:3: .card--overdue: border-left 4px'; then
    _ok "the finding names file, line and selector"
else
    _bad "the finding does not name css/app.css:3 and .card--overdue"
fi

echo "-- ARM 2: an old stripe, an unrelated change: PASS, inherited --"
_app "${WORK}/old" '.card {\n  border-radius: 12px;\n  border-left: 4px solid red;\n}\n'
_base="$(git -C "${WORK}/old" rev-parse HEAD)"
_change "${WORK}/old" '.card {\n  border-radius: 12px;\n  border-left: 4px solid red;\n}\n.title { font-weight: bold; }\n'
_out="$(_run "${WORK}/old" --base "${_base}")"
case "$(_verdict "${_out}")" in
    *PASS*) _ok "an inherited stripe does not fail" ;;
    *)      _bad "expected PASS, got: $(_verdict "${_out}")" ;;
esac
if printf '%s\n' "${_out}" | grep -q 'INHERITED, does not count'; then
    _ok "the inherited stripe is still reported"
else
    _bad "the inherited stripe is not reported"
fi

echo "-- ARM 3: no base: NOT APPLICABLE --"
_app "${WORK}/nobase" '.card { border-radius: 12px; border-left: 4px solid red; }\n'
_out="$(HYDRA_GATE_BASE_REF='' _run "${WORK}/nobase")"
case "$(_verdict "${_out}")" in
    *"NOT APPLICABLE"*) _ok "without a base the gate says NOT APPLICABLE" ;;
    *)                  _bad "expected NOT APPLICABLE, got: $(_verdict "${_out}")" ;;
esac

if [ "${_fail_n}" -gt 0 ]; then
    echo "gate-153: ${_fail_n} arm(s) failed"
    exit 1
fi
echo "gate-153: all arms passed"
