---
name: disk-cleanup-session-one-at-a-time-with-sig
description: Ruben 1 Nov 2026: an old separate session clears disk space and may be activated when disk is needed, but the screens and SIG sessions must never run disk cleanup at the same time
metadata:
  type: feedback
  node_type: memory
  hub: dev-environment
  visibility: public
---

Ruben, 1 Nov 2026: "There is an old separate session/agent for clearing up disk space, you can activate that when needing disk space yourself. If the SIG agent also does so, prevent both of you working on disk space at the same time."

**Why:** two cleanups at once can delete each other's live clones or caches (see [[disk-cleanup-traps]], [[deleting-a-clone-breaks-every-clone-that-references-it]]).

**How to apply:**
- Lock file `~/sig-lanes/shared/DISK-CLEANUP.lock` (agreed with the SIG coordinator, 1 Nov; used for ANY clone/cache deletion by either side, not only the disk session): before any cleanup, check it is absent, write "<session> <start> <targets>", message the other session, remove it when done; if it exists, wait.
- The disk session was "Disk space and portaliq lane strategy" (Remote Control); after an account switch it may not show in ListAgents. Its toolkit is `~/disk-cleanup` (traps: [[disk-cleanup-traps]]).
- Each side deletes only its own clones/caches unless the other agrees; before deleting a clone, check nothing borrows its objects.

**Update, early Nov 2026 (screens session):** Ruben: "I'll handle disk myself." The coordinator removes only its own finished lanes' clones (after checking each has no uncommitted or unpushed work) and never prunes docker images. When disk falls fast and the growth is outside my lanes, report the rate and time-to-full to Ruben instead of cleaning other sessions' space. Clones that show commits on no remote ref are left alone, even when they are probably stale merged branches.
