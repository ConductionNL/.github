#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
#
# detect_stack.sh - name the stack of the checkout in the current directory.
#
# Sourced by run-hydra-gates.sh; also runnable: `detect_stack.sh [dir]`.
#
#   nextcloud-app       appinfo/info.xml exists
#   openproject-plugin  a root *.gemspec exists, a file under lib/ includes
#                       OpenProject::Plugins::ActsAsOpEngine, and there is no
#                       appinfo/info.xml
#   other               anything else
#
# HYDRA_STACK forces a value. An unknown value is refused (exit 2), because a run
# whose stack nobody can name is not evidence about anything.

hydra_detect_stack() {
    local _forced="${HYDRA_STACK:-}"
    if [ -n "${_forced}" ]; then
        case "${_forced}" in
            nextcloud-app|openproject-plugin|other) printf '%s\n' "${_forced}"; return 0 ;;
            *) echo "hydra-gates: HYDRA_STACK='${_forced}' is not one of nextcloud-app|openproject-plugin|other" >&2; return 2 ;;
        esac
    fi

    if [ -f appinfo/info.xml ]; then
        printf 'nextcloud-app\n'
        return 0
    fi

    if compgen -G '*.gemspec' > /dev/null 2>&1 \
        && [ -d lib ] \
        && grep -rqs 'OpenProject::Plugins::ActsAsOpEngine' lib 2>/dev/null; then
        printf 'openproject-plugin\n'
        return 0
    fi

    printf 'other\n'
}

if [ "${BASH_SOURCE[0]:-$0}" = "$0" ]; then
    [ -n "${1:-}" ] && cd "$1" || true
    hydra_detect_stack
fi
