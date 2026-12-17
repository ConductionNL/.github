---
name: a-backup-validated-against-itself
description: "83 passing validation checks compared the Jira dump to itself, so 17 issues the source never listed were invisible; and archived data was readable without the restore the plan assumed"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3dd900b7-657d-4118-8eb5-12fc4ba1151f
  modified: 2026-08-24T07:00:19.573Z
  hub: hub_ci-probe-design
  visibility: public
---

Found 2026-08-24 finishing the Jira exodus backup.

## 🔴🔥 A BACKUP VALIDATED AGAINST ITSELF CANNOT SEE WHAT THE SOURCE NEVER SHOWED IT

The live Jira dump (8,974 issues / 24 projects) passed **83 counted validation
checks, 0 failed** — issue counts, per-project totals, id joins, hour
reconciliation against Tempo. Every one of those checks compared the dump **to
itself**. None asked Jira how many issues exist.

It was built from `POST /rest/api/3/search/jql`. Probing **by key** instead
(`POST /issue/bulkfetch`, which does not go through the search index) found
**17 real, currently-readable issues that JQL never listed**: BUDGET 9, WOO 7,
GW 1. All closed. `GET /issue/BUDGET-75` returns them without complaint.

The tell arrived by accident: 6 Tempo worklogs (60 h) referenced issue ids that
resolved against neither corpus. Both ids were live issues in a project the dump
had "covered". Without those 6 worklogs nothing would ever have pointed at it.

🔑 **A count is only a check if it comes from a different source than the thing
being checked.** "Did I store what I fetched" and "did I fetch what exists" are
different questions, and the first one passing looks exactly like both passing.

⚠️ **The dump's own highest key is not the project's highest key.** WOO's missing
issues were seven CONSECUTIVE keys at the tail (537–543). Probing only the gaps
*inside* the dumped range would have found none of them — the margin past the
top is what caught them. A truncated tail is invisible from inside the artifact.

## 🔴 The recovery plan assumed a mutation that was never needed

The audit's recommended option for the 97 archived projects (9,410 issues) was
**restore → dump → re-archive** — 97 writes to production Jira, needing owner
approval — because it was believed to be the only full-fidelity path.

**Archived issues are readable directly.** `GET /issue/DK-100` and
`POST /issue/bulkfetch` both return them with `fields=*all` + changelog. The
whole recovery ran read-only in **353 API calls**, no restore, nothing in Jira
changed. Always probe the read path before accepting a plan that mutates prod.

Two traps inside that recovery, each of which produced a corrupt backup that
looked complete:

- 🔴 **A MOVED ISSUE ANSWERS ON ITS OLD KEY.** Asking for `DK-836` returns
  `WAAR-54`, and several old keys can redirect onto ONE current issue. So a
  project's probe returns other projects' issues, sometimes twice — and the raw
  count reads as *"found MORE than expected"*, the most reassuring shape a
  corruption can take. File an issue under the key it CAME BACK with, never the
  one you asked for; count only own-prefix hits toward "stop probing".
- 🔴 **`kill <pid>` on `nohup timeout N python …` kills `timeout`, not python.**
  The old buggy process kept writing while the fixed one ran, into the same
  directory. The "fixed" output still had 279 duplicates and I nearly diagnosed
  the fix as broken. Kill the child, then `ps` to confirm.

## Also worth keeping

- `bulkfetch` caps the changelog at **40** entries per issue (not the 100 the
  single-issue expand allows, and undocumented at the bulk endpoint). 289 of
  9,410 issues were over it. Guard: compare `changelog.total` to
  `len(histories)` per record and repage the shortfall.
- **Derive a truncation report from the stored data, never from the log of what
  was once short.** My validator read `_refetch.jsonl` and kept reporting 289
  capped issues after all 289 were repaired — an instrument that cannot see its
  own fix.
- Archived issues expose **fewer fields** (51 vs 117) and that is NOT truncation:
  a field materialises only where the project's field config carries it. WBSO
  survives as per-project clones (`customfield_10040–10050`).
- **A cross-directory dedupe must not swallow in-file duplicates.** Adding one
  to `issues()` silenced `check_integrity`'s duplicate-id detection completely —
  the guard was dead while the report said `ok`. The existing test suite caught
  it; a new test now pins the distinction.

Result: **18,401 issues / 121 projects, 0 warnings, 0 duplicate ids**, and all
**39,390 worklogs (100,285.4 h) resolve to a stored issue — 0 unresolved**.

Related: [[a-check-that-reads-the-source-cannot-see-the-artifact]] is
the mirror image (a check reading the source cannot see the artifact);
[[the-instrument-reported-success-four-times]];
a private note.

## Closeout 2026-08-24

Five PRs merged to `development`, each verified by content rather than by
`gh pr merge` saying so: **openregister#2816** (the anti-SSRF fetch path had no
test at all), **#2818** (bulk save ate declared `name`/`description`/… — closes
#2781), **#2819** (schema-before-register regression test — closes #2786, and
**no controller needed changing**: the hazard was already fixed at source and
what was missing was the test), **#2822** (RegisterMapper's dead logger), and
**planninq#365** (the e2e seed skipped instead of failing when the register was
unreachable — a suite that could not fail).

