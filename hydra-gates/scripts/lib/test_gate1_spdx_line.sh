#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_gate1_spdx_line.sh — gate-1 checks BOTH header forms ADR-140 requires.
#
# ADR-140 Decision 2: every PHP file carries the `// SPDX-License-Identifier:`
# line directly after `<?php` AND the `@license` / `@copyright` PHPDoc tags.
# The PHPDoc check stays HARD; the SPDX line starts as a WARNING, blocking only
# with HYDRA_GATE_SPDX_LINE_BLOCKING=1.
#
#   ARM 1  both forms present              -> PASS, census line printed
#   ARM 2  PHPDoc tags, no SPDX line       -> WARNING, file named in the log
#   ARM 3  SPDX only inside the docblock   -> WARNING (not the line ADR-140 asks for)
#   ARM 4  SPDX line after declare()       -> WARNING (not directly after <?php)
#   ARM 5  ARM 2 with the blocking switch  -> FAIL
#   ARM 6  no @license tag, SPDX line set  -> FAIL (the PHPDoc check stays HARD)
#   ARM 7  `<?php // SPDX-...` on one line, and blank lines before it -> PASS
#
# Run: bash scripts/lib/test_gate1_spdx_line.sh   (exit 0 = green)

set -u

_here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
_scripts="$(cd "${_here}/.." && pwd)"
_runner="${HYDRA_GATES_RUNNER_UNDER_TEST:-${_scripts}/run-hydra-gates.sh}"

_failures=0
_ok()  { echo "  ok   — $1"; }
_bad() { echo "  FAIL — $1"; _failures=$((_failures + 1)); }

echo "test_gate1_spdx_line.sh"

_tmp="$(mktemp -d "${TMPDIR:-/tmp}/hydra-gate1-spdx.XXXXXX")"
trap 'rm -rf "${_tmp}"' EXIT

_docblock='/**
 * @copyright 2026 Conduction B.V.
 * @license   EUPL-1.2 https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12
 */'

# _app <name> <file body> — a one-file git repo with lib/Service/Thing.php.
_app() {
    local _d="${_tmp}/$1"
    mkdir -p "${_d}/lib/Service"
    printf '%s\n' "$2" > "${_d}/lib/Service/Thing.php"
    (
        cd "${_d}" || exit 1
        git init -q .
        git add -A
        git -c user.email=t@t -c user.name=t commit -qm init
    ) >/dev/null 2>&1
    printf '%s' "${_d}"
}

# _run <app dir> <out file> [env assignments...]
_run() {
    local _d="$1" _out="$2"; shift 2
    local _logs="${_d}.logs"
    mkdir -p "${_logs}"
    (
        cd "${_d}" || exit 1
        env HYDRA_GATE_LOG_DIR="${_logs}" "$@" bash "${_runner}" . > "${_out}" 2>&1
    )
}

_verdict() { grep -oE "^\[gate-1\] spdx-headers: (PASS|FAIL|WARNING|NOT APPLICABLE|SKIPPED)" "$1" | head -1 | sed 's/^[^:]*: //'; }

_expect() {  # <label> <out> <want>
    local _v; _v="$(_verdict "$2")"
    if [ "${_v}" = "$3" ]; then
        _ok "$1: gate-1 is ${_v}"
    else
        _bad "$1: gate-1 is '${_v}', expected $3"
    fi
}

_body_ok="<?php
// SPDX-License-Identifier: EUPL-1.2

${_docblock}

namespace OCA\\Fx\\Service;

class Thing {}"

_body_no_line="<?php

${_docblock}

namespace OCA\\Fx\\Service;

class Thing {}"

_body_in_docblock="<?php

/**
 * SPDX-License-Identifier: EUPL-1.2
 * @copyright 2026 Conduction B.V.
 * @license   EUPL-1.2
 */

namespace OCA\\Fx\\Service;

class Thing {}"

_body_after_declare="<?php
declare(strict_types=1);
// SPDX-License-Identifier: EUPL-1.2

${_docblock}

namespace OCA\\Fx\\Service;

class Thing {}"

_body_no_license="<?php
// SPDX-License-Identifier: EUPL-1.2

/**
 * @copyright 2026 Conduction B.V.
 */

namespace OCA\\Fx\\Service;

class Thing {}"

_body_same_line="<?php // SPDX-License-Identifier: EUPL-1.2

${_docblock}

class Thing {}"

echo "  -- ARM 1: both forms present"
_a="$(_app ok "${_body_ok}")"
_run "${_a}" "${_tmp}/1.txt"
_expect "ARM 1" "${_tmp}/1.txt" PASS
if grep -qE '^\[gate-1\] spdx-headers: inspected 1 PHP file\(s\): 0 missing @license, 0 missing @copyright, 0 missing the SPDX line' "${_tmp}/1.txt"; then
    _ok "ARM 1: the census line is printed on a PASS"
else
    _bad "ARM 1: no census line on the PASS run"
fi

echo "  -- ARM 2: PHPDoc tags, no SPDX line"
_a="$(_app noline "${_body_no_line}")"
_run "${_a}" "${_tmp}/2.txt"
_expect "ARM 2" "${_tmp}/2.txt" WARNING
if grep -q 'lib/Service/Thing.php' "${_a}.logs/hydra-gate-spdx-headers.log" 2>/dev/null; then
    _ok "ARM 2: the log names the file"
else
    _bad "ARM 2: the log does not name lib/Service/Thing.php"
fi

echo "  -- ARM 3: SPDX only inside the docblock"
_a="$(_app indoc "${_body_in_docblock}")"
_run "${_a}" "${_tmp}/3.txt"
_expect "ARM 3" "${_tmp}/3.txt" WARNING

echo "  -- ARM 4: SPDX line after declare()"
_a="$(_app declare "${_body_after_declare}")"
_run "${_a}" "${_tmp}/4.txt"
_expect "ARM 4" "${_tmp}/4.txt" WARNING

echo "  -- ARM 5: the blocking switch"
_a="${_tmp}/noline"
_run "${_a}" "${_tmp}/5.txt" HYDRA_GATE_SPDX_LINE_BLOCKING=1
_expect "ARM 5" "${_tmp}/5.txt" FAIL
_run "${_a}" "${_tmp}/5b.txt" HYDRA_GATE_SPDX_LINE_BLOCKING=0
_expect "ARM 5 (switch at 0)" "${_tmp}/5b.txt" WARNING

echo "  -- ARM 6: no @license, SPDX line present"
_a="$(_app nolicense "${_body_no_license}")"
_run "${_a}" "${_tmp}/6.txt"
_expect "ARM 6" "${_tmp}/6.txt" FAIL

echo "  -- ARM 7: SPDX on the <?php line"
_a="$(_app sameline "${_body_same_line}")"
_run "${_a}" "${_tmp}/7.txt"
_expect "ARM 7" "${_tmp}/7.txt" PASS

echo
if [ "${_failures}" -gt 0 ]; then
    echo "FAILED — ${_failures} assertion(s)"
    exit 1
fi
echo "ALL test_gate1_spdx_line assertions passed"
