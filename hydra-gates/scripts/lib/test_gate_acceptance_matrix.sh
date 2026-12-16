#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# test_gate_acceptance_matrix.sh — the never-green-over-nothing property,
# generalised from two gates to the whole declared inventory.
#
# WHY THIS EXISTS
# ---------------
# On 2026-08-11 a fleet sweep proved gate defects by hand, one planted true
# positive at a time, in ten repositories. Every defect it found was in a gate
# that had NO repo-shaped fixture. That is not a coincidence — it is the
# selection effect. The gates with fixtures were the gates that could not
# quietly stop working.
#
# THE ARGUMENT AGAINST RELYING ON THE UNIT TESTS
# ----------------------------------------------
# scripts/lib/ ships ~71 helper self-tests. They are worth having and they are
# not sufficient, and we know the exact size of the gap:
#
#   gate-7 has 86 unit tests. All 86 passed. The gate was still wrong.
#
# `_GUARD_HELPER_NAME_RE` demanded the auth token be the FINAL CamelCase
# segment, so hermiq's verb-object predicates — `canUserAccessAgent()`,
# `canUserModifyAgent()` — were not recognised as guards and all three of its
# gate-7 findings were false positives. The regex was self-consistent; the unit
# tests asserted the regex against strings the regex's author had thought of.
# What none of them could contain was a real repository that spells its
# predicates differently. Only a repo-shaped fixture driven through the REAL
# wrapper closes that.
#
# Three more from the same day, all invisible to a unit test by construction:
#   gate-61  a SCOPE bug. The checker is fine. `bin/hydra-gates` does not
#            forward `--base` on `--full`, so the gate is handed a base that
#            produces an empty diff and reports NOT APPLICABLE — 0 of 45
#            registrations inspected, fleet-wide, on every workflow_dispatch.
#   gate-4   its INPUT was hidden. `.gitignore` excluded composer.lock, so the
#            gate had never audited anything in any repository.
#   gate-19  returned its finding COUNT as an exit STATUS. A byte holds 255, so
#            256 findings would have exited 0 = PASS.
# A unit test over a checker function sees none of these: they live in the
# wrapper, the filesystem, and the process boundary.
#
# WHAT THIS SUITE ASSERTS
# -----------------------
# For every bundle under scripts/test-fixtures/gate-acceptance/:
#   planted/  every declared gate must FAIL **and its output must NAME the
#             planted subject**. A nonzero count is not enough: a gate that
#             fails for an unrelated reason, or that reports a bare number,
#             passed this suite for free before we required the name.
#   clean/    the SAME gates must PASS. Without this arm, "widen the checker
#             until everything trips it" is a passing repair.
#
# NOT APPLICABLE over a fixture built to trigger the gate is a FAILURE of the
# suite, never an excuse. That is the exact shape of the gate-61 defect.
#
# THE COVERAGE RATCHET
# --------------------
# A hand-maintained list of covered gates is the failure mode this package has
# already been bitten by twice (the four-named-suites CI list; the fixture dirs
# that never existed). So coverage is COMPUTED from the bundles, diffed against
# the runner's own declared inventory, and every uncovered gate must appear in
# UNCOVERED.md with a reason. The list can only shrink:
#   * a gate in UNCOVERED.md that now HAS a fixture   -> hard failure
#   * a declared gate with neither fixture nor entry  -> hard failure
# So a gate added to the runner cannot land silently untested, and a fixture
# added cannot leave a stale excuse behind.
#
# Run: bash scripts/lib/test_gate_acceptance_matrix.sh
set -uo pipefail

PKG_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/../.." && pwd)"
RUNNER="${PKG_ROOT}/scripts/run-hydra-gates.sh"
BUNDLES="${PKG_ROOT}/scripts/test-fixtures/gate-acceptance"
UNCOVERED_FILE="${BUNDLES}/UNCOVERED.md"
# Gates fixtured by a dedicated suite outside gate-acceptance/ (gates-23-33,
# scope-matrix, e2e-credibility). Counted as COVERED. Without this the ratchet
# reports eleven genuinely-tested gates as untested, and a ratchet that cries
# wolf is a ratchet somebody switches off.
ELSEWHERE_FILE="${BUNDLES}/COVERED-ELSEWHERE.md"

