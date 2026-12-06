#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_gate151_req_format_scope.sh — gate 151 judges the spec files a change
# touches, warns by default, and never passes over nothing.
#
#   ARM 1  base carries a legacy spec; the change touches only README.md
#          -> NOT APPLICABLE (inherited backlog is not this change's)
#   ARM 2  the change edits the legacy spec          -> WARNING, finding named
#   ARM 3  ARM 2 with HYDRA_GATE_REQ_FORMAT_BLOCKING=1 -> FAIL
#   ARM 4  the change rewrites the heading canonically -> PASS + census line
#   ARM 5  no delta base                              -> every spec judged (census)
#   ARM 6  a checker that dies                        -> SKIPPED (wiring), never PASS
#   ARM 7  no openspec/specs/                         -> NOT APPLICABLE
#
# Run: bash scripts/lib/test_gate151_req_format_scope.sh   (exit 0 = green)

set -u

_here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
_scripts="$(cd "${_here}/.." && pwd)"
_runner="${HYDRA_GATES_RUNNER_UNDER_TEST:-${_scripts}/run-hydra-gates.sh}"

_failures=0
_ok()  { echo "  ok   — $1"; }
_bad() { echo "  FAIL — $1"; _failures=$((_failures + 1)); }

echo "test_gate151_req_format_scope.sh"

_tmp="$(mktemp -d "${TMPDIR:-/tmp}/hydra-gate151.XXXXXX")"
trap 'rm -rf "${_tmp}"' EXIT

_legacy='# Notes

## Requirements

### REQ-NT-001: The system MUST store a note

The system MUST store a note.

#### Scenario: A note is saved
- GIVEN a case
- WHEN a note is added
- THEN it is stored
'
_canonical="${_legacy/\#\#\# REQ-NT-001: The system MUST store a note/### Requirement: The system MUST store a note (NT-001)}"

_app="${_tmp}/app"
mkdir -p "${_app}/openspec/specs/notes" "${_app}/openspec/specs/other"
printf '%s' "${_legacy}" > "${_app}/openspec/specs/notes/spec.md"
printf '%s' "${_legacy}" > "${_app}/openspec/specs/other/spec.md"
_git() { git -C "${_app}" -c user.email=t@t -c user.name=t "$@" >/dev/null 2>&1; }
_git init -q .
_git add -A
_git commit -qm base
_base="$(git -C "${_app}" rev-parse HEAD)"

_run() {  # <out> [env...] -- [runner args...]
    local _out="$1"; shift
    local _env=()
    while [ "$#" -gt 0 ] && [ "$1" != "--" ]; do _env+=("$1"); shift; done
    [ "${1:-}" = "--" ] && shift
    local _logs; _logs="$(mktemp -d "${_tmp}/logs.XXXX")"
    (
        cd "${_app}" || exit 1
        env HYDRA_GATE_LOG_DIR="${_logs}" "${_env[@]}" bash "${_runner}" "$@" . > "${_out}" 2>&1
    )
    printf '%s' "${_logs}" > "${_out}.logdir"
}

_verdict() { grep -oE "^\[gate-151\] req-format: (PASS|FAIL|WARNING|NOT APPLICABLE|SKIPPED( \([a-z]+\))?)" "$1" | head -1 | sed 's/^[^:]*: //'; }

_expect() {  # <label> <out> <want>
    local _v; _v="$(_verdict "$2")"
    if [ "${_v}" = "$3" ]; then _ok "$1: gate-151 is ${_v}"; else _bad "$1: gate-151 is '${_v}', expected $3"; fi
}

echo "  -- ARM 1: a change touching no spec"
printf 'docs\n' > "${_app}/README.md"
_git add -A
_git commit -qm docs
_run "${_tmp}/1.txt" -- --base "${_base}"
_expect "ARM 1" "${_tmp}/1.txt" "NOT APPLICABLE"