🔑 **The coverage guard was right three rounds running on #2818**, which is worth
recording because all three looked like fighting the tooling. It caught real
uncovered code at an avoidable call site; then caught me *deleting a covered
statement* while tidying that up; and stayed red until the file's coverage
genuinely improved. What finally cleared it was covering
`classifyDatabaseComputedResults()` — ~50 statements, zero tests, and the exact
code that assembled #2778's "reported success while dropping objects". **Aiming
at the number was guesswork; covering the debt was the fix.**

🔴 **openregister#2820 remains open and is the one real blocker**: the objects
API answers `404 Register not found` for 14 of 16 registers whose rows are
intact. It blocks the local verification import and planninq's e2e. #2822 is the
instrument that settles it in one line.

## Addendum 2026-08-25 — openregister#2834, and the insistent red

Six PRs merged in total; #2834 was the sixth and took **five corrections**, each
one from CI's Playwright suite, each one refusing a different wrong idea:

1. requiring membership in the organisation's user list → 14 sharing tests
   failed. **Sharing exists to give access to someone the normal scope excludes**,
   so a membership gate denies the feature's purpose; new users are absent from
   that list too, so on a fresh instance it denies everyone. The list was never
   the gate — the original code tested it into an EMPTY if-body and fell through.
2. denying when no organisation resolves → a freshly-created share recipient has
   none. That is not failing closed, it is denying every non-admin on any
   instance nobody has organised yet.
3. enforcing the stored config at all → **39 `[FileSharingHandler] … Shared path
   must be set` server errors, zero on development.** The configs grant only
   `admin` while the app acts as `openregister` and as the object owner.
4. so it shipped **opt-in and default OFF** — enabling it is a DATA MIGRATION,
   not a code change. #2833 stays open with the evidence.
5. and the flag itself first read `$this->appConfig` **from a trait that does not
   declare it**, in five classes that do not either — the exact defect being
   fixed, committed while fixing it. Moved to `OrganisationMapper`, which already
   holds `IAppConfig` and which every using class already holds.

🔑 **THE INSISTENT RED.** Three identical failures, and each time the instinct
was to adjust the fix. The suite was not reporting a bug in the patch, it was
reporting that **the objective was wrong**. Rule: *when the same test fails a
third time, stop debugging the change and start doubting what you are trying to
do.* The counterpart to the vacuous-green rule — "what would this instrument
have said if the thing were broken the way I fear; if the same thing, it is not
evidence."

🔑 **A DORMANT CONTROL'S CONFIG HAS NEVER BEEN VALIDATED.** A rule nobody could
observe is a rule nobody had to get right. Switching one on is a migration, and
the stored policy describes an intent the running system has never had to
satisfy.

⚠️ **The spec had already settled it.** `openspec/specs/authorization-rbac/spec.md`
says membership "SHALL NOT by itself grant the right to mutate… the caller SHALL
also hold the role" — reading it first would have skipped correction 1.

⚠️ **A cancelled run's `needs:`-gated aggregator reports FAILURE.** Twice a green
PR looked red because the superseded run's Quality Report failed over its own
cancelled deps. Read the latest run per commit, not the aggregate check list.
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      
## Addendum 2026-08-26 — ten PRs, and the environment that lied twice

**planninq#380** (`54c0234b`) closed the last code item. Running planninq's e2e
against a live instance for the first time found two real defects:

- 🔴 **openregister#2820's leak reaches LEAF apps.** `GET /api/projects/{id}/timeline`
  answered 500 with `Schema slug "application" is not carried by register
  "planix"` — a schema planninq never references. Fixing the leak in
  OpenRegister's own controllers does NOT protect an app that holds the shared
  `ObjectService` itself. Guard = `clearCurrents()` before `setRegister()`.
- 🔴🔥 **A SUITE THAT ASSERTS DISPLAY STRINGS PASSES ONLY WHERE IT RUNS.** 24 of
  37 specs failed on `a[title="Projects"]` while the nav rendered **"Projecten"** —
  `admin` had `core lang = nl`. Every failure surfaced as a click timeout, which
  reads like a broken app. A fresh CI container defaults to English, so **the one
  place it runs is the one place it passes** — CI could never catch this. Pinning
  the locale took it from 14/23 to **34 passed / 3 failed**.

🔑 **THE ORDER IS THE ASSERTION.** The test for the leak guard asserts
`clearCurrents()` comes FIRST. Clearing after `setRegister()` satisfies a naive
"does it call clearCurrents" check and fixes nothing, because `setRegister()` is
what re-resolves the leaked ref.

⚠️ **I over-generalised from one spec, again.** I called a stale JS bundle "the
dominant cause" after ONE spec improved post-rebuild; the full re-run was 20/17
with the nav failure count IDENTICAL. Looking at the actual page settled it in
one step. **One measurement is not a trend — and the browser was available the
whole time.**

⚠️ **The environment lied twice in one day.** (1) `docker ps -a` empty → I wrote
"environment gone, unrecoverable"; the containers came back on their own.
(2) The containers returning did NOT mean the data did — the DB is fresh, 14
registers, **register 19 is really absent**, so `404 Register not found: '19'`
there is now TRUE and must not be read as #2820 regressing. Check the register
exists before diagnosing a 404.

Result: **10 PRs merged** (openregister #2816/#2818/#2819/#2822/#2834/#2858/
#2860/#2862, planninq #365/#380), issues **#2776/#2781/#2786/#2820 closed**,
Ruben's July+August hours in Tempo (197 worklogs / 441.01 h, verified against
Tempo). Open by design: #2833 (data migration), #2689 (needs deploy),
planninq#381 (timeline endpoint ~20 s for a 3-task project).