_fail_n=0
_pass_n=0
_ok()  { _pass_n=$((_pass_n + 1)); printf 'PASS — %s\n' "$1"; }
_bad() { _fail_n=$((_fail_n + 1)); printf 'FAIL — %s\n' "$1"; }

# ---------------------------------------------------------------------------
# The declared inventory, read from the runner ITSELF — the same source the
# COVERAGE line counts against. Hardcoding 64 here would rot the moment a gate
# is added, and rot silently, which is the whole disease.
# ---------------------------------------------------------------------------
mapfile -t DECLARED < <(
    grep -oE '_(pass|fail|skip|na) [0-9]+ "[^"]+"' "${RUNNER}" 2>/dev/null \
        | sed -E 's/_[a-z]+ ([0-9]+) "([^"]+)"/\1 \2/' \
        | sort -n -u -k1,1
)
if [ "${#DECLARED[@]}" -lt 40 ]; then
    echo "FAIL — read only ${#DECLARED[@]} declared gates out of ${RUNNER}."
    echo "       The inventory grep no longer matches the runner's shape. Refusing"
    echo "       to report coverage against an inventory we could not read: an"
    echo "       inventory of 0 would make this suite trivially complete."
    exit 1
fi
echo "== runner declares ${#DECLARED[@]} gates =="

# ---------------------------------------------------------------------------
# Run helper. Mirrors test_gates_23_33_never_green_over_nothing.sh.
# ---------------------------------------------------------------------------
_OUT=""
_LOGDIR=""
# Every bundle arm is a read-only fixture and an independent runner process, so
# _prefetch runs them all up front, HYDRA_ACCEPT_JOBS at a time (default: the
# CPU count; 1 runs nothing up front). _run then reads the stored output
# instead of starting the runner again; grading is unchanged and in order.
_PREFETCH=""
_prefetch_one() {  # <fixture-dir> <key>
    mkdir -p "${_PREFETCH}/$2.logs"
    HYDRA_GATE_LOG_DIR="${_PREFETCH}/$2.logs" \
        HYDRA_OR_GATE_BLOCK_AFTER_EPOCH=0 \
        bash "${RUNNER}" "$1" > "${_PREFETCH}/$2.out" 2>&1 || true
}
_prefetch() {  # <fixture-dir>...
    local _jobs="${HYDRA_ACCEPT_JOBS:-$(nproc 2>/dev/null || echo 1)}" _d _n=0
    [ "${_jobs}" -gt 1 ] 2>/dev/null || return 0
    _PREFETCH="$(mktemp -d "${TMPDIR:-/tmp}/hydra-accept-pre.XXXXXXXX")"
    for _d in "$@"; do
        _prefetch_one "${_d}" "$(_key "${_d}")" &
        _n=$((_n + 1))
        if [ "${_n}" -ge "${_jobs}" ]; then
            wait -n
            _n=$((_n - 1))
        fi
    done
    wait
}
_key() { printf '%s' "${1#"${BUNDLES}/"}" | tr '/' '_'; }

_run() {  # <fixture-dir> [runner args...]
    local _dir="$1"; shift
    local _k
    _k="$(_key "${_dir}")"
    if [ -n "${_PREFETCH}" ] && [ "$#" -eq 0 ] && [ -f "${_PREFETCH}/${_k}.out" ]; then
        _LOGDIR="${_PREFETCH}/${_k}.logs"
        _OUT="$(cat "${_PREFETCH}/${_k}.out")"
    else
        _LOGDIR="$(mktemp -d "${TMPDIR:-/tmp}/hydra-accept.XXXXXXXX")"
        _OUT="$(HYDRA_GATE_LOG_DIR="${_LOGDIR}" \
            HYDRA_OR_GATE_BLOCK_AFTER_EPOCH=0 \
            bash "${RUNNER}" "$@" "${_dir}" 2>&1 || true)"
    fi
    # An abort before the summary leaves per-gate PASS lines on stdout and
    # reads exactly like a clean run. Refuse to grade a run that did not finish.
    if ! grep -q '^\[hydra-gates\] COVERAGE:' < <(printf '%s' "${_OUT}"); then
        _bad "run in ${_dir} ABORTED before the summary — the verdicts above it are not a result"
        printf '%s\n' "${_OUT}" | tail -20 | sed 's/^/       /'
        return 1
    fi
    return 0
}

