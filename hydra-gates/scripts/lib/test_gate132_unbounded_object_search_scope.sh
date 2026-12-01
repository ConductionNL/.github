#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# gate-132 (unbounded-object-search): acceptance through the real runner. The
# rule-by-rule arms live in test_check_unbounded_object_search.py; this suite
# pins what only the runner can get wrong: the diff scope, the verdict word,
# the promotion switch, and an empty scope read as a pass.
#
#   ARM 1  a new searchObjects() with no limit: WARNING, naming file and line
#   ARM 2  ARM 1 with HYDRA_GATE_UNBOUNDED_OBJECT_SEARCH_BLOCKING=1: FAIL
#   ARM 3  a new call with '_limit': PASS, with the census line
#   ARM 4  a new call with no limit and a '// unbounded: <reason>': PASS
#   ARM 5  a docs-only change over an inherited unbounded call: NOT APPLICABLE
#   ARM 6  no delta base: NOT APPLICABLE, with the sweep's size, never PASS
#   ARM 7  no PHP under lib/: NOT APPLICABLE

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
RUNNER="${SCRIPT_DIR}/../run-hydra-gates.sh"

_fail_n=0
_ok()  { printf '  ok:   %s\n' "$1"; }
_bad() { _fail_n=$((_fail_n + 1)); printf '  FAIL: %s\n' "$1"; }

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gate132-scope.XXXXXXXX")"
trap 'rm -rf "${WORK}"' EXIT
APP="${WORK}/app"
mkdir -p "${APP}/appinfo" "${APP}/lib/Service"

_class() {  # <name> <body line>
    printf '<?php\nnamespace OCA\\Fixture\\Service;\n\nclass %s\n{\n    public function rows(): array\n    {\n%s\n    }\n}\n' "$1" "$2" > "lib/Service/$1.php"
}

cd "${APP}" || exit 1
git init --quiet .
git config user.email fixture@example.invalid
git config user.name Fixture
printf '<?xml version="1.0"?>\n<info>\n    <id>fixture</id>\n    <version>1.0.0</version>\n</info>\n' > appinfo/info.xml
_class Inherited '        return $this->objectService->findAll([]);'
printf 'fixture\n' > README.md
git add -A && git commit --quiet -m "base"
git branch -M base

_branch() { git checkout --quiet base && git checkout --quiet -b "$1"; }

_branch planted
_class Fresh '        return $this->objectService->searchObjects(['"'"'filters'"'"' => []]);'
git add -A && git commit --quiet -m "an unbounded search"

_branch clean
_class Fresh '        return $this->objectService->searchObjects(['"'"'_limit'"'"' => 20]);'
git add -A && git commit --quiet -m "a bounded search"

_branch justified
_class Fresh '        // unbounded: a repair step walks every row once
        return $this->objectService->searchObjects(['"'"'_limit'"'"' => false]);'
git add -A && git commit --quiet -m "an unbounded search with a reason"

_branch docs
printf 'changed\n' > README.md
git commit --quiet -am "docs only"

_run() {  # <branch> [extra runner args...]
    local _b="$1"; shift
    git -C "${APP}" checkout --quiet "${_b}"
    mkdir -p "${WORK}/logs-${_b}"
    HYDRA_GATE_LOG_DIR="${WORK}/logs-${_b}" bash "${RUNNER}" "$@" "${APP}" 2>&1
}

_verdict() {
    printf '%s\n' "$1" | grep -E '^\[gate-132\] unbounded-object-search: (PASS|FAIL|WARNING|SKIPPED|NOT APPLICABLE)' | head -1
}

echo "-- ARM 1: an unbounded search: WARNING --"
_out="$(_run planted --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *WARNING*) _ok "a new unbounded search warns" ;;
    *)         _bad "expected WARNING, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -q 'lib/Service/Fresh.php:8 ->searchObjects() passes no limit'; then
    _ok "the finding names the file, line and method"
else
    _bad "the finding does not name lib/Service/Fresh.php:8 ->searchObjects()"
fi
if printf '%s\n' "${_out}" | grep -q 'lib/Service/Inherited.php'; then
    _bad "the inherited call outside the diff was judged"
else
    _ok "the inherited call outside the diff is not judged"
fi

echo "-- ARM 2: the promotion switch blocks --"
_v="$(_verdict "$(HYDRA_GATE_UNBOUNDED_OBJECT_SEARCH_BLOCKING=1 _run planted --base base)")"
case "${_v}" in
    *FAIL*) _ok "HYDRA_GATE_UNBOUNDED_OBJECT_SEARCH_BLOCKING=1 makes it FAIL" ;;
    *)      _bad "expected FAIL with the switch on, got: ${_v:-<no verdict>}" ;;
esac

echo "-- ARM 3: a bounded search: PASS --"
_out="$(_run clean --base base)"
_v="$(_verdict "${_out}")"
case "${_v}" in
    *PASS*) _ok "a bounded search passes" ;;
    *)      _bad "expected PASS, got: ${_v:-<no verdict>}" ;;
esac
if printf '%s\n' "${_out}" | grep -q '^\[gate-132\] unbounded-object-search: checked 1 call(s) in 1 file(s)'; then
    _ok "the census line counts what was judged"
else
    _bad "no census line in the PASS output"
fi

echo "-- ARM 4: an unbounded search with a reason: PASS --"
_v="$(_verdict "$(_run justified --base base)")"
case "${_v}" in
    *PASS*) _ok "'// unbounded: <reason>' clears the call" ;;
    *)      _bad "expected PASS, got: ${_v:-<no verdict>}" ;;
esac

echo "-- ARM 5: docs only: NOT APPLICABLE --"
_v="$(_verdict "$(_run docs --base base)")"
case "${_v}" in
    *"NOT APPLICABLE"*) _ok "a change that touches no call is not applicable" ;;
    *)                  _bad "expected NOT APPLICABLE, got: ${_v:-<no verdict>}" ;;
esac

echo "-- ARM 6: no delta base: NOT APPLICABLE with the sweep size --"
_v="$(_verdict "$(_run planted)")"
case "${_v}" in
    *"NOT APPLICABLE"*"whole-tree sweep checked 2 call(s)"*) _ok "a run without a base judges nothing and states the backlog" ;;
    *) _bad "expected NOT APPLICABLE with the sweep size, got: ${_v:-<no verdict>}" ;;
esac

echo "-- ARM 7: no PHP under lib/: NOT APPLICABLE --"
mkdir -p "${WORK}/nophp/appinfo" "${WORK}/logs-nophp"
cp "${APP}/appinfo/info.xml" "${WORK}/nophp/appinfo/"
(cd "${WORK}/nophp" && git init --quiet . && git add -A && git -c user.email=f@example.invalid -c user.name=f commit --quiet -m base)
_v="$(_verdict "$(HYDRA_GATE_LOG_DIR="${WORK}/logs-nophp" bash "${RUNNER}" "${WORK}/nophp" 2>&1)")"
case "${_v}" in
    *"NOT APPLICABLE"*) _ok "a repository without PHP under lib/ is not applicable" ;;
    *)                  _bad "expected NOT APPLICABLE, got: ${_v:-<no verdict>}" ;;
esac

echo
if [ "${_fail_n}" -eq 0 ]; then
    echo "gate-132 scope: all arms passed"
    exit 0
fi
echo "gate-132 scope: ${_fail_n} arm(s) failed"
exit 1
