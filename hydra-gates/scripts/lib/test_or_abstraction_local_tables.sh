#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_or_abstraction_local_tables.sh — self-test for gate-23's local-tables
# row (ADR-128 Decision 2): an app with classes in lib/Db/ and no app-local
# exception ADR naming them fails, in every mode.
#
#   * lib/Db/ with no ADR fails even while both bake-in epochs are in the
#     future (the row is hard from the start)
#   * an ADR citing ADR-128 that names `lib/Db/` suppresses every file under it,
#     and the suppression is printed with the ADR
#   * an ADR naming one file leaves its sibling counted
#   * an ADR citing neither ADR-022 nor ADR-128 buys nothing
#   * `Gate 23 rules: or-capability:local-tables` covers the row; a list naming
#     only another rule does not
#   * an expired sunset stops suppressing
#   * lib/Db/<sub>/ counts, lib/Service/Db/ does not
#   * openregister, the provider, is not evaluated
#
# Run: bash scripts/lib/test_or_abstraction_local_tables.sh   (exit 0 = pass)
# GATE=<path> points the suite at another copy of the gate script.
set -uo pipefail

LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
GATE="${GATE:-${LIB_DIR}/../lint-or-abstraction-anti-patterns.sh}"

if [ ! -f "${GATE}" ]; then
    echo "FAIL — gate script not found at ${GATE}; this suite cannot assert anything."
    exit 1
fi

FAILS=0
WORK="$(mktemp -d)"
trap 'rm -rf "${WORK}"' EXIT

FUTURE="$(date -u -d '+180 days' +%Y-%m-%d)"
PAST="$(date -u -d '-2 days' +%Y-%m-%d)"
FUTURE_EPOCH="$(date -u -d '+365 days' +%s)"

# Both epochs in the FUTURE: every other rule is WARN-only, so a non-zero exit
# can only come from a row that is hard by itself.
run_gate() (
    cd "${WORK}" \
        && HYDRA_OR_GATE_BLOCK_AFTER_EPOCH="${FUTURE_EPOCH}" \
           HYDRA_OR_CAPABILITY_GATE_BLOCK_AFTER_EPOCH="${FUTURE_EPOCH}" \
           bash "${GATE}" lib >"${WORK}/.out" 2>&1
    echo $?
)

assert_rc() { # <expected-rc> <label>
    local want="$1" label="$2" got
    got="$(run_gate)"
    if [ "${got}" = "${want}" ]; then
        echo "PASS — ${label}"
    else
        echo "FAIL — ${label} (expected exit ${want}, got ${got})"
        sed 's/^/        /' "${WORK}/.out"
        FAILS=$((FAILS + 1))
    fi
}

assert_out() { # <yes|no> <regex> <label>   (on the LAST run's output)
    local want="$1" rx="$2" label="$3"
    if grep -qE -- "${rx}" "${WORK}/.out"; then
        if [ "${want}" = "yes" ]; then echo "PASS — ${label}"; return; fi
    elif [ "${want}" = "no" ]; then
        echo "PASS — ${label}"; return
    fi
    echo "FAIL — ${label} (wanted match=${want} for /${rx}/)"
    sed 's/^/        /' "${WORK}/.out"
    FAILS=$((FAILS + 1))
}

reset_tree() {  # [app-id]
    rm -rf "${WORK}/lib" "${WORK}/openspec" "${WORK}/appinfo"
    mkdir -p "${WORK}/lib/Db" "${WORK}/appinfo" "${WORK}/openspec/architecture"
    printf '<?xml version="1.0"?>\n<info>\n  <id>%s</id>\n</info>\n' "${1:-fixtureapp}" > "${WORK}/appinfo/info.xml"
    printf '<?php\nclass Dashboard {}\n' > "${WORK}/lib/Db/Dashboard.php"
    printf '<?php\nclass DashboardMapper {}\n' > "${WORK}/lib/Db/DashboardMapper.php"
}

# write_adr <file> <cites: 128|022|none> <sunset: none|DATE> <path...>
# ADR_RULES adds a `- **Gate 23 rules:** <list>` metadata bullet. Every
# path-shaped token anywhere in an ADR counts as named, so the References line
# carries none: the paths under test are the only ones the ADR names.
write_adr() {
    local f="$1" cites="$2" sunset="$3"; shift 3
    {
        echo "# ADR-004: Local tables for the shell"
        echo
        echo "- **Status:** Proposed"
        case "${cites}" in
            128) echo "- **References:** hydra ADR-128 (data layer), Decision 2." ;;
            022) echo "- **References:** hydra ADR-022 (Apps consume OpenRegister abstractions), exception clause" ;;
            *)   echo "- **References:** nothing in particular" ;;
        esac
        [ "${sunset}" != "none" ] && echo "- **Sunset:** ${sunset}"
        [ -n "${ADR_RULES:-}" ] && echo "- **Gate 23 rules:** ${ADR_RULES}"
        echo
        echo "## Decision"
        echo
        for p in "$@"; do echo "The entity and mapper classes live in \`${p}\`."; done
    } > "${WORK}/openspec/architecture/${f}"
}

