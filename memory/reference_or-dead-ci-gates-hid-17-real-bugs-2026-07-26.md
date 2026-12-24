---
name: or-dead-ci-gates-hid-17-real-bugs-2026-07-26
description: "OpenRegister CI-red remediation 2026-07-26 — making long-dead CI gates actually run surfaced ~17 real bugs; the sabre/xml warm-vendor reproduction trap; integration collections aren't hermetic"
metadata:
  node_type: memory
  type: reference
  originSessionId: b6667753-2c7e-4ba8-a2c6-c69c50731f4d
  modified: 2026-07-26T17:16:30.471Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

🔥🔥 **A stack of OpenRegister CI gates had been silently non-functional for a long
time (every run admin-merged past). Making them actually run surfaced ~17 REAL
production bugs.** "Green-but-dead" at CI-workflow scale. The fixes cascaded —
each unblocked layer exposed the next: composer-audit → app-enable (guzzle
wrapTlsFallback vendor/core mismatch) → npm SBOM → openspec-sync token →
phpunit-gate ext-xsl → **88 drifted unit tests** (the phpunit HARD GATE had
NEVER run) → npm audit (retiring endpoint) → NC32 stable32 → the **whole
tests/integration Newman suite (14 collections, 13 broken)**.

## Real bugs found (the payoff — verify-don't-paper-over caught all of these)
- **sabre/xml 4.1.0 shadows core NC 2.2.11** → PHP fatal in core CalDAV on ANY
  calendar provisioning (= on user creation). Broke rbac e2euser-create + crud
  system-user file-op with 500s. Pin `sabre/xml ^2.2`. [[or-vendor-sabre-shadows-core-caldav]] class.
- **Cross-org IDOR** — `MagicMapper::findAcrossAllMagicTables` accepted
  `_rbac`/`_multitenancy` but never applied them → non-admin reads any object by
  UUID across orgs (200 full leak → fixed to 404). PR#2138/#2137.
- **PermissionHandler::getRegisterForSchema/getRegisterAuthorization** loaded the
  register ORG-SCOPED (policy read treated as tenant data read) → fail-closed
  denied legit own-object access once active-org drifted. Fix: `find(_rbac:false,_multitenancy:false)`.
- **Postgres cascade-delete corruption** — text→jsonb assign (SQLSTATE 42804)
  poisoned the txn → whole cascade rolled back as a bare 403. Fix: `::jsonb` cast.
- **Audit-trail insert broke on PG** — unquoted `user` reserved word (42601).
- **SchemaImportController + SchemaMigrationController FULLY UNREACHABLE** — 11
  methods missing `@NoCSRFRequired` → every call 412. Two dead API surfaces.
- Schema import 500 on NULL uuid (bypassed cleanObject); import provenance
  silently dropped (`importSource` missing from config passThrough allowlist).
- **Health + metrics endpoints DEAD** (503) — GenericHealth/MetricsController DI
  aliases never registered. #2143.
- **i18n write path broken** — validator ran before translation normalization →
  language-map writes rejected 400 (killed both i18n collections); +X-Source-Language
  header never emitted (wrong route param); +500-vs-400 on non-translatable.
- 3× **info-disclosure 500s** (raw DBAL SQL leaked in body) on unknown slug:
  TmloController (fixed), RegistersController (fixed #2144), ArchivalController (#2146).
- **UserService quota query** SQLSTATE 42883 (varchar=bigint join, non-existent
  column) — also fixed 36 pre-existing UserServiceTest errors. MetricsService sibling → #2153.

## 🔥🔥 The reproduction trap that burned 4 agents
**Disposable-container repros PASSED while CI FAILED — for the SAME commit.**
Root cause: agents deployed against a WARM dev `vendor/` (copied from the main
checkout, sabre/xml 2.2.x). CI does a fresh `composer install` → resolves
sabre/xml **4.1.0** (via a `sabre/vobject` dev-dep) → the vendor-shadow fatal.
🔑 **To reproduce a CI-specific failure, do a genuine fresh `composer install` in
the disposable instance — a copied warm vendor hides version-resolution and
autoload-shadow bugs.** Also: run newman EXACTLY as CI (on the HOST, CWD =
`tests/integration/`, base_url→container) — collections with absolute paths
(`/var/www/html/...`) or warm user state pass from the wrong CWD and mask failures.

## Other load-bearing gotchas
- **Integration collections are NOT hermetic** — they share one instance + slug
  namespace; per-collection isolation testing PASSES but the combined sequential
  run (how CI runs them) fails on cross-collection pollution (orphaned
  schemas/registers, active-org drift, leftover users). Fix real bugs the
  pollution exposes; make collections use unique slugs + cleanup.
- **npm audit — the `audits/quick` endpoint is being RETIRED** and 400s
  ("Invalid package tree") on an UNCHANGED lockfile (byte-identical to one that
  passed days earlier). Not a lock bug. Fix: warn-and-continue on
  `audit endpoint returned an error`/`Invalid package tree`/network signals while
  still failing on a real vuln table. Also `--omit=dev` on the gate (dev
  build-tools like tar/node-gyp don't ship). ⚠️ Don't "fix" a dev-only critical
  with an override — it can make npm's retiring endpoint reject the whole tree.
- **phpunit HARD GATE never ran** because it was blocked earlier at app-enable;
  when unblocked, `composer install --dev` failed on `ext-xsl` (edgedesign/phpqa
  needs it, NC image lacks it) → `--ignore-platform-req=ext-xsl`. THEN 88 drifted
  unit tests surfaced (ctor-arg drift, removed methods) — a gate that never runs
  accrues invisible test debt.
- Shared reusable workflows live in **ConductionNL/.github** — fix + push BOTH
  forges (Codeberg origin via Forgejo API + `~/.codeberg-token`; GitHub base a
  branch on GitHub's OWN main to dodge the cross-forge divergence conflict).
  See [[ncvue-semrel-publish-and-manual-fallback]] for the forge split.
- OpenRegister genuinely supports NC28-34 (verified fresh NC32 install +
  15,278 unit tests green) — the stable32 CI failures were a shared-workflow
  ordering bug (app:enable before composer install → Twig fatal) + a raw-SQL
  index migration with MySQL-only prefix syntax, both fixed, no support narrowing.