_verdict() {  # <gate-n> -> that gate's verdict line
    # MATCH THE VERDICT BY ITS SHAPE (.github#401). This filtered NOTHING, so
    # any advisory a gate printed before its verdict was returned INSTEAD of
    # the verdict — and `_grade` then reports "gate-N emitted NO verdict line
    # at all", which is a gate defect that does not exist. gate-48 is the
    # measured case. Kept in step with `gf_verdict` in gate_fixture_support.sh;
    # the denylist is the fallback so an unrecognised verdict word degrades to
    # today's behaviour rather than to a false silence.
    local _v
    # WARNING joined the set with .github#477 (gate-19 demoted to advisory). It
    # is a REAL verdict — the gate ran and found something — so a fixture may
    # legitimately expect it, and omitting it here would make a demoted gate
    # read as "emitted NO verdict line at all".
    _v=$(printf '%s' "${_OUT}" | grep -E "^\[gate-$1\] [^:]+: (PASS|FAIL|WARNING|NOT APPLICABLE|SKIPPED)\b" | head -1)
    if [ -n "${_v}" ]; then
        printf '%s' "${_v}"
        return 0
    fi
    printf '%s' "${_OUT}" | grep -E "^\[gate-$1\] " | grep -vE "^\[gate-[0-9]+\] (NOTE|WARN|INFO):" | head -1
}

# _verdict_lines <gate-n> -> EVERY verdict-shaped line that gate printed
_verdict_lines() {
    printf '%s' "${_OUT}" \
        | grep -E "^\[gate-$1\] [^:]+: (PASS|FAIL|WARNING|NOT APPLICABLE|SKIPPED)\b"
}

# ---------------------------------------------------------------------------
# ONE VERDICT LINE PER GATE (.github#729).
#
# `_verdict` above takes `head -1`, and so does `gf_verdict` in
# gate_fixture_support.sh, and so does every reader following this package's
# own instruction: read the exit code, then the named FAIL lines. A gate that
# prints two verdict-shaped lines breaks all three at once, and it broke them
# in the direction that manufactures failures — gate-112's helper printed
# `FAIL` while the runner, 45 lines later, printed `WARNING` for the same
# gate, because the WORD is chosen in the helper and the blocking DECISION is
# made in the runner. Two readers counted a failure that had not happened.
#
# The runner already states this contract in `_fail`'s own comment — "the
# contract of this runner's stdout is ONE `[gate-N] name: VERDICT` line per
# gate" — and nothing enforced it. This does.
#
# ⚠️ THIS RUNS OVER EVERY GATE THAT EMITTED, not only the rows a bundle
# declares, and the difference is not academic. The third instance of this
# defect — gate-104, which printed a verdict-shaped `NOT APPLICABLE` note and
# then `PASS` — appears in five bundles and is a declared row in NONE of them.
# Scoped to expect.conf rows this check would have reported it zero times.
#
# Measured over all bundles and both arms when it was added: gates 112, 113
# and 104, and nothing else.
# ---------------------------------------------------------------------------
_assert_one_verdict_per_gate() {  # <bundle> <arm>
    local _bundle="$1" _arm="$2" _g _n _seen=0
    while read -r _g; do
        [ -n "${_g}" ] || continue
        _n="$(_verdict_lines "${_g}" | grep -c . || true)"
        _seen=$((_seen + 1))
        if [ "${_n:-0}" -gt 1 ]; then
            _bad "[${_bundle}/${_arm}] gate-${_g} printed ${_n} verdict lines for ONE gate — every parser here, and every reader, takes the first. Lines: $(_verdict_lines "${_g}" | tr '\n' '|')"
        fi
    done < <(printf '%s' "${_OUT}" \
        | grep -oE "^\[gate-[0-9]+\] [^:]+: (PASS|FAIL|WARNING|NOT APPLICABLE|SKIPPED)\b" \
        | grep -oE '[0-9]+' | sort -un)
    if [ "${_seen}" -eq 0 ]; then
        # NEVER GREEN OVER NOTHING, applied to this check itself: a run whose
        # verdict lines this extraction cannot read would report "no gate
        # printed twice" for free.
        _bad "[${_bundle}/${_arm}] read ZERO verdict lines out of a run that reached its summary — the extraction no longer matches the runner's shape, so the one-verdict-per-gate check passed vacuously"
    fi
}

