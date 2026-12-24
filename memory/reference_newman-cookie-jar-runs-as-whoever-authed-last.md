---
name: newman-cookie-jar-runs-as-whoever-authed-last
description: Newman keeps ONE cookie jar per host and Nextcloud resolves the session BEFORE the Basic header — so a non-admin authz request silently runs as admin and every 403 assertion reads 200
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-10T17:10:27.974Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

Measured 2026-08-10 (decidesk#443 / PR#447) on a disposable NC 32.0.12 +
openregister instance that reproduced CI's 22 Newman failures exactly.

**Newman keeps one cookie jar per host for the whole collection run.** Nextcloud
resolves an existing **session cookie before it reads the `Authorization: Basic`
header**, so a request carrying *both* executes as **whoever authenticated last**
— not as the user the request names.

Seven authz assertions expecting **403 for a non-admin received 200**, and were
filed as an authorization hole. **There was no hole.** The attributes were
enforced the whole time.

🔑🔥 **Measure the caller's identity, don't infer it.** Inserting
`GET /ocs/v2.php/cloud/user` into the *same request chain* answered
`id="admin", groups=["admin"]`. Clearing the jar turns the identical request into
**403** with identity `decidesk-admset-nonadmin`.

⚠️ **`curl` never reproduces this** — fresh process, no jar. That is exactly why
an earlier "bogus credentials still return 200" probe looked like a *disproof* of
enforcement: it was run in the wrong client. **A negative result from a client
that cannot exhibit the bug is not evidence.**

**Fix shape:** collection-level cookie-jar clear **plus an identity-guard request**
in each affected collection — remove the clear and the guard goes red *first*,
before any assertion can mis-report. Proven both directions.

**What the false green was hiding:** five real product defects, incl. a schema
that never existed (every `POST /api/proxies` 422'd), a cap that counted zero
(see [[or-metadata-filters-must-be-nested-under-self]]), an anonymous
500-where-404-was-owed, and `closedAt: readOnly` making meeting-close impossible.
🔑 **A suite green for the wrong reason is not neutral — it is cover.**

⚠️ Same run: **one mutation check looked green because `opcache.revalidate_freq=60`**
— the planted defect was never loaded. Set it to 0 before any planted-TP work.
See [[a-403-body-parsed-as-empty-success]], [[dead-gates]].

---

## ⚠️🔥🔥🔥 2026-08-11 — THIS FINDING DID NOT REPRODUCE. Treat it as unproven.

Measured on **NC 34.0.0.12 / Newman 6.2.2**, before writing any fix:

| probe | result |
|---|---|
| Newman, **no** jar clear, request-level Basic override (the collection's exact shape) | req 1 → `admin`, req 2 → **`nmjarprobe`** — identity followed the **Basic header** |
| curl, jar seeded from a real admin request (genuinely holds `oc_sessionPassphrase` + `ocy2k459bs75`) **+ probe Basic** | **`nmjarprobe`** |
| same jar, **no** Basic | **`997 "Current user is not logged in"`** |

🔑🔥 **That last row settles it: those admin cookies authenticate nobody**, so
there is no admin identity for a later request to inherit — with or without a jar
clear. The "runs as whoever authed LAST" mechanism was not observed.

⚠️ **Scope of the disproof**: NC **34**; the PHPUnit legs run **stable32/33**, and
the original observation may have been on an older NC or a different collection
shape. So this is *not reproduced*, not *proven impossible*. **Do not quote the
original as established, and do not quote this as a universal disproof either.**

🔑🔥 **The agent refused to ship a jar-clear fix carrying a comment asserting a
defect it could not reproduce** — that would have been *manufacturing the
finding*, the mirror image of a false green. Exactly right.

⚠️ **I propagated the unverified version into agent prompts tonight as fact.** A
memory is a claim with an expiry date, not a proof — **re-measure before building
on one.** Related: [[my-own-measurements-outran-their-evidence]].

🔑 The identity guard (`GET /ocs/v2.php/cloud/user` before each role block) is
still worth adding — **as an invariant that catches the class**, not as a fix for
a defect now in doubt.

---

## ✅ SETTLED 2026-08-11 — the cause was an UNDEFINED VARIABLE, not cookie precedence

Measured in CI (pipelinq #770, merged): the identity probes **ran and passed** —
`reports the caller as {{nonAdminUsername}}` ✓, `That caller is NOT in the admin
group` ✓, `403 for non-admin` ✓, back to admin ✓. **66 assertions, 0 failures
across three collections. So a per-request Basic override DID switch identity.**

🔑🔥 **The real defect: `{{nonAdminUsername}}` was defined by NOTHING.** Basic
authenticated nobody, so Nextcloud fell back to the admin cookie — and **a test
named "non-admin is refused" was successfully PERFORMING the admin write it
existed to prove was refused.**

**This supersedes all three earlier readings**, including my own "the diagnosis
was right in the case that matters". Sequence of my claims: *runs as whoever
authed last* → *did not reproduce* → *valid cookie outranks Basic* → **an
undefined variable made Basic authenticate nobody.** 🔑🔥 **Four revisions; only
the one that read the RUN settled it.**

✅ **The fix that shipped is stronger than a jar clear.** Clearing the jar would
make the switch *work*; **the probes make it VERIFIED** — if precedence ever
changes, they fail loudly instead of silently running as admin. Every role block
guards on **`ocs.data.id`**, never an HTTP status (OCS answers **200** with
`ocs.meta.statuscode: 997`).

🔑🔥 **Disambiguation heuristic worth keeping**: the *identical* assertion
**passed in portaliq and failed in pipelinq** — so **at most one was measuring
what it named.** When the same assertion disagrees across repos, it is not
flaky: it is not measuring what its name claims. Fixed in portaliq PR #95.

## 🔥🔥🔥 THE ROOT MECHANISM, finally: a Playwright context inherits `use.storageState`

A context created **without naming `storageState`** inherits the **project
default**. pipelinq's config sets `use.storageState` from a globalSetup that
**logs in as admin**; portaliq's does not.

🔑🔥 **Same helper, two repositories, ONE line of difference in a config file —
and that line decided whether five negative assertions meant anything.** Because
a valid cookie outranks a later `Authorization` header, the context then **stays
admin no matter what Basic credentials are sent.**

**The guard caught its own author.** After `assertCallerIs` was changed to read
**`ocs.data.id`** instead of the HTTP status, the very next CI run failed with
`Received: "admin"` — the context created to be *anonymous* held the admin
session. The assertion beneath it — *"a per-user preference must not be readable
without a session"* — **would have been made BY the admin.**

🔑🔥🔥 **A guard that cannot fail for the right reason is worse than no guard,
because it also blocks anyone from noticing.** The status-based version was green
on its first run and could not distinguish *"nobody is logged in"* from *"the
admin is"*.

✅ Fix: **ask for the empty jar explicitly.** Applied in pipelinq where it was
live, and in portaliq where it is **currently a no-op** — portaliq has no
globalSetup today, so it is purely defensive: the day someone adds one, those
contexts do not silently become admin **while continuing to pass**.
🔑 Fixing a latent case before it activates is cheap; finding it afterwards is
what this whole session has been.
