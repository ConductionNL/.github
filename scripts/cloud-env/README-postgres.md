# The sandbox stack on PostgreSQL

`stack.sh` installs Nextcloud 35 on SQLite by default. Some problems only show on PostgreSQL with many tables, as on
cloud.zuiddrecht.nl (openregister#19943: non-admin object lists hang when the database has about 1,900 schema tables).
`STACK_DB=postgres` installs the same stack on a local PostgreSQL instead. No `STACK_DB`, or `STACK_DB=sqlite`, is
exactly the stack as before.

## Start it

The default instance in `/opt/nextcloud-35` is already installed on SQLite, so the PostgreSQL stack gets its own copy
and its own stack directory and port:

```bash
cp -a /opt/nextcloud-35 /opt/nextcloud-35-pg
rm -rf /opt/nextcloud-35-pg/config/config.php /opt/nextcloud-35-pg/config/stack.config.php \
       /opt/nextcloud-35-pg/data /opt/nextcloud-35-pg/custom_apps
mkdir /opt/nextcloud-35-pg/data
NC_ROOT=/opt/nextcloud-35-pg STACK_DIR=/opt/stack-pg STACK_PORT=8081 STACK_DB=postgres \
  bash scripts/cloud-env/stack.sh        # about one minute
/opt/stack-pg/serve.sh                   # http://127.0.0.1:8081
```

Everything `stack.sh` writes (`occ.sh`, `enable-app.sh`, `signed-in.sh`, `shot.sh`, the admin password) lands in
`STACK_DIR`, so use `/opt/stack-pg/occ.sh` and the others from there. `STACK_PG_PORT` (default 5433) moves the database.

`scripts/cloud-env/stack-postgres.sh` does the database part and can be run on its own: it creates a cluster in
`$STACK_DIR/pgdata`, listening on 127.0.0.1 only, with the role and database `nextcloud`. The password is in
`$STACK_DIR/pg-pass` (mode 600). `fsync` is off, because the data is disposable. One cluster per sandbox: a second
stack directory needs its own `STACK_PG_PORT`.

## Version and web server

- PostgreSQL is the version the sandbox image ships (16). The platform's version is set in ConductionNL/Nextcloud-base,
  which this repository's pool workers cannot read: compare it by hand before drawing conclusions about a
  version-specific plan.
- `serve.sh` runs PHP's built-in server (`php -S`) with 8 workers (`STACK_WORKERS`), not PHP-FPM. The CLI has no
  `max_execution_time` (0), so a request there never times out by itself, where the platform's PHP-FPM
  cuts a request at its own limit. A measured hang is therefore a number of seconds to compare, not a timeout to compare.

## Many schema tables

```bash
STACK_DIR=/opt/stack-pg STACK_PORT=8081 bash scripts/cloud-env/seed-schemas.sh 1900
```

Creates the register `seed-many` with schemas `seed-many-1` .. `seed-many-N`, turns on one table per schema and writes one
object into each, which creates the table. The calls run six at a time; 600 schemas take about 3 minutes, 1,900 about
9. It also makes the non-admin user `seeduser` (password in `$STACK_DIR/users/seeduser.pass`) and prints the request to
time:

```bash
curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' -u seeduser:$(cat /opt/stack-pg/users/seeduser.pass) \
  -H 'OCS-APIREQUEST: true' 'http://127.0.0.1:8081/index.php/apps/openregister/api/objects/seed-many/seed-many-1?_limit=1'
```

The `zuiddrecht` example set is not used: it is not available to the sandbox, so the generated schemas stand in for it.

## One measured run (30 Dec 2026, sandbox, PostgreSQL 16.16, OpenRegister 2.2.0-dev)

After `seed-schemas.sh 1900`: 1,637 tables in the database, 1,336 of them per-schema tables (about 560 of the
1,900 first writes did not create a table when run six at a time; run the script again to retry them). `GET .../objects/seed-many/seed-many-N?_limit=1`
as `seeduser`: 0.58 to 0.66 s for N = 1, 950 and 1900, HTTP 200, and 0.37 s as admin. Nothing hangs: openregister#19943
does not reproduce on this stack with this schema shape, so the cause on cloud.zuiddrecht.nl lies in something the
generated schemas do not have (its real schemas, their properties and relations, or PHP-FPM limits).