# _grade <gate-n> <wanted-status> <arm> <bundle>
# wanted-status is FAIL / PASS / WARNING / NOT APPLICABLE / SKIPPED
_grade() {
    local _g="$1" _want="$2" _arm="$3" _bundle="$4" _line
    _line="$(_verdict "${_g}")"
    if [ -z "${_line}" ]; then
        _bad "[${_bundle}/${_arm}] gate-${_g} emitted NO verdict line at all — a gate that says nothing is not a pass"
        return 1
    fi
    # A gate that reports NOT APPLICABLE over a fixture authored to trigger it
    # is the gate-61 defect. Name it as such rather than as a generic mismatch.
    if { [ "${_want}" = "FAIL" ] || [ "${_want}" = "WARNING" ]; } \
        && grep -q 'NOT APPLICABLE' < <(printf '%s' "${_line}"); then
        _bad "[${_bundle}/${_arm}] gate-${_g} reported NOT APPLICABLE over a fixture built to TRIGGER it — this is the gate-61 shape (a gate with nothing in scope prints the same word as a gate that looked and found nothing). Line: ${_line}"
        return 1
    fi
    case "${_line}" in
        *"${_want}"*) _ok "[${_bundle}/${_arm}] gate-${_g} ${_want} — ${_line:0:100}"; return 0 ;;
        *) _bad "[${_bundle}/${_arm}] gate-${_g} wanted '${_want}', got: ${_line}"; return 1 ;;
    esac
}

# _names <gate-n> <log-basename> <subject> <bundle>
# THE LOAD-BEARING ASSERTION: the finding must name the planted subject.
_names() {
    local _g="$1" _log="$2" _subject="$3" _bundle="$4"
    # "-" means: the subject is stated on stdout rather than in a side log.
    if [ "${_log}" = "-" ]; then
        if grep -qF -- "${_subject}" < <(printf '%s' "${_OUT}"); then
            _ok "[${_bundle}/planted] gate-${_g} NAMES '${_subject}' on stdout"
        else
            _bad "[${_bundle}/planted] gate-${_g} failed but never NAMED '${_subject}' on stdout — a bare count is not a finding"
        fi
        return
    fi
    local _f="${_LOGDIR}/${_log}"
    if [ ! -f "${_f}" ]; then
        _bad "[${_bundle}/planted] gate-${_g} wrote no ${_log} — it failed without recording WHAT failed"
        return
    fi
    if grep -qF -- "${_subject}" "${_f}"; then
        _ok "[${_bundle}/planted] gate-${_g} NAMES '${_subject}' in ${_log}"
    else
        _bad "[${_bundle}/planted] gate-${_g} failed but '${_subject}' is not in ${_log} — it failed for some OTHER reason, so this fixture proves nothing. Log head: $(head -3 "${_f}" | tr '\n' ' ')"
    fi
}

# ---------------------------------------------------------------------------
# Discover bundles. Discovery, not a list — see the header.
# ---------------------------------------------------------------------------
if [ ! -d "${BUNDLES}" ]; then
    echo "FAIL — ${BUNDLES} does not exist. Every assertion below would be"
    echo "       vacuous, which is precisely the defect this suite exists to catch."
    exit 1
fi

mapfile -t BUNDLE_DIRS < <(find "${BUNDLES}" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort)
if [ "${#BUNDLE_DIRS[@]}" -eq 0 ]; then
    echo "FAIL — discovered ZERO fixture bundles. An empty run is not a green run."
    exit 1
fi
echo "== discovered ${#BUNDLE_DIRS[@]} fixture bundle(s) =="
echo

_ARMS=()
for _bundle in "${BUNDLE_DIRS[@]}"; do
    for _arm in planted clean; do
        [ -d "${BUNDLES}/${_bundle}/${_arm}" ] && _ARMS+=("${BUNDLES}/${_bundle}/${_arm}")
    done
done
_prefetch "${_ARMS[@]}"

COVERED=()

