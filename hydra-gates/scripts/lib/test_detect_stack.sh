#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_detect_stack.sh - the runner names its stack and declares the gates that
# do not judge it NOT APPLICABLE (.github#1409).
#
# Planted and clean arms differ only in the defect: the planted plugin has no
# SPDX header on its Ruby file (for the Ruby gates that follow); here both arms
# must be detected as a plugin, and a plugin that also ships appinfo/info.xml
# must be a Nextcloud app, not a plugin.

set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="${HERE}/../run-hydra-gates.sh"
FX="${HERE}/fixtures/openproject-plugin"
fail=0
check() { # <name> <expected> <actual>
    if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: expected '$2', got '$3'"; fail=$((fail + 1)); fi
}

for arm in clean planted; do
    check "${arm} arm is a plugin" "openproject-plugin" "$(bash "${HERE}/detect_stack.sh" "${FX}/${arm}")"
done

tmp="$(mktemp -d)"; trap 'rm -rf "${tmp}"' EXIT
cp -R "${FX}/clean/." "${tmp}/"
mkdir -p "${tmp}/appinfo" && : > "${tmp}/appinfo/info.xml"
check "a plugin that ships appinfo/info.xml is a Nextcloud app" "nextcloud-app" "$(bash "${HERE}/detect_stack.sh" "${tmp}")"

other="$(mktemp -d)"
check "an empty tree is other" "other" "$(bash "${HERE}/detect_stack.sh" "${other}")"
rm -rf "${other}"

check "HYDRA_STACK forces the stack" "other" "$(HYDRA_STACK=other bash "${HERE}/detect_stack.sh" "${FX}/clean")"
HYDRA_STACK=bogus bash "${HERE}/detect_stack.sh" "${FX}/clean" > /dev/null 2>&1
check "an unknown HYDRA_STACK is refused" "2" "$?"

work="$(mktemp -d)"; cp -R "${FX}/clean/." "${work}/"
( cd "${work}" && git init -q . && git add -A && git -c user.email=t@t -c user.name=t commit -qm fixture )
out="$(bash "${RUNNER}" "${work}" 2>&1)"
echo "${out}" | grep -q '^\[hydra-gates\] stack: openproject-plugin$' && r=yes || r=no
check "the runner prints the stack" "yes" "${r}"
echo "${out}" | grep -q '^\[gate-5\] route-auth: NOT APPLICABLE — OpenProject plugin (gate reads appinfo/routes.php)$' && r=yes || r=no
check "gate 5 is not applicable on a plugin, by name" "yes" "${r}"
forced="$(HYDRA_STACK=nextcloud-app bash "${RUNNER}" "${work}" 2>&1)"
echo "${forced}" | grep -q '^\[hydra-gates\] stack: nextcloud-app (forced by HYDRA_STACK)$' && r=yes || r=no
check "a forced stack is used and printed" "yes" "${r}"
echo "${forced}" | grep -q 'gate-5\] route-auth: NOT APPLICABLE — OpenProject' && r=bad || r=ok
check "gate 5 is not declared plugin-n/a on a forced Nextcloud stack" "ok" "${r}"
rm -rf "${work}"

if [ "${fail}" -eq 0 ]; then
    echo "all stack-detection checks passed"
else
    echo "${fail} check(s) failed"
    exit 1
fi
