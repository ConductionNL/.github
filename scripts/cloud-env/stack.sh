#!/bin/bash
# A running Nextcloud with OpenRegister in the cloud sandbox (ConductionNL/.github#1215).
# Run by setup.sh at session start, and safe to run again by hand: every step is idempotent.
#   - installs /opt/nextcloud-35 on SQLite, admin password random and kept in /opt/stack/admin-pass (mode 600)
#   - enables OpenRegister: the session's own checkout when it is built (vendor/ and js/), else the newest unstable
#     release, built from openregister main on every push; a cached instance is upgraded to it on every run
#   - writes /opt/stack/enable-app.sh <app> (link an app checkout and enable it), /opt/stack/serve.sh (php -S on :8080)
#     and /opt/stack/occ.sh (occ as the web user's owner)
#   - writes /opt/stack/signed-in.sh and /opt/stack/shot.sh: signed-in browser sessions and screenshots (.github#1231)
#   - writes /opt/stack/stub-antivirus.sh: opt-in stub malware scanner, so uploads can be stored (.github#1352)
# Never stops the session: every failure is a warning on stdout.
# A copy of /opt/nextcloud-35 (cp -a) is now an installed instance; for a clean tree remove config/config.php,
# config/stack.config.php and data/ from the copy.

NC=${NC_ROOT:-/opt/nextcloud-35}
ST=${STACK_DIR:-/opt/stack}
PORT=${STACK_PORT:-8080}
warn() { echo "stack: $*"; }

[ -f "$NC/occ" ] || { warn "no Nextcloud at $NC, skipped"; exit 0; }
mkdir -p "$ST" "$NC/custom_apps"

# Helpers first, so a worker can use them even when a later step failed.
cat > "$ST/occ.sh" <<OCC
#!/bin/sh
exec php -d memory_limit=1G "$NC/occ" "\$@"
OCC

cat > "$ST/serve.sh" <<SERVE
#!/bin/sh
# Starts the instance on http://127.0.0.1:$PORT unless it already answers; prints status.php.
# With --restart it first stops the server this script started (by the PID in serve.pid, never by name),
# waits for the port to free, and starts a fresh one, so in-process counters such as APCu rate limits reset.
if [ "\$1" = "--restart" ] && [ -f "$ST/serve.pid" ]; then
	PID=\$(cat "$ST/serve.pid")
	if [ -n "\$PID" ] && kill -0 "\$PID" 2>/dev/null && tr '\\0' ' ' <"/proc/\$PID/cmdline" 2>/dev/null | grep -q "php.* -S 127.0.0.1:$PORT"; then
		kill "\$PID" 2>/dev/null
	fi
	for i in 1 2 3 4 5 6 7 8 9 10; do curl -sf "http://127.0.0.1:$PORT/status.php" >/dev/null 2>&1 || break; sleep 1; done
	rm -f "$ST/serve.pid"
fi
if ! curl -sf "http://127.0.0.1:$PORT/status.php" >/dev/null 2>&1; then
	# Several workers: a request that calls back into this instance (a gateway to the portal API) must not wait for itself.
	PHP_CLI_SERVER_WORKERS=\${STACK_WORKERS:-8} nohup php -d memory_limit=1G -S 127.0.0.1:$PORT -t "$NC" >"$ST/serve.log" 2>&1 &
	echo \$! >"$ST/serve.pid"
	for i in 1 2 3 4 5 6 7 8 9 10; do curl -sf "http://127.0.0.1:$PORT/status.php" >/dev/null 2>&1 && break; sleep 1; done
fi
curl -s "http://127.0.0.1:$PORT/status.php"; echo
SERVE