for _bundle in "${BUNDLE_DIRS[@]}"; do
    _bdir="${BUNDLES}/${_bundle}"
    _expect="${_bdir}/expect.conf"
    if [ ! -f "${_expect}" ]; then
        _bad "bundle '${_bundle}' has no expect.conf — a fixture nothing asserts against is not coverage"
        continue
    fi
    if [ ! -d "${_bdir}/planted" ] || [ ! -d "${_bdir}/clean" ]; then
        _bad "bundle '${_bundle}' is missing planted/ or clean/ — one arm alone cannot fail in both directions"
        continue
    fi

    # expect.conf lines: gate <n> <log-basename|-> <planted-verdict> <clean-verdict> <subject...>
    mapfile -t _rows < <(grep -E '^gate[[:space:]]' "${_expect}" || true)
    if [ "${#_rows[@]}" -eq 0 ]; then
        _bad "bundle '${_bundle}' expect.conf declares no gate rows"
        continue
    fi

    echo "== ${_bundle}: planted/ — every declared gate must FAIL (or WARNING, if advisory) and NAME its subject =="
    if _run "${_bdir}/planted"; then
        _assert_one_verdict_per_gate "${_bundle}" planted
        for _row in "${_rows[@]}"; do
            read -r _kw _g _log _pv _cv _subject <<< "${_row}"
            COVERED+=("${_g}")
            if _grade "${_g}" "${_pv}" planted "${_bundle}"; then
                # WARNING IS A FINDING, SO IT MUST NAME ITS SUBJECT TOO.
                #
                # This read `[ "${_pv}" = "FAIL" ]`. An advisory gate — gate-19
                # since #477, gates 112 and 113 since #712 — reports WARNING
                # over a planted defect, so the moment its row was written
                # honestly the load-bearing assertion of this whole suite
                # stopped running for it, silently, leaving a bundle that only
                # checked the verdict word. A gate may be demoted; the
                # requirement that it NAME what it found is not part of the
                # demotion.
                case "${_pv}" in
                    FAIL|WARNING) _names "${_g}" "${_log}" "${_subject}" "${_bundle}" ;;
                esac
            fi
        done
    fi

    echo "== ${_bundle}: clean/ — the SAME gates must not fire (no widening) =="
    if _run "${_bdir}/clean"; then
        _assert_one_verdict_per_gate "${_bundle}" clean
        for _row in "${_rows[@]}"; do
            read -r _kw _g _log _pv _cv _subject <<< "${_row}"
            _grade "${_g}" "${_cv}" clean "${_bundle}"
        done
    fi
    echo
done

# ---------------------------------------------------------------------------
# The coverage ratchet.
# ---------------------------------------------------------------------------
echo "== coverage ratchet =="

# Fold in the gates covered by dedicated sibling suites.
_elsewhere=()
if [ -f "${ELSEWHERE_FILE}" ]; then
    while read -r _n; do
        [ -n "${_n}" ] && _elsewhere+=("${_n}") && COVERED+=("${_n}")
    done < <(grep -oE '^\| *gate-[0-9]+' "${ELSEWHERE_FILE}" 2>/dev/null | grep -oE '[0-9]+' || true)
    echo "   counted ${#_elsewhere[@]} gate(s) as covered by a sibling suite (COVERED-ELSEWHERE.md)"

    # -----------------------------------------------------------------------
    # DOES THE CREDITED SUITE STILL EXIST?
    #
    # COVERED-ELSEWHERE.md credits coverage by gate NUMBER, and the suite that
    # supposedly provides it is named in PROSE. Nothing resolved that name to a
    # file until 2026-08-12. A row whose suite has been renamed or deleted is a
    # claim the ratchet counts as COVERAGE and cannot see is false — and it is
    # counted toward "58 of 65 gates fixtured", the headline this whole suite
    # exists to make honest.
    #
    # All 19 suites named there resolved on the day this check was added, so it
    # pins a true state rather than reporting a backlog. That is the cheapest
    # moment to pin a registry, and this package has now been bitten three times
    # by the same shape: UNCOVERED.md, COVERED-ELSEWHERE.md and the findings
    # files EACH disagreed with the code on 2026-08-12, all understating
    # coverage, none cross-checked against it. 36 of 43 UNCOVERED rows were
    # wrong. A registry nothing resolves is a registry that rots silently.
    # -----------------------------------------------------------------------
    # Scoped to TABLE ROWS, because the table is where the credit is granted —
    # the intro prose names this driver itself, which is not a credited suite,
    # and counting it would overstate the number this check reports. Measured:
    # 21 over the whole file, 20 over the rows.
    # The names are written in backticks, but the pattern does NOT anchor on
    # them: a backtick inside a single-quoted string reads to ShellCheck as a
    # command substitution (SC2016), and some rows carry a `scripts/lib/` prefix
    # inside the backticks, which a backtick-anchored pattern would miss.
    mapfile -t _elsewhere_suites < <(
        grep -E '^\|' "${ELSEWHERE_FILE}" 2>/dev/null \
            | grep -oE 'test_[A-Za-z0-9_]+\.sh' | sort -u
    )
    if [ "${#_elsewhere_suites[@]}" -lt 10 ]; then
        # NEVER GREEN OVER NOTHING, applied to this check itself: a name
        # extraction that matches zero rows would report "every suite resolves"
        # and be trivially true. That is the exact defect the check exists to
        # catch, one layer up.
        _bad "read only ${#_elsewhere_suites[@]} suite name(s) out of COVERED-ELSEWHERE.md — the extraction no longer matches that file's shape. Refusing to report that every credited suite resolves, because a check over zero names passes for free."
    else
        _missing_suites=0
        for _suite in "${_elsewhere_suites[@]}"; do
            if [ ! -f "${PKG_ROOT}/scripts/lib/${_suite}" ]; then
                _bad "COVERED-ELSEWHERE.md credits '${_suite}', which does not exist at scripts/lib/${_suite}. The gate rows citing it are counted as COVERED by the ratchet, so that is coverage credited to nothing."
                _missing_suites=$((_missing_suites + 1))
            fi
        done
        [ "${_missing_suites}" -eq 0 ] && _ok "all ${#_elsewhere_suites[@]} suite(s) named in COVERED-ELSEWHERE.md resolve to a file under scripts/lib/"
    fi
