---
name: openregister-read-audit-on-by-default-and-cheap
description: "OpenRegister read auditing stays on by default (opt-out per schema) but must cost at most ~2 ms; read-only audit commits may skip synchronous commit (Ruben, 12 Dec 2026)"
metadata:
  node_type: memory
  type: feedback
  hub: hub_platform
  originSessionId: af57e5ac-870e-460f-a715-974138d78eb9
  modified: 2026-12-12T22:17:01.025Z
  visibility: public
---

These are Ruben's decisions of 12 Dec 2026, made during the performance programme against the Maykin products ([[commonground-checker-fork]]).

**The rules:**
- **Read auditing stays on by default.** A schema opts out with `x-openregister-audit-reads: false`.
- **The read-detail extras are opt-in.** `@self.actions`, unreadCounts, and the watcher and unread markers come only via `_extend`. nextcloud-vue's detail page asks for them.
- **A read-audit row must be nearly free, at most ~2 ms.** Ruben called 85 ms for a read log "insanely slow". The analysis is in `~/sig-lanes/inbox/perf-read-audit-2026-12-12.md`. The 85 ms came from:
  - a cold Postgres backend loading the catalog for a table with 19 indexes;
  - an uncached `ConsumerMapper::findAll` on every read;
  - a full serialize of the object just to set `size`.
- **A transaction that writes only read-audit rows may use `SET LOCAL synchronous_commit = off`** (Postgres only). At most about 0.6 s of read rows can be lost on a crash. Writes and every other audit row stay fully durable.

**The benchmark's deployment (also decided 12 Dec):**
- firstrunwizard is disabled;
- Postgres runs behind pgbouncer;
- opcache is 256 MB;
- the OpenRegister scenarios log in with OpenRegister's JWT consumer instead of a Nextcloud app password.

**The goal (Ruben, 12 Dec):** every Conduction app beats both Open Klant and Open Zaak on every operation (list, search, read, create, at 1 and 10 users) and on throughput (req/s at 10 users). Not only OpenRegister. The target is a 2x margin. **Who owns what (Ruben, 12 Dec, corrected later that day):**
- The **checker coordinator session** builds the Common Ground test tooling and owns the benchmark runner, the workflows and the measurement runs.
- The **SIG session** owns the app optimisations. It gets the results and asks for branch measurements, but never changes the runner.

The handover is in `~/sig-lanes/inbox/performance-handover-2026-12-12.md`.

**The load matrix (Ruben, 12 Dec):**
- the levels are 1, 10, 50 and 100 users for every app and for both references;
- the same bar for everyone: no per-repo declared load;
- a capacity figure per repo: the highest req/s with p95 under 1 s and under 1% errors.

**Grading (Ruben, 12 Dec):**
- **Response time:** stars for p95 per operation at 1 user: 5 for ≤50 ms, 4 for ≤100, 3 for ≤200, 2 for ≤500, 1 for ≤1000, 0 above that. The anchors are RAIL, Nielsen/Miller/Card and INP.
- **Load:** absolute Apdex at **10 users only** (Ruben, 12 Dec), never relative stars (Ruben: thresholds from research and industry standards, explained on the About page). k6's VUs fire back-to-back with no think time, so at 50 and 100 users every system, Open Klant included, scored Unacceptable on 2 CPUs. Those levels measure saturation, not people, so 50/100 and capacity are shown ungraded, as stress results.
  - T = 200 ms (INP good), so a request is tolerating up to 800 ms; errors count as frustrated.
  - The stars come from the spec's own bands: 0.94 / 0.85 / 0.70 / 0.50.
- **Combining:** the mean, capped at the weakest + 1. This applies to operations, to the load levels, and to the response-time and load grades combined into one total.
- **Capacity** is shown, but not graded.
- **Publishing (Ruben, 17 Dec):** first re-measure openregister, launchpad and thematiq on live main, because fleet run 49113299215 measured them on an older scanned commit. Then switch the site's Performance rating to the new grade. Pool lanes `bench-remeasure` writes FLEET-2026-12-17.md, and `bench-publish` prepares the branches `feat/publish-performance-grade` and `data-candidate/performance-2026-12-17` on the fork. The checker coordinator reviews and merges both; lanes never push to data, static-site or integrated themselves.
- **OpenRegister's lean entry (Ruben, 12 Dec):** measured as a clearly labelled second result next to the default setup; the official grade stays on the default (index.php, full boot). The lean entry needs an Apache rewrite to lean.php, `lean_api_enabled`, the system key `openregister.lean_boot`, and the `/api/v2/objects/` path (openregister `docs/Installation/lean-api-entry.md`). Other non-default settings (e.g. `dbpersistent`) run through the runner's `nextcloud-config` input, never as default runs. `dbpersistent` was measured on 12 Dec and showed no gain beyond noise, so it is NOT part of the standard setup. That was decided overnight under Ruben's delegation, logged in `~/sig-lanes/inbox/overnight-decisions-2026-12-13.md`.
- **Overnight 12→13 Dec:** Ruben went to bed and said "continue working through the night and make all decisions yourself". The coordinator decides runner and deployment matters, and records each decision for his morning review. Publishing to `data` or the site still waits for his review, because that rule was explicit and waiting costs nothing.
- **The runner measures the live line:** main-branch apps (`main-branch` in ConductionNL/.github `fleet-apps.json`) are measured and scanned on main (Ruben, 12 Dec).
- **Publishing the grade:** the grade was merged into the runner on 12 Dec (feat/integrated 2e139ec), and it replaces the site's current performance rating AFTER the next fleet run, once Ruben has reviewed that run's grades (Ruben, 12 Dec). The fleet run is 48975925858.

**Upstream:** Nextcloud material goes to `C:\Users\ruben\Nextcloud\Projecten\Perfomance`, and Ruben submits it himself.

**Why:** compliance (AVG/BIO read logging) and speed both count. Ruben wants the logging kept and made cheap, not dropped.

**How to apply:** never answer a slow audit path by turning auditing off. Make the row cheap instead, and keep the opt-out per schema.
