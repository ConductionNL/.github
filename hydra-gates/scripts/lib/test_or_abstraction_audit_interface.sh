#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_or_abstraction_audit_interface.sh — gate 23 rule 2 (consume-or-audit-
# trail-fleet-wide) does not count an interface, which holds no code.
#
# The rule matches *AuditTrail*.php by name and clears a file whose code lines
# call OpenRegister's AuditTrailMapper. An interface can do neither: it only
# declares the methods its class implements, and the rule judges that class.
# Measured on dossiq main 2026-12-19, where TenantAuditTrailServiceInterface
# was counted beside an implementation the gate printed as compliant.
#
# Every silence below is paired with a firing case, so a gate that stopped
# reading files altogether would fail this suite rather than pass it.

set -uo pipefail

LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
GATE="${LIB_DIR}/../lint-or-abstraction-anti-patterns.sh"

if [ ! -f "${GATE}" ]; then
    echo "FAIL — gate script not found at ${GATE}; this suite cannot assert anything."
    exit 1
fi

FAILS=0
WORK="$(mktemp -d)"
trap 'rm -rf "${WORK}"' EXIT

mkdir -p "${WORK}/lib/Service" "${WORK}/lib/Kernel/Contracts" "${WORK}/appinfo"
printf '<?xml version="1.0"?>\n<info>\n  <id>fixtureapp</id>\n</info>\n' > "${WORK}/appinfo/info.xml"

run_gate() (
    cd "${WORK}" && HYDRA_OR_GATE_BLOCK_AFTER_EPOCH=0 bash "${GATE}" >"${WORK}/.out" 2>&1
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

assert_out() { # <grep-pattern> <label>
    if grep -qF -- "$1" "${WORK}/.out"; then
        echo "PASS — $2"
    else
        echo "FAIL — $2 (output lacks: $1)"
        sed 's/^/        /' "${WORK}/.out"
        FAILS=$((FAILS + 1))
    fi
}

reset_tree() { rm -f "${WORK}"/lib/Service/*.php "${WORK}"/lib/Kernel/Contracts/*.php 2>/dev/null || true; }

reset_tree
assert_rc 0 "control: empty tree is clean"

reset_tree
cat > "${WORK}/lib/Kernel/Contracts/CaseAuditTrailServiceInterface.php" <<'PHPEOF'
<?php
namespace OCA\Fixture\Kernel\Contracts;

/**
 * Contract of CaseAuditTrailService. A class keeps the trail; this declares it.
 */
interface CaseAuditTrailServiceInterface {
    public function emit(array $payload): array;
}
PHPEOF
assert_rc 0 "silent: an interface named *AuditTrail* holds no code"
assert_out "an interface, which holds no code" "printed: the interface is named as not counted, not dropped"

reset_tree
cat > "${WORK}/lib/Service/CaseAuditTrailService.php" <<'PHPEOF'
<?php
namespace OCA\Fixture\Service;

class CaseAuditTrailService implements CaseAuditTrailServiceInterface {
    private array $rows = [];
    public function emit(array $payload): array {
        $this->rows[] = $payload;
        return $payload;
    }
}
PHPEOF
assert_rc 1 "fires: a class that implements an *AuditTrail* interface and keeps its own trail"

reset_tree
cat > "${WORK}/lib/Service/MixedAuditTrail.php" <<'PHPEOF'
<?php
namespace OCA\Fixture\Service;

interface MixedAuditTrailInterface {
    public function emit(array $payload): array;
}

final class MixedAuditTrail implements MixedAuditTrailInterface {
    public function emit(array $payload): array {
        return $payload;
    }
}
PHPEOF
assert_rc 1 "fires: a file that declares an interface AND a class is not interface-only"

reset_tree
cat > "${WORK}/lib/Service/DocAuditTrail.php" <<'PHPEOF'
<?php
namespace OCA\Fixture\Service;

/**
 * Not an
 * interface Pretend {}
 * but a class.
 */
class DocAuditTrail {
    public function emit(array $payload): array {
        return $payload;
    }
}
PHPEOF
assert_rc 1 "fires: 'interface' inside a docblock does not make a class interface-only"

echo ""
if [ "${FAILS}" -eq 0 ]; then
    echo "test_or_abstraction_audit_interface: all assertions passed."
    exit 0
fi
echo "test_or_abstraction_audit_interface: ${FAILS} assertion(s) FAILED."
exit 1
