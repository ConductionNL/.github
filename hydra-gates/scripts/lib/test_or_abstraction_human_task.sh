#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_or_abstraction_human_task.sh — self-test for gate-23 rule 8,
# `human-task-mechanism` (ADR-135 Decision 7), in
# scripts/lint-or-abstraction-anti-patterns.sh.
#
# Fixtures: scripts/test-fixtures/or-abstraction-human-task/{planted,clean}.
# Both arms carry the same OpenRegister TaskService consumer, which must stay
# compliant. planted/ adds one row of each kind (a task-shaped schema, a task
# service, a VTODO writer); clean/ carries only near misses (a `case` with an
# assignee, a status and a deadline, a `taskReport` schema, a meeting,
# MastodonService, a task service interface).
#
# What it ratchets:
#   * the rule is WARN by default: planted exits 0, prints `(warn)` rows,
#     and the terminal line counts them
#   * a forced epoch makes it BLOCK: planted exits 1, clean exits 0
#   * a WARN row is not counted as a BLOCK row by rules 1 to 7
#   * the exception clause: an ADR covering rule 8 suppresses, one covering
#     only rule 5 does not, an expired one stops suppressing
#   * NOT APPLICABLE, never clean, when nothing was inspected
#   * not evaluated in openregister, which owns the task entity
#
# Run: bash scripts/lib/test_or_abstraction_human_task.sh   (exit 0 = pass)
set -uo pipefail

LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
GATE="${GATE:-${LIB_DIR}/../lint-or-abstraction-anti-patterns.sh}"
FIX="${LIB_DIR}/../test-fixtures/or-abstraction-human-task"

if [ ! -f "${GATE}" ] || [ ! -d "${FIX}/planted" ] || [ ! -d "${FIX}/clean" ]; then
    echo "FAIL — gate script or fixtures missing (${GATE}, ${FIX}); nothing can be asserted."
    exit 1
fi

FAILS=0
WORK="$(mktemp -d)"
trap 'rm -rf "${WORK}"' EXIT

FUTURE="$(date -u -d '+180 days' +%Y-%m-%d)"
PAST="$(date -u -d '-2 days' +%Y-%m-%d)"

use_arm() {  # <planted|clean>
    rm -rf "${WORK}/app"
    cp -r "${FIX}/$1" "${WORK}/app"
}

# run_gate <human-task epoch: default|0>
# Rules 1 to 7 are forced to BLOCK so that their exit status is readable; the
# fixtures hold nothing they match.
run_gate() (
    cd "${WORK}/app" || exit 99
    if [ "$1" = "0" ]; then
        HYDRA_OR_GATE_BLOCK_AFTER_EPOCH=0 HYDRA_OR_CAPABILITY_GATE_BLOCK_AFTER_EPOCH=0 \
            HYDRA_OR_HUMAN_TASK_GATE_BLOCK_AFTER_EPOCH=0 bash "${GATE}" >"${WORK}/.out" 2>&1
    else
        HYDRA_OR_GATE_BLOCK_AFTER_EPOCH=0 HYDRA_OR_CAPABILITY_GATE_BLOCK_AFTER_EPOCH=0 \
            bash "${GATE}" >"${WORK}/.out" 2>&1
    fi
    echo $?
)

check() {  # <label> <condition-exit-code>
    if [ "$2" -eq 0 ]; then
        echo "PASS — $1"
    else
        echo "FAIL — $1"
        sed 's/^/        /' "${WORK}/.out"
        FAILS=$((FAILS + 1))
    fi
}
rc_is()  { [ "$(run_gate "$2")" = "$1" ]; }
out_has() { grep -qE -- "$1" "${WORK}/.out"; }

write_adr() {  # <file> <sunset> <rules-annotation> <path...>
    local f="$1" sunset="$2" rules="$3"; shift 3
    mkdir -p "${WORK}/app/openspec/architecture"
    {
        echo "# ADR-006: fixture task exception"
        echo
        echo "- **References:** hydra ADR-022 exception clause, ADR-135 Decision 7"
        echo "- **Sunset:** ${sunset}"
        echo
        for p in "$@"; do echo "- \`${p}\` (gate 23 rules: ${rules})"; done
    } > "${WORK}/app/openspec/architecture/${f}"
}

