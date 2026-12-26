#!/bin/bash
# A running Nextcloud with OpenRegister in the cloud sandbox (ConductionNL/.github#1215).
# Run by setup.sh at session start, and safe to run again by hand: every step is idempotent.
#   - installs /opt/nextcloud-35 on SQLite, admin password random and kept in /opt/stack/admin-pass (mode 600)
#   - enables OpenRegister: the session's own checkout when it is built (vendor/ and js/), else the latest release tarball
#   - installs and enables Talk, Tables, Calendar and Contacts from their release tarballs (STACK_CORE_APPS= skips them)
#   - writes /opt/stack/enable-app.sh <app> (link an app checkout and enable it), /opt/stack/serve.sh (php -S on :8080)
#     and /opt/stack/occ.sh (occ as the web user's owner)
# Never stops the session: every failure is a warning on stdout.
# A copy of /opt/nextcloud-35 (cp -a) is now an installed instance; for a clean tree remove config/config.php,
# config/stack.config.php and data/ from the copy.

NC=${NC_ROOT:-/opt/nextcloud-35}
ST=/opt/stack
PORT=${STACK_PORT:-8080}
warn() { echo "stack: $*"; }

[ -f "$NC/occ" ] || { warn "no Nextcloud at $NC, skipped"; exit 0; }
mkdir -p "$ST" "$NC/custom_apps"

# Helpers first, so a worker can use them even when a later step failed.
cat > "$ST/occ.sh" <<OCC
#!/bin/sh
exec php -d memory_limit=1G "$NC/occ" "\$@"
OCC

# php -S has no .htaccess, so pretty URLs (/apps/files/) would answer 404: this router sends them to index.php
# like Nextcloud's front controller (the copy on the state branch is bin/php-s-router.php).
cat > "$ST/router.php" <<'ROUTER'
<?php
// Sandbox router for php -S: pretty URLs (/apps/x/) go to index.php like the
// .htaccess front controller does; real files and *.php entry points as is.
$uri = (string)parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$root = $_SERVER['DOCUMENT_ROOT'];
if (preg_match('#^/[^/]+\.php(/|$)#', $uri) === 1 || preg_match('#\.php(/|$)#', $uri) === 1) {
	return false;
}
if ($uri !== '/' && is_file($root . $uri)) {
	return false;
}
if ($uri === '/') {
	return false;
}
putenv('front_controller_active=true');
$_SERVER['front_controller_active'] = 'true';
$_SERVER['SCRIPT_NAME'] = '/index.php';
$_SERVER['SCRIPT_FILENAME'] = $root . '/index.php';
$_SERVER['PHP_SELF'] = '/index.php' . $uri;
$_SERVER['PATH_INFO'] = $uri;
chdir($root);
require $root . '/index.php';
ROUTER

cat > "$ST/serve.sh" <<SERVE
#!/bin/sh
# Starts the instance on http://127.0.0.1:$PORT unless it already answers; prints status.php.
if ! curl -sf "http://127.0.0.1:$PORT/status.php" >/dev/null 2>&1; then
	nohup php -d memory_limit=1G -S 127.0.0.1:$PORT -t "$NC" "$ST/router.php" >"$ST/serve.log" 2>&1 &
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
chmod 755 "$ST/occ.sh" "$ST/serve.sh" "$ST/enable-app.sh"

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

# 2. OpenRegister: the session's own checkout when it is built, else the latest release tarball.
if ! php "$NC/occ" app:list --enabled 2>/dev/null | grep -q ' openregister:'; then
	OR_SRC=""
	for d in "$HOME/openregister" /home/user/openregister "$PWD/openregister"; do
		[ -f "$d/vendor/autoload.php" ] && [ -d "$d/js" ] && { OR_SRC=$d; break; }
	done
	if [ -z "$OR_SRC" ]; then
		TAG=$(curl -sf https://api.github.com/repos/ConductionNL/openregister/releases?per_page=1 | jq -r '.[0].tag_name' 2>/dev/null)
		if [ -n "$TAG" ] && [ "$TAG" != null ] &&
			curl -sfL "https://github.com/ConductionNL/openregister/releases/download/$TAG/openregister-${TAG#v}.tar.gz" | tar xz -C "$ST"; then
			OR_SRC=$ST/openregister
		else
			warn "no built openregister checkout and the release download failed"
		fi
	fi
	if [ -z "$OR_SRC" ] || ! "$ST/enable-app.sh" openregister "$OR_SRC" >/dev/null 2>&1; then
		warn "openregister not enabled"
	fi
fi

# 3. The core apps thematiq's core-apps check renders (ConductionNL/.github#1216): Talk, Tables, Calendar and Contacts,
#    the newest release for this Nextcloud from the app store catalogue. The tarballs come from GitHub release assets,
#    which the sandbox network allows; occ app:install is not used because it fetches through Nextcloud's own client.
#    Hosts it needs: apps.nextcloud.com (catalogue), github.com and release-assets.githubusercontent.com (tarballs).
NC_VER=$(php "$NC/occ" status --output=json 2>/dev/null | jq -r '.versionstring' 2>/dev/null)
CORE_APPS=${STACK_CORE_APPS-spreed tables calendar contacts}
if [ -n "$CORE_APPS" ] && [ -n "$NC_VER" ] && [ "$NC_VER" != null ]; then
	CATALOGUE=$ST/apps-$NC_VER.json
	[ -s "$CATALOGUE" ] || curl -sf --max-time 120 "https://apps.nextcloud.com/api/v1/platform/$NC_VER/apps.json" -o "$CATALOGUE" ||
		{ rm -f "$CATALOGUE"; warn "app store catalogue for $NC_VER not reachable, core apps skipped"; }
	for APP in $CORE_APPS; do
		[ -s "$CATALOGUE" ] || break
		php "$NC/occ" app:list --enabled 2>/dev/null | grep -q " $APP:" && continue
		if [ ! -f "$NC/custom_apps/$APP/appinfo/info.xml" ] && [ ! -f "$NC/apps/$APP/appinfo/info.xml" ]; then
			URL=$(jq -r --arg a "$APP" '.[] | select(.id == $a) | .releases | map(select(.isNightly | not)) | .[0].download // empty' "$CATALOGUE")
			if [ -z "$URL" ] || ! curl -sfL --max-time 300 "$URL" | tar xz -C "$NC/custom_apps"; then
				warn "$APP: no release for $NC_VER or the download failed"
				continue
			fi
		fi
		php -d memory_limit=1G "$NC/occ" app:enable "$APP" >/dev/null 2>&1 || warn "$APP not enabled"
	done
fi

warn "$(php "$NC/occ" status --output=json 2>/dev/null | jq -c '{installed,version:.versionstring}' 2>/dev/null), openregister $(php "$NC/occ" app:list --enabled 2>/dev/null | grep -o ' openregister: [0-9.a-z-]*' || echo 'not enabled'); admin password in $ST/admin-pass; start it with $ST/serve.sh"