else
    _bad "no COVERED-ELSEWHERE.md at ${ELSEWHERE_FILE} — gates fixtured by the sibling suites would be miscounted as untested"
fi

mapfile -t COVERED_U < <(printf '%s\n' "${COVERED[@]}" | sort -n -u)

if [ ! -f "${UNCOVERED_FILE}" ]; then
    _bad "no UNCOVERED.md at ${UNCOVERED_FILE} — without it, an uncovered gate is indistinguishable from a covered one"
else
    _uncovered_declared=()
    while read -r _line; do
        _uncovered_declared+=("${_line}")
    done < <(grep -oE '^\| *gate-[0-9]+' "${UNCOVERED_FILE}" 2>/dev/null | grep -oE '[0-9]+' || true)

    _is_covered() { local n="$1" c; for c in "${COVERED_U[@]}"; do [ "$c" = "$n" ] && return 0; done; return 1; }
    _is_listed()  { local n="$1" c; for c in "${_uncovered_declared[@]}"; do [ "$c" = "$n" ] && return 0; done; return 1; }

    _rot=0
    # (a) a gate listed as uncovered that now HAS a fixture -> un-list it.
    for _n in "${_uncovered_declared[@]}"; do
        if _is_covered "${_n}"; then
            _bad "gate-${_n} is listed in UNCOVERED.md but now HAS planted/clean coverage. Delete its row so CI enforces it from here on — the list may only shrink."
            _rot=$((_rot + 1))
        fi
    done
    # (b) a declared gate with neither a fixture nor a reasoned entry.
    for _entry in "${DECLARED[@]}"; do
        _n="${_entry%% *}"; _nm="${_entry#* }"
        if ! _is_covered "${_n}" && ! _is_listed "${_n}"; then
            _bad "gate-${_n} (${_nm}) is DECLARED by the runner but has neither a planted/clean fixture nor a reasoned row in UNCOVERED.md. A gate can be added to the runner and never tested; this is that moment."
            _rot=$((_rot + 1))
        fi
    done
    [ "${_rot}" -eq 0 ] && _ok "coverage ratchet intact — every declared gate is either fixtured or listed with a reason"
fi

echo
echo "== coverage =="
echo "   declared gates:      ${#DECLARED[@]}"
echo "   with planted/clean:  ${#COVERED_U[@]}"
echo "   covered gate ids:    ${COVERED_U[*]}"

echo
echo "== summary =="
echo "   passed: ${_pass_n}"
echo "   failed: ${_fail_n}"
[ "${_fail_n}" -eq 0 ] || exit 1
[ "${_pass_n}" -gt 0 ] || { echo "FAIL — zero assertions ran; an empty suite is not a green one."; exit 1; }
echo
echo "ALL gate acceptance controls PASSED (${#COVERED_U[@]} of ${#DECLARED[@]} gates fixtured)"
exit 0