echo "  -- ARM 2: the change edits a legacy spec"
printf '\nMore context.\n' >> "${_app}/openspec/specs/notes/spec.md"
_git add -A
_git commit -qm "touch notes spec"
_run "${_tmp}/2.txt" -- --base "${_base}"
_expect "ARM 2" "${_tmp}/2.txt" WARNING
if grep -q 'openspec/specs/notes/spec.md:5 rule=legacy-heading' "$(cat "${_tmp}/2.txt.logdir")/hydra-gate-req-format.log" 2>/dev/null; then
    _ok "ARM 2: the log names the file, line and rule"
else
    _bad "ARM 2: the log does not name openspec/specs/notes/spec.md:5 rule=legacy-heading"
fi
if grep -q 'openspec/specs/other/spec.md' "$(cat "${_tmp}/2.txt.logdir")/hydra-gate-req-format.log" 2>/dev/null; then
    _bad "ARM 2: the untouched spec was judged — inherited backlog leaked into the change"
else
    _ok "ARM 2: the untouched spec was not judged"
fi

echo "  -- ARM 3: the blocking switch"
_run "${_tmp}/3.txt" HYDRA_GATE_REQ_FORMAT_BLOCKING=1 -- --base "${_base}"
_expect "ARM 3" "${_tmp}/3.txt" FAIL

echo "  -- ARM 4: the heading is rewritten"
printf '%s' "${_canonical}" > "${_app}/openspec/specs/notes/spec.md"
_git add -A
_git commit -qm "canonical heading"
_run "${_tmp}/4.txt" -- --base "${_base}"
_expect "ARM 4" "${_tmp}/4.txt" PASS
if grep -qE '^\[gate-151\] req-format: checked 1 spec file\(s\), 1 requirement\(s\): 0 finding\(s\)$' "${_tmp}/4.txt"; then
    _ok "ARM 4: the census line is printed on a PASS"
else
    _bad "ARM 4: no census line on the PASS"
fi

echo "  -- ARM 5: no delta base"
_run "${_tmp}/5.txt" --
_expect "ARM 5" "${_tmp}/5.txt" WARNING
if grep -qE '^\[gate-151\] req-format: checked 2 spec file\(s\)' "${_tmp}/5.txt"; then
    _ok "ARM 5: every spec file was judged"
else
    _bad "ARM 5: the run without a base did not judge both spec files"
fi

echo "  -- ARM 6: a checker that dies"
_fake="${_tmp}/fakebin"
mkdir -p "${_fake}"
printf '#!/bin/sh\nexit 1\n' > "${_fake}/python3"
chmod +x "${_fake}/python3"
_run "${_tmp}/6.txt" PATH="${_fake}:${PATH}" -- --base "${_base}"
case "$(_verdict "${_tmp}/6.txt")" in
    "SKIPPED (wiring)") _ok "ARM 6: a dead checker is SKIPPED (wiring)" ;;
    *) _bad "ARM 6: a dead checker gave '$(_verdict "${_tmp}/6.txt")', expected SKIPPED (wiring)" ;;
esac

echo "  -- ARM 7: no openspec/specs/"
_empty="${_tmp}/empty"
mkdir -p "${_empty}"
printf 'x\n' > "${_empty}/README.md"
git -C "${_empty}" init -q . && git -C "${_empty}" add -A \
    && git -C "${_empty}" -c user.email=t@t -c user.name=t commit -qm x >/dev/null 2>&1
( cd "${_empty}" && HYDRA_GATE_LOG_DIR="$(mktemp -d "${_tmp}/logs.XXXX")" bash "${_runner}" . > "${_tmp}/7.txt" 2>&1 )
_expect "ARM 7" "${_tmp}/7.txt" "NOT APPLICABLE"

echo
if [ "${_failures}" -gt 0 ]; then
    echo "FAILED — ${_failures} assertion(s)"
    exit 1
fi
echo "ALL test_gate151_req_format_scope assertions passed"
