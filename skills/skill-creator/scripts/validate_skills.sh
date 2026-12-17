#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
# role: tool
#
# .claude/skills/skill-creator/scripts/validate_skills.sh — validate SKILL.md
# frontmatter and step numbering.
#
# Thin wrapper over quick_validate.py (frontmatter) and check_step_numbering.py
# (Step N headings 1..N in execution order; every "Step N" reference in the
# skill folder names a real heading). Validates either an explicit list of skill
# directories, the whole .claude corpus (--all), or — with --changed-since <ref> —
# only the skills touched in the current branch versus <ref>. A skill counts as
# touched when ANY file under .claude/skills/<name>/ changed, not just SKILL.md:
# a reference doc can break a step reference on its own.
# The --changed-since mode is diff-scoped per ADR-020, so pre-existing debt in
# untouched skills never blocks an unrelated PR; only skills added or modified
# in the PR must validate. Step-numbering debt that pre-dates the rule is
# listed in step-numbering-debt.txt and reported as WARN until worked off.
# Used by the skill-schema CI gate and runnable locally before pushing.
#
# Vendor skills (vendor/skills/**) are out of scope: they are third-party and carry
# their own frontmatter conventions. This gate covers only Hydra-owned .claude skills.
#
# Writes: read-only (prints a report to stdout/stderr)
# Idempotent: yes (read-only)
# Requires: python3, quick_validate.py alongside this script; git only for --changed-since
#
# Usage:
#   ./validate_skills.sh --changed-since origin/development     # diff-scoped (CI mode)
#   ./validate_skills.sh --all                                  # whole .claude corpus
#   ./validate_skills.sh .claude/skills/hydra-gate-spdx         # explicit skill dirs
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
readonly VALIDATOR="${SCRIPT_DIR}/quick_validate.py"
readonly STEP_CHECK="${SCRIPT_DIR}/check_step_numbering.py"
# This script lives at .claude/skills/skill-creator/scripts/ — repo root is four up.
REPO_ROOT="$(cd "${SCRIPT_DIR}/../../../.." && pwd)"
readonly REPO_ROOT
readonly SKILLS_ROOT='.claude/skills'

usage() {
  sed -n '/^# Usage:/,/^set -euo/p' "${BASH_SOURCE[0]}" | sed '$d;s/^# \{0,1\}//'
}

# Print the SKILL.md path (relative to repo root) of every skill with ANY changed
# file versus <base>, one per line. Three-dot diff = changes on this branch since
# it forked from <base>. A skill whose SKILL.md was deleted in the PR is dropped
# (nothing left to validate).
collect_changed() {
  local base="$1"
  git -C "${REPO_ROOT}" diff --name-only --diff-filter=ACMR "${base}...HEAD" -- "${SKILLS_ROOT}" \
    | sed -nE "s#^(${SKILLS_ROOT}/[^/]+)/.*#\1/SKILL.md#p" \
    | sort -u \
    | while IFS= read -r p; do [[ -f "${REPO_ROOT}/${p}" ]] && echo "${p}"; done || true
}

# Print every SKILL.md path under the .claude corpus, one per line.
collect_all() {
  find "${REPO_ROOT}/${SKILLS_ROOT}" -name SKILL.md
}

main() {
  local -a skill_md_paths=()

  case "${1:-}" in
    -h|--help)
      usage
      return 0
      ;;
    --changed-since)
      local base="${2:-}"
      if [[ -z "${base}" ]]; then
        echo "error: --changed-since requires a base ref" >&2
        return 2
      fi
      mapfile -t skill_md_paths < <(collect_changed "${base}")
      ;;
    --all)
      mapfile -t skill_md_paths < <(collect_all)
      ;;
    '')
      echo "error: no mode or skill directory given" >&2
      usage >&2
      return 2
      ;;
    *)
      # Explicit args: each is a skill dir or a SKILL.md path.
      local arg
      for arg in "$@"; do
        if [[ "${arg}" == */SKILL.md ]]; then
          skill_md_paths+=("${arg}")
        else
          skill_md_paths+=("${arg%/}/SKILL.md")
        fi
      done
      ;;
  esac

  if [[ "${#skill_md_paths[@]}" -eq 0 ]]; then
    echo "No SKILL.md in scope — nothing to validate."
    return 0
  fi

  local failures=0 checked=0 skill_md skill_dir message
  for skill_md in "${skill_md_paths[@]}"; do
    skill_dir="$(dirname "${skill_md}")"
    checked=$((checked + 1))
    if message="$(python3 "${VALIDATOR}" "${skill_dir}" 2>&1)"; then
      echo "  ok    ${skill_dir} (frontmatter)"
    else
      failures=$((failures + 1))
      echo "  FAIL  ${skill_dir}: ${message}" >&2
    fi
    # Step numbering: prints its own ok/WARN/FAIL line; exit 1 only on FAIL.
    if ! python3 "${STEP_CHECK}" "${skill_dir}"; then
      failures=$((failures + 1))
    fi
  done

  echo "Checked ${checked} skill(s); ${failures} failed."
  if [[ "${failures}" -gt 0 ]]; then
    return 1
  fi
  return 0
}

main "$@"