cat > "$ST/enable-app.sh" <<'ENABLE'
#!/bin/bash
# Usage: /opt/stack/enable-app.sh <app> [checkout dir]
# Links the app's checkout into custom_apps, enables it, and runs its register import (the repair step).
# The checkout defaults to the first of ~/<app>, /home/user/<app> and ./<app> that holds appinfo/info.xml.
# A checkout without vendor/ gets a composer install first (no dev packages, no scripts).
APP=$1
[ -n "$APP" ] || { echo "usage: $0 <app> [checkout dir]"; exit 2; }
NC=__NC__
SRC=$2
if [ -z "$SRC" ]; then
	for d in "$HOME/$APP" "/home/user/$APP" "$PWD/$APP" "$PWD"; do
		[ -f "$d/appinfo/info.xml" ] && grep -q "<id>$APP</id>" "$d/appinfo/info.xml" && { SRC=$d; break; }
	done
fi
[ -n "$SRC" ] || { echo "enable-app: no checkout of $APP found; pass its directory"; exit 1; }
SRC=$(cd "$SRC" && pwd)
if [ -f "$SRC/composer.json" ] && [ ! -f "$SRC/vendor/autoload.php" ]; then
	(cd "$SRC" && composer install --no-dev --no-scripts --no-interaction -q) || echo "enable-app: composer install failed, enabling anyway"
fi
[ -d "$SRC/js" ] || echo "enable-app: $SRC has no js/ build; run npm ci && npm run build there for its pages"
rm -rf "$NC/custom_apps/$APP" && ln -sfn "$SRC" "$NC/custom_apps/$APP"
php -d memory_limit=1G "$NC/occ" app:enable --force "$APP" || exit 1
php -d memory_limit=1G "$NC/occ" maintenance:repair >/dev/null 2>&1 || echo "enable-app: repair step reported errors"
echo "enable-app: $APP enabled from $SRC"
ENABLE
sed -i "s#__NC__#$NC#" "$ST/enable-app.sh"

# Signed-in browser sessions (ConductionNL/.github#1231). Helpers only: nothing logs in at setup time.
#   /opt/stack/signed-in.sh [user]                      prints a Playwright storage-state file signed in as user (admin)
#   /opt/stack/signed-in.sh --create <user> [group...]  makes a test user with a random password, in those groups
#   /opt/stack/shot.sh <path> <out.png> [user]          full-page screenshot of <path> as user
# Passwords stay in /opt/stack (admin-pass, users/<user>.pass) and sessions in /opt/stack/sessions, all mode 600;
# no helper prints either. The login goes through the real login form, as a person would.
cat > "$ST/browser.cjs" <<'BROWSER'
// node browser.cjs login <base> <user> <passfile> <statefile> | shot <base> <statefile> <path> <out>
const { chromium } = require('playwright');
const fs = require('fs');
const [mode, base, ...a] = process.argv.slice(2);
const fail = (m) => { console.error(m); process.exit(1); };
(async () => {
	const b = await chromium.launch();
	try {
		if (mode === 'login') {
			const [user, passfile, state] = a;
			const c = await b.newContext();
			const p = await c.newPage();
			await p.goto(base + '/index.php/login');
			await p.fill('#user', user);
			await p.fill('#password', fs.readFileSync(passfile, 'utf8').trim());
			await p.press('#password', 'Enter');
			await p.waitForURL((u) => !String(u).includes('/login'), { timeout: 30000 })
				.catch(() => fail('signed-in: login as ' + user + ' failed (wrong password, or throttled)'));
			fs.writeFileSync(state, '', { mode: 0o600 });
			await c.storageState({ path: state });
		} else if (mode === 'check') {
			const c = await b.newContext({ storageState: a[0] });
			const r = await c.request.get(base + '/index.php/apps/dashboard/');
			if (r.url().includes('/login') || !r.ok()) process.exit(1);
		} else if (mode === 'shot') {
			const [state, path, out] = a;
			const c = await b.newContext({ storageState: state, viewport: { width: 1440, height: 900 } });
			const p = await c.newPage();
			await p.goto(base + (path.startsWith('/') ? path : '/' + path));
			await p.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});
			if (p.url().includes('/login')) fail('shot: the session was not accepted');
			await p.screenshot({ path: out, fullPage: true });
		} else fail('browser.cjs: unknown mode ' + mode);
	} finally {
		await b.close();
	}
})().catch((e) => fail(String(e && e.message || e).split('\n')[0]));
BROWSER

