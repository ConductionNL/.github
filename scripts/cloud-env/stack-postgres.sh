#!/bin/bash
# Starts a local PostgreSQL for the sandbox stack (ConductionNL/.github#1372). Called by stack.sh when STACK_DB=postgres;
# safe to run by hand, every step is idempotent. Needs the PostgreSQL server binaries (setup.sh installs them) and root,
# because the server itself must run as the postgres user.
#   - cluster in $STACK_DIR/pgdata (default /opt/stack/pgdata), listening on 127.0.0.1:$STACK_PG_PORT (default 5433)
#   - role and database "nextcloud", password in $STACK_DIR/pg-pass (mode 600, never printed)
# Prints nothing on success except the last line "stack-postgres: ready on 127.0.0.1:<port>"; exits 1 with a reason otherwise.
ST=${STACK_DIR:-/opt/stack}
PGPORT=${STACK_PG_PORT:-5433}
PGDATA=$ST/pgdata
BIN=$(find /usr/lib/postgresql -mindepth 2 -maxdepth 2 -name bin 2>/dev/null | sort -V | tail -1)
fail() { echo "stack-postgres: $*" >&2; exit 1; }

[ -x "$BIN/postgres" ] || fail "no PostgreSQL server binaries under /usr/lib/postgresql"
id postgres >/dev/null 2>&1 || fail "no postgres user"
[ "$(id -u)" = 0 ] || fail "run as root (the server runs as the postgres user)"
mkdir -p "$ST"
as_pg() { runuser -u postgres -- "$@"; }

if [ ! -f "$PGDATA/PG_VERSION" ]; then
	mkdir -p "$PGDATA" && chown postgres:postgres "$PGDATA" && chmod 700 "$PGDATA"
	as_pg "$BIN/initdb" -D "$PGDATA" -E UTF8 --locale=C.UTF-8 --auth-local=trust --auth-host=scram-sha-256 >/dev/null \
		|| fail "initdb failed"
	# One connection per php -S worker, plus occ and background jobs; the platform's value is higher, this is a sandbox.
	cat >>"$PGDATA/postgresql.conf" <<CONF
listen_addresses = '127.0.0.1'
port = $PGPORT
max_connections = 100
unix_socket_directories = '$PGDATA'
fsync = off
synchronous_commit = off
CONF
fi

if ! as_pg "$BIN/pg_isready" -q -h 127.0.0.1 -p "$PGPORT"; then
	as_pg "$BIN/pg_ctl" -D "$PGDATA" -l "$PGDATA/server.log" -w -t 60 start >/dev/null || fail "server did not start, see $PGDATA/server.log"
fi

[ -s "$ST/pg-pass" ] || { umask 077; head -c 18 /dev/urandom | base64 | tr -d '/+=' >"$ST/pg-pass"; }
PASS=$(cat "$ST/pg-pass")
PSQL="as_pg $BIN/psql -h $PGDATA -p $PGPORT -d postgres -X -q -v ON_ERROR_STOP=1"
$PSQL -tAc "SELECT 1 FROM pg_roles WHERE rolname='nextcloud'" | grep -q 1 \
	|| $PSQL -c "CREATE ROLE nextcloud LOGIN PASSWORD '$PASS'" || fail "could not create the role"
$PSQL -c "ALTER ROLE nextcloud PASSWORD '$PASS'" || fail "could not set the role password"
$PSQL -tAc "SELECT 1 FROM pg_database WHERE datname='nextcloud'" | grep -q 1 \
	|| $PSQL -c "CREATE DATABASE nextcloud OWNER nextcloud ENCODING 'UTF8' TEMPLATE template0" || fail "could not create the database"
echo "stack-postgres: ready on 127.0.0.1:$PGPORT"