ROW='\[or-capability:local-tables \(ADR-128\)\] app-local tables in lib/Db/'

# --- control: a tree without lib/Db is clean ---------------------------------
reset_tree
rm -rf "${WORK}/lib/Db"
mkdir -p "${WORK}/lib/Service"
printf '<?php\nclass Thing {}\n' > "${WORK}/lib/Service/Thing.php"
assert_rc 0 "control: no lib/Db/ is clean"

# --- positive control: lib/Db/ with no ADR fails, in WARN mode ----------------
reset_tree
assert_rc 1 "lib/Db/ with no exception ADR fails while every other rule is still WARN-only"
assert_out yes "${ROW}" "the finding names the row"
assert_out yes '\[hard: blocks in every mode\]' "the finding says it is hard"
assert_out yes '^    lib/Db/Dashboard\.php$' "the finding lists lib/Db/Dashboard.php"
assert_out yes '^    lib/Db/DashboardMapper\.php$' "the finding lists lib/Db/DashboardMapper.php"
assert_out yes '^or_abstraction_findings=1 ' "the tally counts the row once"

# --- an ADR citing ADR-128 and naming lib/Db/ suppresses everything under it --
write_adr "adr-004-local-tables.md" 128 "${FUTURE}" "lib/Db/"
assert_rc 0 "an ADR citing ADR-128 that names lib/Db/ suppresses the row"
assert_out yes 'local-tables \(ADR-128\)\] suppressed by app-local exception ADR.*lib/Db/Dashboard\.php' "the suppression is printed per file"
assert_out yes "adr-004-local-tables\.md, sunset ${FUTURE}" "the suppression names the ADR and its sunset"
assert_out yes 'names no gate 23 rules' "a rule-less ADR is read as rule 7 and asked to name its rules"

# --- the same with an ADR-022 citation --------------------------------------
reset_tree
write_adr "adr-004-local-tables.md" 022 "${FUTURE}" "lib/Db/"
assert_rc 0 "an ADR citing ADR-022 that names lib/Db/ suppresses the row too"

# --- an ADR citing neither buys nothing --------------------------------------
reset_tree
write_adr "adr-004-local-tables.md" none "${FUTURE}" "lib/Db/"
assert_rc 1 "an ADR citing neither ADR-022 nor ADR-128 does not suppress"

# --- one file named, its sibling still counted -------------------------------
reset_tree
write_adr "adr-004-local-tables.md" 128 "${FUTURE}" "lib/Db/Dashboard.php"
assert_rc 1 "an ADR naming one file leaves the other lib/Db/ file counted"
assert_out no '^    lib/Db/Dashboard\.php$' "the named file is not listed"
assert_out yes '^    lib/Db/DashboardMapper\.php$' "the unnamed sibling is listed"

# --- the explicit rule list --------------------------------------------------
reset_tree
ADR_RULES="or-capability:local-tables" write_adr "adr-004-local-tables.md" 128 "${FUTURE}" "lib/Db/"
assert_rc 0 "'Gate 23 rules: or-capability:local-tables' covers the row"
assert_out no 'names no gate 23 rules' "an ADR with a rule list is not asked for one"

reset_tree
ADR_RULES="4" write_adr "adr-004-local-tables.md" 128 "${FUTURE}" "lib/Db/"
assert_rc 1 "a rule list naming only rule 4 does not cover the row"
assert_out yes 'still counted: lib/Db/Dashboard\.php is named by .*covers it for rules: 4\. Not this one' "the finding says which rules the ADR covers"

# --- an expired sunset stops suppressing -------------------------------------
reset_tree
write_adr "adr-004-local-tables.md" 128 "${PAST}" "lib/Db/"
assert_rc 1 "an exception ADR whose sunset has passed no longer suppresses"
assert_out yes 'EXPIRED, so it counts again' "the expiry is printed"

# --- where lib/Db/ is --------------------------------------------------------
reset_tree
rm -f "${WORK}"/lib/Db/*.php
mkdir -p "${WORK}/lib/Db/Sub" "${WORK}/lib/Service/Db"
printf '<?php\nclass Inner {}\n' > "${WORK}/lib/Db/Sub/Inner.php"
printf '<?php\nclass Helper {}\n' > "${WORK}/lib/Service/Db/Helper.php"
assert_rc 1 "a class in a subdirectory of lib/Db/ counts"
assert_out yes '^    lib/Db/Sub/Inner\.php$' "lib/Db/Sub/Inner.php is listed"
assert_out no 'lib/Service/Db/Helper\.php' "lib/Service/Db/ is not lib/Db/"

# --- the provider is not evaluated -------------------------------------------
reset_tree openregister
assert_rc 0 "openregister's own lib/Db/ is not evaluated"
assert_out no "${ROW}" "and the row does not print for it"

echo
if [ "${FAILS}" -eq 0 ]; then
    echo "ALL assertions passed."
    exit 0
fi
echo "${FAILS} assertion(s) FAILED."
exit 1