cat > "$ST/signed-in.sh" <<'SIGNEDIN'
#!/bin/bash
# Usage: /opt/stack/signed-in.sh [user]                       prints the path of a Playwright storage state signed in as user
#        /opt/stack/signed-in.sh --create <user> [group...]   creates (or resets) a test user with a random password, then signs in
# A session younger than 30 minutes that the instance still accepts is reused. Never prints a password or a cookie.
ST=__ST__
BASE=http://127.0.0.1:__PORT__
set -o pipefail
"$ST/serve.sh" >/dev/null 2>&1
if [ "$1" = --create ]; then
	U=$2; shift 2 || { echo "usage: $0 --create <user> [group...]" >&2; exit 2; }
	[ -n "$U" ] || { echo "usage: $0 --create <user> [group...]" >&2; exit 2; }
	mkdir -p -m 700 "$ST/users"
	P=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
	(umask 077; printf '%s\n' "$P" >"$ST/users/$U.pass")
	if "$ST/occ.sh" user:info "$U" >/dev/null 2>&1; then
		OC_PASS=$P "$ST/occ.sh" user:resetpassword --password-from-env "$U" >/dev/null || { echo "signed-in: could not reset $U" >&2; exit 1; }
	else
		OC_PASS=$P "$ST/occ.sh" user:add --password-from-env "$U" >/dev/null || { echo "signed-in: could not create $U" >&2; exit 1; }
	fi
	for G in "$@"; do
		"$ST/occ.sh" group:info "$G" >/dev/null 2>&1 || "$ST/occ.sh" group:add "$G" >/dev/null
		"$ST/occ.sh" group:adduser "$G" "$U" >/dev/null 2>&1
	done
	unset P
	rm -f "$ST/sessions/$U.json"
	set -- "$U"
fi
U=${1:-admin}
if [ "$U" = admin ]; then PF=$ST/admin-pass; else PF=$ST/users/$U.pass; fi
[ -s "$PF" ] || { echo "signed-in: no password for $U; create the user with $0 --create $U [group...]" >&2; exit 1; }
mkdir -p -m 700 "$ST/sessions"
S=$ST/sessions/$U.json
if [ -n "$(find "$S" -mmin -30 2>/dev/null)" ] && node "$ST/browser.cjs" check "$BASE" "$S" 2>/dev/null; then
	echo "$S"; exit 0
fi
node "$ST/browser.cjs" login "$BASE" "$U" "$PF" "$S" || exit 1
echo "$S"
SIGNEDIN

cat > "$ST/shot.sh" <<'SHOT'
#!/bin/bash
# Usage: /opt/stack/shot.sh <path> <out.png> [user]   e.g. /opt/stack/shot.sh /index.php/apps/openregister /tmp/or.png
# Full-page screenshot (1440 wide) of a page of the sandbox instance, signed in as user (admin by default).
ST=__ST__
BASE=http://127.0.0.1:__PORT__
[ -n "$2" ] || { echo "usage: $0 <path> <out.png> [user]" >&2; exit 2; }
S=$("$ST/signed-in.sh" "${3:-admin}") || exit 1
node "$ST/browser.cjs" shot "$BASE" "$S" "$1" "$2" || exit 1
echo "$2"
SHOT

