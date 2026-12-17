---
name: a-job-class-rename-orphans-its-oc-jobs-row
description: Renaming a background-job class leaves a dead oc_jobs row that Nextcloud never removes; the job silently stops on every existing instance.
metadata:
  node_type: memory
  type: reference
  originSessionId: 347b8ce1-1304-41d8-b815-ced0c4a86f62
  modified: 2026-08-26T10:17:18.523Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **RENAMING A BACKGROUND-JOB CLASS ORPHANS ITS `oc_jobs` ROW, AND NEXTCLOUD NEVER CLEANS IT UP.**

`appinfo/info.xml`'s `<job>` entries are a **REGISTRATION INSTRUCTION, NOT A DESCRIPTION OF STATE**. On upgrade Nextcloud **adds** any job it does not already have. It **never removes** one whose class disappeared — it cannot distinguish a renamed class from one that is merely unavailable this boot.

So after a rename the instance holds **both** rows: the new one, and one naming a class that no longer exists.

**Measured 2026-08-26**, not inferred — after the `Cron` → `BackgroundJob` move merged for opencatalogi, the live instance's `oc_jobs` still held:

```
ORPHAN  OCA\OpenCatalogi\Cron\DirectorySync
ORPHAN  OCA\OpenCatalogi\Cron\RetentionEvaluation
```

**The orphan is not inert.** `JobList::buildJob()` cannot instantiate a missing class, so every cron tick that reaches the row fails to build it — and **logs rather than raises**. The replacement job runs fine, so nothing looks wrong.

It also breaks anything resolving a job **by name**: versioniq's e2e helper used
`SELECT id FROM oc_jobs WHERE class LIKE '%PinReconcileJob%' LIMIT 1`, which with two matching rows and no ordering can return the dead one and execute nothing.

**The fix is a repair step** calling `IJobList::remove('OCA\App\Old\ClassName')` per retired class, registered `post-migration`. Use an **explicit list of literals**, not "remove any row whose class is missing" — the generic form deletes on the strength of a negative, so a class failing to load for any reason reads as retired. String literals, not `::class`: the class no longer exists, so `::class` would not compile.

Note openregister's `ReconcileDeclaredBackgroundJobs` solves the **inverse** problem (a declared job Nextcloud never added). Neither subsumes the other — reconciliation works forwards from the declaration list, so an undeclared orphan is invisible to it.

Same family as [[an-app-id-rename-orphans-per-user-preferences]] — a rename is a data migration. See also [[a-cross-app-id-reference-is-a-runtime-lookup]].

Opposite case (c16bbb9a, 2026-09-30): learniq `LtiAgsScorePollJob`, declared in info.xml since 2026-07-13, was missing from :8080's oc_jobs. The lane's reading was that cron's `JobList::buildJob()` deletes a row whose class it cannot build (e.g. during a branch switch in the mounted checkout); this contradicts the leaf's "logs rather than raises", so verify in NC source before relying on it. A repair step cannot fix it (runs only on install/upgrade, which re-add declared jobs anyway); remedy is an app version bump plus `occ upgrade`. openregister's `ReconcileDeclaredBackgroundJobs` handles this case.
