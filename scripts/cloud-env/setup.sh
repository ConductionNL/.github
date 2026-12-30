#!/bin/bash
# Central setup script for every Conduction cloud environment (Claude Code cloud sessions of the worker pool).
# Set each environment's setup script to this one line (Network access: Full), never a pasted copy:
#   curl -fsSL https://raw.githubusercontent.com/ConductionNL/.github/main/scripts/cloud-env/setup.sh | bash
# Gives every lane what LIVE-LANE.md needs, once and cached: PHP modules, MariaDB, nginx, Redis,
# a Nextcloud 35 tarball unpacked at /opt/nextcloud-35 (production runs 35.0.x; /opt/nextcloud-34 stays as a symlink for old lane files), Playwright's Chromium and gitleaks.
# Each block is independent: one that fails does not stop the others.

export DEBIAN_FRONTEND=noninteractive
PHPV=$(php -r 'echo PHP_MAJOR_VERSION.".".PHP_MINOR_VERSION;' 2>/dev/null || echo 8.4)

# 1. Packages: PHP modules for Nextcloud, the reference stack, tools the gates use.
#    Ubuntu's PHP 8.3.6 is too old for psalm 7.16 (needs >= 8.3.16): take PHP 8.3 from the ondrej PPA.
apt-get update -q >/dev/null 2>&1
# The fleet requires PHP 8.4 since 16 Dec 2026; the sandbox image ships 8.3, so install 8.4 from ondrej/php.
# Non-PHP packages first, so a broken PPA can never block them.
apt-get update -q >/dev/null 2>&1
apt-get install -y -q mariadb-server postgresql nginx redis-server qpdf jq software-properties-common >/dev/null 2>&1 || echo "setup: base packages had errors"
add-apt-repository -y ppa:ondrej/php >/dev/null 2>&1
# In some sandboxes add-apt-repository writes an unreadable sources file (a PGP block); apt then refuses every
# install ('The list of sources could not be read'). Remove it rather than leave apt broken.
if ! apt-get update -q >/dev/null 2>&1; then
	for f in /etc/apt/sources.list.d/*; do grep -q 'BEGIN PGP' "$f" 2>/dev/null && rm -f "$f" && echo "setup: removed unreadable $f"; done
	apt-get update -q >/dev/null 2>&1 || echo "setup: apt sources still unreadable"
fi
PHPV=8.4
apt-get install -y -q \
	php$PHPV-fpm php$PHPV-mysql php$PHPV-pgsql php$PHPV-sqlite3 php$PHPV-gd php$PHPV-zip php$PHPV-intl \
	php$PHPV-mbstring php$PHPV-xml php$PHPV-curl php$PHPV-bcmath php$PHPV-gmp php$PHPV-apcu php$PHPV-redis \
	php$PHPV-cli php$PHPV-pcov php$PHPV-xdebug php$PHPV-soap mariadb-server postgresql nginx redis-server qpdf jq >/dev/null 2>&1 || echo "setup: apt install had errors"
update-alternatives --set php /usr/bin/php$PHPV >/dev/null 2>&1 || true

# 2. pcov makes php -S and php-fpm about 5x slower and is only needed for coverage runs;
#    keep the module installed but off by default (phpunit --coverage can still pass -d pcov.enabled=1).
for d in /etc/php/$PHPV/cli/conf.d /etc/php/$PHPV/fpm/conf.d; do
	[ -d "$d" ] && echo "pcov.enabled=0" > "$d/99-pcov-off.ini"
done
echo "apc.enable_cli=1" > /etc/php/$PHPV/cli/conf.d/99-apcu-cli.ini 2>/dev/null
# Xdebug is installed for step debugging on the CLI, but the package enables it for every SAPI in develop mode.
# Under php-fpm it adds ~60 ms to every request and ~250 ms to a page, which inflates every speed measurement
# taken on this stack; keep it out of php-fpm (bin/refstack.sh on the state branch does the same).
rm -f /etc/php/$PHPV/fpm/conf.d/*xdebug*.ini
# nginx must serve .mjs as JavaScript, or module scripts fail to load.
grep -q "text/javascript mjs" /etc/nginx/nginx.conf 2>/dev/null ||
	sed -i 's#include /etc/nginx/mime.types;#include /etc/nginx/mime.types;\n\ttypes { text/javascript mjs; }#' /etc/nginx/nginx.conf

# 3. Nextcloud 35, unpacked once; lanes copy it: cp -a /opt/nextcloud-35 ~/nextcloud
if [ ! -f /opt/nextcloud-35/occ ]; then
	if ! { mkdir -p /opt && curl -sL https://download.nextcloud.com/server/releases/latest-35.tar.bz2 | tar xj -C /opt &&
		mv /opt/nextcloud /opt/nextcloud-35; }; then
		rm -rf /opt/nextcloud
	fi
fi
# Without Full network, download.nextcloud.com is unreachable but GitHub is not: the server repo commits its built
# dist/, so a tag plus the 3rdparty submodule is a working Nextcloud.
if [ ! -f /opt/nextcloud-35/occ ]; then
	git clone -q --depth 1 --branch v35.0.4 --recurse-submodules --shallow-submodules https://github.com/nextcloud/server /opt/nextcloud-35 ||
		echo "setup: Nextcloud download and GitHub clone both failed"
fi

[ -f /opt/nextcloud-35/occ ] && [ ! -e /opt/nextcloud-34 ] && ln -s /opt/nextcloud-35 /opt/nextcloud-34

# 4. Playwright's Chromium with its system libraries (e2e and perf specs).
npx -y playwright@1 install --with-deps chromium >/dev/null 2>&1 || echo "setup: playwright install failed"

# 5. gitleaks 8.30.0 for the merge gate's secret scan: the release binary, else go install.
if ! command -v gitleaks >/dev/null; then
	curl -sL https://github.com/gitleaks/gitleaks/releases/download/v8.30.0/gitleaks_8.30.0_linux_x64.tar.gz | tar xz -C /usr/local/bin gitleaks 2>/dev/null ||
		{ command -v go >/dev/null && GOBIN=/usr/local/bin go install github.com/zricethezav/gitleaks/v8@v8.30.0 >/dev/null 2>&1; } || echo "setup: gitleaks install failed"
fi

# 6. Fleet knowledge from this repository (public, no token): the shared memory graph, the company ADRs with
#    their index, and the fleet's skills. Workers read them per accounts/WORKER.md; a session pulls the checkout
#    first, because the environment is built once and the knowledge changes daily.
K=/opt/conduction-knowledge
if git clone -q --depth 1 https://github.com/ConductionNL/.github "$K.new" 2>/dev/null; then
	rm -rf "$K" && mv "$K.new" "$K"
else
	echo "setup: knowledge clone failed"
fi
if [ -d "$K/memory" ]; then
	mkdir -p "$HOME/.claude/skills" && cp -a "$K/skills/." "$HOME/.claude/skills/" 2>/dev/null || echo "setup: skills install failed"
	ln -sfn "$K/memory" "$HOME/memory"
	ln -sfn "$K/openspec/architecture" "$HOME/adr"
fi

# 7. Permissions (Ruben, 25 Dec 2026): auto mode refused many workers' review posts and merges, and the coordinator
#    round's merge, so exactly these commands are allowed explicitly: posting a review and merging through the review
#    gate, and the coordinator's three merge scripts. Each applies the review gate itself.
python3 - <<'PY' || echo "setup: permission rules failed"
import json, os
p = os.path.expanduser("~/.claude/settings.json")
os.makedirs(os.path.dirname(p), exist_ok=True)
try:
    s = json.load(open(p))
except (OSError, ValueError):
    s = {}
allow = s.setdefault("permissions", {}).setdefault("allow", [])
rules = [f"Bash(python3 {d}bin/review-queue.py {cmd}:*)" for cmd in ("post", "merge") for d in ("", "~/st/")]
# The coordinator round's merge scripts (Ruben, 25 Dec 2026): only Ruben's admin account can merge past the ruleset;
# a worker's own GitHub user cannot, whatever it runs.
rules += [f"Bash({d}bin/{x}:*)" for x in ("pool-merge.sh", "cloud/stream-merge.sh", "cloud/feature-promote.sh") for d in ("", "~/st/")]
for rule in rules:
    if rule not in allow:
        allow.append(rule)
# No "Generated with Claude Code" footer or co-author line in commits, PRs and comments (Ruben, 25 Dec 2026).
s["attribution"] = {"commit": "", "pr": ""}
s["includeCoAuthoredBy"] = False
json.dump(s, open(p, "w"), indent=2)
PY

# 8. The account's own GitHub token (Ruben, 25 Dec 2026): each worker account's environment holds a fine-grained
#    personal access token in the variable PAT. A small gh wrapper in /usr/local/bin makes every gh call use it
#    (GH_TOKEN), whatever kind of shell runs it: the agent's Bash calls are non-interactive and never read .bashrc.
#    The wrapper only references $PAT; the token is never printed or written to a file. Without PAT, gh is unchanged.
real_gh=$(type -a -P gh 2>/dev/null | grep -v '^/usr/local/bin/gh$' | head -1)
if [ -n "$real_gh" ]; then
	cat > /usr/local/bin/gh <<WRAP
#!/bin/sh
# gh wrapper (ConductionNL/.github scripts/cloud-env/setup.sh): use the account's own token when PAT is set.
[ -n "\${PAT:-}" ] && export GH_TOKEN="\$PAT" GITHUB_TOKEN="\$PAT"
exec $real_gh "\$@"
WRAP
	chmod 755 /usr/local/bin/gh
	echo "setup: gh wrapper uses PAT when present ($([ -n "${PAT:-}" ] && echo present || echo absent))"
else
	echo "setup: gh not found, no wrapper"
fi

# 9. A running Nextcloud with OpenRegister (ConductionNL/.github#1215): installs /opt/nextcloud-35 on SQLite, enables
#    OpenRegister (the session's built checkout, else the newest -dev release of openregister main, upgraded on every
#    run) and writes /opt/stack/enable-app.sh, serve.sh and occ.sh. Capped at 3 minutes; a failure only logs a warning.
#    Measured 25 Dec 2026: about 35 seconds.
S=$(mktemp)
if curl -fsSL https://raw.githubusercontent.com/ConductionNL/.github/main/scripts/cloud-env/stack.sh -o "$S"; then
	timeout 180 bash "$S" || echo "setup: stack step stopped or failed (see above)"
else
	echo "setup: stack script download failed"
fi
rm -f "$S"

# 10. A Docker daemon for the workspace-demo setups (ConductionNL/.github#1351). The client and dockerd are in the
#     image but nothing starts the daemon, so `./demo build` failed on a missing /var/run/docker.sock. Started in the
#     background with the session's proxy environment (image pulls go through the agent proxy); idempotent: a daemon
#     that already answers is left alone. Measured 29 Dec 2026: ready in about 10 seconds, overlayfs on cgroup v1.
DOCKER="no daemon"
if command -v dockerd >/dev/null 2>&1; then
	if ! docker info >/dev/null 2>&1; then
		nohup dockerd >/var/log/dockerd.log 2>&1 &
		echo $! >/var/run/dockerd-setup.pid
		for _ in $(seq 1 30); do docker info >/dev/null 2>&1 && break; sleep 1; done
	fi
	if docker info >/dev/null 2>&1; then
		DOCKER="docker $(docker info --format '{{.ServerVersion}}' 2>/dev/null)"
	else
		DOCKER="docker not available: dockerd did not start ($(tail -1 /var/log/dockerd.log 2>/dev/null | cut -c1-160))"
	fi
else
	DOCKER="docker not available: dockerd is not installed in this image"
fi

echo "setup: php $(php -r 'echo PHP_VERSION;'), $(ls -d /opt/nextcloud-35 2>/dev/null || echo 'no nextcloud'), gitleaks $(command -v gitleaks || echo missing), knowledge $(git -C "$K" log -1 --format=%h 2>/dev/null || echo missing), $DOCKER"