# Stub malware scanner (ConductionNL/.github#1352). OpenRegister refuses every upload with 503
# malware-scan-unavailable until files_antivirus has a working scanner (REQ-UMS-001), and the sandbox has none.
# Opt-in: nothing runs this at setup time, so a fresh stack still shows the fail-closed default.
#   /opt/stack/stub-antivirus.sh        installs and enables files_antivirus in executable mode with a stub that
#                                       reports every file clean
#   /opt/stack/stub-antivirus.sh --off  disables files_antivirus again, so uploads are refused as before
cat > "$ST/stub-antivirus.sh" <<'STUBAV'
#!/bin/bash
# Usage: /opt/stack/stub-antivirus.sh [--off]
# A stub for measurement and tests in the sandbox only: it scans nothing. Never copy it to a real instance.
ST=__ST__
echo "stub-antivirus: STUB scanner for the sandbox only, every file is reported clean"
# A running server keeps the enabled apps in its cache, so it is restarted after every change.
restart() { [ -f "$ST/serve.pid" ] && "$ST/serve.sh" --restart >/dev/null 2>&1; return 0; }
if [ "${1:-}" = "--off" ]; then
	"$ST/occ.sh" app:disable files_antivirus >/dev/null 2>&1
	restart
	echo "stub-antivirus: files_antivirus disabled, uploads are refused again"
	exit 0
fi
mkdir -p "$ST/bin"
printf '#!/bin/sh\n# Sandbox stub: reads the bytes and reports them clean.\ncat >/dev/null\nexit 0\n' > "$ST/bin/stub-clamscan"
chmod 755 "$ST/bin/stub-clamscan"
if ! "$ST/occ.sh" app:list --shipped=false 2>/dev/null | grep -q ' files_antivirus:'; then
	"$ST/occ.sh" app:install files_antivirus >/dev/null 2>&1 || { echo "stub-antivirus: app:install files_antivirus failed"; exit 1; }
fi
"$ST/occ.sh" app:enable files_antivirus >/dev/null 2>&1 || { echo "stub-antivirus: app:enable files_antivirus failed"; exit 1; }
# Delete first: enabling the app stores its defaults, and setting over a stored default asks for a confirmation
# that a script cannot give, so a plain set is silently skipped and the scanner stays at /usr/bin/clamscan.
for KV in "av_mode=executable" "av_path=$ST/bin/stub-clamscan" "av_infected_action=only_log"; do
	"$ST/occ.sh" config:app:delete files_antivirus "${KV%%=*}" >/dev/null 2>&1
	"$ST/occ.sh" config:app:set files_antivirus "${KV%%=*}" --value="${KV#*=}" >/dev/null 2>&1 || { echo "stub-antivirus: could not set ${KV%%=*}"; exit 1; }
done
restart
echo "stub-antivirus: files_antivirus enabled with $ST/bin/stub-clamscan"
STUBAV
sed -i "s#__ST__#$ST#" "$ST/stub-antivirus.sh"
sed -i "s#__ST__#$ST#; s#__PORT__#$PORT#" "$ST/signed-in.sh" "$ST/shot.sh"
chmod 755 "$ST/occ.sh" "$ST/serve.sh" "$ST/enable-app.sh" "$ST/signed-in.sh" "$ST/shot.sh" "$ST/stub-antivirus.sh"

# 1. Install Nextcloud on SQLite. custom_apps holds the linked app checkouts; a merged config file keeps it out of
#    config.php, which lanes copying /opt/nextcloud-35 may rewrite.
cat > "$NC/config/stack.config.php" <<CFG
<?php
\$CONFIG = [
	'apps_paths' => [
		['path' => '$NC/apps', 'url' => '/apps', 'writable' => false],
		['path' => '$NC/custom_apps', 'url' => '/custom_apps', 'writable' => true],
	],
];
CFG
if ! php "$NC/occ" status --output=json 2>/dev/null | grep -q '"installed":true'; then
	[ -s "$ST/admin-pass" ] || { umask 077; head -c 18 /dev/urandom | base64 | tr -d '/+=' >"$ST/admin-pass"; }
	php -d memory_limit=1G "$NC/occ" maintenance:install --database=sqlite --admin-user=admin \
		--admin-pass="$(cat "$ST/admin-pass")" --data-dir="$NC/data" >/dev/null 2>&1 || warn "maintenance:install failed"
	php "$NC/occ" config:system:set trusted_domains 1 --value="127.0.0.1:$PORT" >/dev/null 2>&1
	php "$NC/occ" config:system:set overwrite.cli.url --value="http://127.0.0.1:$PORT" >/dev/null 2>&1
	php "$NC/occ" config:system:set memcache.local --value='\OC\Memcache\APCu' >/dev/null 2>&1