# --- WARN by default ---------------------------------------------------------
use_arm planted
rc_is 0 default; check "planted: WARN by default, exit 0" $?
out_has '^  \(warn\) \[human-task-mechanism\] task-shaped schema'; check "planted: schema row printed as a WARN row" $?
out_has "^    lib/Settings/fixtureapp_register.json \(schema 'followUpTask'"; check "planted: the schema finding names file and schema" $?
out_has '^    lib/Service/FollowUpTaskService\.php$'; check "planted: the task service is listed" $?
out_has '^    lib/Service/ReminderExport\.php$'; check "planted: the VTODO writer is listed" $?
out_has 'human_task_findings=3 human_task_mode=WARN'; check "planted: terminal line counts 3 WARN rows" $?
out_has '^or_abstraction_findings=3 '; check "planted: the WARN rows count as findings in WARN mode too" $?
! grep -qE '^  \[human-task-mechanism\]' "${WORK}/.out"; check "planted: WARN rows never take the BLOCK shape rules 1 to 7 are counted by" $?
out_has "uses OpenRegister's task entity or TaskService, not counted: lib/Service/ActionItemWriter\.php"; check "planted: the OR TaskService consumer is printed as compliant" $?

# --- BLOCK when the epoch passes ---------------------------------------------
rc_is 1 0; check "planted: BLOCK on a forced epoch, exit 1" $?
out_has '^  \[human-task-mechanism\] app-local task service'; check "planted: BLOCK rows take the counted shape" $?
out_has 'human_task_findings=3 human_task_mode=BLOCK'; check "planted: terminal line says BLOCK" $?

use_arm clean
rc_is 0 0; check "clean: exit 0 even in BLOCK" $?
out_has 'human_task_findings=0 human_task_mode=BLOCK'; check "clean: measured, zero rows, not NA" $?
out_has 'inspected 1 register file\(s\) and 3 PHP file\(s\)'; check "clean: prints what it inspected" $?
! out_has 'MastodonService|TaskServiceInterface|taskReport'; check "clean: near misses are not reported" $?

# --- exception clause ----------------------------------------------------------
use_arm planted
write_adr adr-006-tasks.md "${FUTURE}" 8 lib/Settings/fixtureapp_register.json lib/Service/FollowUpTaskService.php lib/Service/ReminderExport.php
rc_is 0 0; check "an ADR covering rule 8 for all three paths suppresses in BLOCK" $?
out_has '\[human-task-mechanism\] suppressed by app-local exception ADR.*FollowUpTaskService'; check "the suppression is printed" $?

use_arm planted
write_adr adr-006-tasks.md "${FUTURE}" human-task-mechanism lib/Service/FollowUpTaskService.php
rc_is 1 0; check "an ADR naming the rule by key suppresses only the path it names" $?
! out_has '^    lib/Service/FollowUpTaskService\.php$'; check "the named path is gone from the list" $?

use_arm planted
write_adr adr-006-tasks.md "${FUTURE}" 5 lib/Settings/fixtureapp_register.json lib/Service/FollowUpTaskService.php lib/Service/ReminderExport.php
rc_is 1 0; check "an ADR covering rule 5 only does not suppress rule 8" $?
out_has 'still counted: lib/Service/FollowUpTaskService\.php is named by'; check "and says so next to the finding" $?

use_arm planted
write_adr adr-006-tasks.md "${PAST}" 8 lib/Settings/fixtureapp_register.json lib/Service/FollowUpTaskService.php lib/Service/ReminderExport.php
rc_is 1 0; check "an expired rule-8 exception stops suppressing" $?

# --- nothing inspected, and the provider ---------------------------------------
use_arm clean
rm -rf "${WORK}/app/lib"/*
mkdir -p "${WORK}/app/lib/Assets"
rc_is 0 0; check "empty lib/: exit 0" $?
out_has '\[human-task-mechanism\] NOT APPLICABLE'; check "empty lib/: NOT APPLICABLE, not clean" $?
out_has 'human_task_mode=NA'; check "empty lib/: terminal line says NA" $?

use_arm planted
sed -i 's#<id>fixtureapp</id>#<id>openregister</id>#' "${WORK}/app/appinfo/info.xml"
rc_is 0 0; check "openregister owns the task entity: rule 8 is not evaluated there" $?
! out_has 'human-task-mechanism\]'; check "openregister: no rule 8 rows" $?

if [ "${FAILS}" -gt 0 ]; then
    echo "${FAILS} assertion(s) failed."
    exit 1
fi
echo "All human-task-mechanism assertions passed."
exit 0
