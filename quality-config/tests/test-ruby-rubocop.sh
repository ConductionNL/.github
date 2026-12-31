#!/usr/bin/env bash
# SPDX-License-Identifier: EUPL-1.2
# SPDX-FileCopyrightText: 2026 Conduction B.V. <info@conduction.nl>
#
# The shared Ruby RuboCop configuration reports a planted file and passes a clean one.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
config="$here/../ruby/rubocop.yml"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
fail=0

run_arm() {
	local arm="$1"
	cp -R "$here/fixtures/ruby/$arm" "$work/$arm"
	printf 'inherit_from:\n  - %s\n  - .rubocop_todo.yml\n' "$config" > "$work/$arm/.rubocop.yml"
	: > "$work/$arm/.rubocop_todo.yml"
	(cd "$work/$arm" && rubocop --format emacs 2>&1)
}

planted="$(run_arm planted)"
clean="$(run_arm clean)"

for cop in Rails/Output Style/FrozenStringLiteralComment; do
	if ! grep -q "$cop" <<<"$planted"; then
		echo "FAIL: the planted arm was not reported by $cop"
		fail=1
	fi
done
if grep -qE ': [CWEF]: ' <<<"$clean"; then
	echo "FAIL: the clean arm was reported:"
	echo "$clean"
	fail=1
fi

[ "$fail" = 0 ] && echo "ok: planted arm reported by both cops, clean arm passes"
exit "$fail"
