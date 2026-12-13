#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Conduction <info@conduction.nl>
# SPDX-License-Identifier: EUPL-1.2
#
# gate-125 (dialog-shell) through the real runner.
#
#   ARM 1  a dialog that mounts a multi-line <NcDialog>: FAIL, naming the file
#   ARM 2  the same dialog on CnDialog: PASS with the census line
#   ARM 3  an NcModal panel that carries '@dialog-shell exclude {reason}': PASS,
#          counted as excluded; the same marker without a reason: FAIL
#   ARM 4  a repository with no src/dialogs/ or src/modals/: NOT APPLICABLE
#
# The rule-by-rule arms (names that only start alike, commented-out mounts,
# the .modal-header__name style, CSS comments) are in test_check_dialog_shell.py.

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
RUNNER="${SCRIPT_DIR}/../run-hydra-gates.sh"

_fail_n=0
_ok()  { printf '  ok:   %s\n' "$1"; }
_bad() { _fail_n=$((_fail_n + 1)); printf '  FAIL: %s\n' "$1"; }

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gate125.XXXXXXXX")"
trap 'rm -rf "${WORK}"' EXIT

_app() {  # <dir>: a fixture app with an empty src/dialogs/
    mkdir -p "$1/appinfo" "$1/src/dialogs"
    printf '<?xml version="1.0"?>\n<info>\n    <id>fixture</id>\n</info>\n' > "$1/appinfo/info.xml"
}

_run() {  # <dir>
    mkdir -p "${WORK}/logs-$(basename "$1")"
    (cd "$1" && HYDRA_GATE_LOG_DIR="${WORK}/logs-$(basename "$1")" bash "${RUNNER}" . 2>&1)
}

_verdict() {
    printf '%s\n' "$1" | grep -E '^\[gate-125\] dialog-shell: (PASS|FAIL|WARNING|SKIPPED|NOT APPLICABLE)' | head -1
}

echo "-- ARM 1: a dialog mounting NcDialog: FAIL --"
_app "${WORK}/mounts"
printf '<template>\n\t<NcDialog\n\t\t:open="open"\n\t\tname="Delete">\n\t\t<p>x</p>\n\t</NcDialog>\n</template>\n' \
    > "${WORK}/mounts/src/dialogs/DeleteThingDialog.vue"
_out="$(_run "${WORK}/mounts")"
case "$(_verdict "${_out}")" in
    *FAIL*) _ok "a dialog that mounts NcDialog fails" ;;
    *)      _bad "expected FAIL, got: $(_verdict "${_out}")" ;;
esac
if printf '%s\n' "${_out}" | grep -q '^  src/dialogs/DeleteThingDialog.vue:2: mounts <NcDialog> directly'; then
    _ok "the failure names the file and line"
else
    _bad "the failure does not name src/dialogs/DeleteThingDialog.vue:2"
fi

echo "-- ARM 2: the same dialog on CnDialog: PASS --"
_app "${WORK}/shell"
printf '<template>\n\t<CnDialog\n\t\tname="Delete"\n\t\t@closing="close">\n\t\t<p>x</p>\n\t</CnDialog>\n</template>\n' \
    > "${WORK}/shell/src/dialogs/DeleteThingDialog.vue"
_out="$(_run "${WORK}/shell")"
case "$(_verdict "${_out}")" in
    *PASS*) _ok "a dialog on the shell passes" ;;
    *)      _bad "expected PASS, got: $(_verdict "${_out}")" ;;
esac
if printf '%s\n' "${_out}" | grep -q '^\[gate-125\] dialog-shell: checked 1 dialog file(s), 0 excluded'; then
    _ok "the census line reaches the run's output"
else
    _bad "no census line in the PASS output"
fi

echo "-- ARM 3: an exclusion with and without a reason --"
_app "${WORK}/excluded"
mkdir -p "${WORK}/excluded/src/modals"
printf '<template>\n\t<NcModal @close="close"><div /></NcModal>\n</template>\n<script>\n/**\n * @dialog-shell exclude a positioned panel, not a dialog\n */\nexport default {}\n</script>\n' \
    > "${WORK}/excluded/src/modals/WidgetMovePanel.vue"
_out="$(_run "${WORK}/excluded")"
case "$(_verdict "${_out}")" in
    *PASS*) _ok "an exclusion with a reason passes" ;;
    *)      _bad "expected PASS, got: $(_verdict "${_out}")" ;;
esac
if printf '%s\n' "${_out}" | grep -q '^\[gate-125\] dialog-shell: checked 1 dialog file(s), 1 excluded'; then
    _ok "the excluded file is counted"
else
    _bad "the census does not count the excluded file"
fi
sed -i 's/@dialog-shell exclude a positioned panel, not a dialog/@dialog-shell exclude/' "${WORK}/excluded/src/modals/WidgetMovePanel.vue"
_out="$(_run "${WORK}/excluded")"
case "$(_verdict "${_out}")" in
    *FAIL*) _ok "a bare exclusion fails" ;;
    *)      _bad "expected FAIL for a bare exclusion, got: $(_verdict "${_out}")" ;;
esac

echo "-- ARM 4: no dialog folders: NOT APPLICABLE --"
mkdir -p "${WORK}/nodialogs/src/views"
printf '<template><div /></template>\n' > "${WORK}/nodialogs/src/views/Home.vue"
_out="$(_run "${WORK}/nodialogs")"
case "$(_verdict "${_out}")" in
    *"NOT APPLICABLE"*) _ok "a repository without src/dialogs/ or src/modals/ is not applicable" ;;
    *)                  _bad "expected NOT APPLICABLE, got: $(_verdict "${_out}")" ;;
esac

if [ "${_fail_n}" -gt 0 ]; then
    echo "gate-125 dialog-shell: ${_fail_n} assertion(s) failed"
    exit 1
fi
echo "gate-125 dialog-shell: all assertions passed"