fi

# 2. OpenRegister: the session's own checkout when it is built, else the newest unstable release. openregister's
#    release workflow publishes one on every push to main, tagged v<version>-dev.<UTC timestamp>. This step runs on
#    every session, not only the first: the environment is cached, so an instance an earlier session enabled is moved
#    to the newest release here and its migrations run. The tags come from git ls-remote, because the REST API allows
#    only 60 unauthenticated calls an hour per address and a refused call left sandboxes without OpenRegister.
#    A release whose tarball is not uploaded yet is skipped for the one before it.
OR_REPO=https://github.com/ConductionNL/openregister
OR_SRC=""
for d in "$HOME/openregister" /home/user/openregister "$PWD/openregister"; do
	[ -f "$d/vendor/autoload.php" ] && [ -d "$d/js" ] && { OR_SRC=$(cd "$d" && pwd); break; }
done
if [ -z "$OR_SRC" ]; then
	HAVE=$(cat "$ST/openregister.tag" 2>/dev/null)
	for TAG in $(git ls-remote --tags --refs "$OR_REPO" 'v*-dev.*' 2>/dev/null | sed 's#.*refs/tags/##' |
		awk -F. '{print $NF, $0}' | sort -rn | head -3 | cut -d' ' -f2); do
		if [ "$TAG" = "$HAVE" ] && [ -f "$ST/openregister/appinfo/info.xml" ]; then
			OR_SRC=$ST/openregister
			break
		fi
		rm -rf "$ST/openregister.new" && mkdir -p "$ST/openregister.new"
		if curl -sfL "$OR_REPO/releases/download/$TAG/openregister-${TAG#v}.tar.gz" | tar xz -C "$ST/openregister.new" 2>/dev/null &&
			[ -f "$ST/openregister.new/openregister/appinfo/info.xml" ]; then
			rm -rf "$ST/openregister" && mv "$ST/openregister.new/openregister" "$ST/openregister"
			echo "$TAG" >"$ST/openregister.tag"
			OR_SRC=$ST/openregister
		fi
		rm -rf "$ST/openregister.new"
		[ -n "$OR_SRC" ] && break
	done
	if [ -z "$OR_SRC" ] && [ -f "$ST/openregister/appinfo/info.xml" ]; then
		OR_SRC=$ST/openregister
		warn "newest openregister release not downloaded; keeping ${HAVE:-the one already here}"
	fi
	[ -n "$OR_SRC" ] || warn "no built openregister checkout and no openregister release could be downloaded"
fi
if [ -n "$OR_SRC" ]; then
	if php "$NC/occ" app:list --enabled 2>/dev/null | grep -q ' openregister:'; then
		[ "$(readlink "$NC/custom_apps/openregister")" = "$OR_SRC" ] ||
			{ rm -rf "$NC/custom_apps/openregister" && ln -sfn "$OR_SRC" "$NC/custom_apps/openregister"; }
		if php "$NC/occ" status --output=json 2>/dev/null | grep -q '"needsDbUpgrade":true'; then
			php -d memory_limit=1G "$NC/occ" upgrade >/dev/null 2>&1 || warn "occ upgrade for the new openregister failed"
			php -d memory_limit=1G "$NC/occ" maintenance:repair >/dev/null 2>&1 || warn "openregister repair step reported errors"
		fi
	elif ! "$ST/enable-app.sh" openregister "$OR_SRC" >/dev/null 2>&1; then
		warn "openregister not enabled"
	fi
fi

warn "$(php "$NC/occ" status --output=json 2>/dev/null | jq -c '{installed,version:.versionstring}' 2>/dev/null), openregister $(php "$NC/occ" app:list --enabled 2>/dev/null | grep -o ' openregister: [0-9.a-z-]*' || echo 'not enabled') from ${OR_SRC:-nowhere}; admin password in $ST/admin-pass; start it with $ST/serve.sh"
