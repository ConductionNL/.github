---
name: other-apps-call-openregister-by-class-name-lookups
description: "Fleet apps call openregister methods through dynamic lookups (Server::get by class string, method_exists, $obj->{$verb}, named args), so a 'no external caller' check that greps imports misses them and the break is SILENT"
metadata:
  node_type: memory
  type: reference
  hub: hub_blast-radius
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-10T01:45:44.451Z
  visibility: public
---

On 2026-11-10 the SIG round-12 reviewers blocked six openregister refactor PRs that removed or reshaped public methods the lanes had declared "no other app calls this":
- #8557 AccessLinkService::setDisabled: dossiq OpenRegisterSharingGateway checks it with `method_exists`, so without it dossiq silently loses revoke/resolve/pause.
- #8533 SubjectExportService::request: dossiq calls it with named args (`subject:`, `type:`, `requestId:`), so after the change every export is refused.
- #8584 ArchiveHandler::archive/unarchive/unfreeze: dossiq calls `$handler->{$verb}(...)`, and stackiq uses named args.
- #8591 ObjectSharingService::grant and setOwnerGroup: dossiq ObjectReadGrants looks the class up by name, so case readers are never granted.
- Already broken on main: dossiq calls `freeze()` positionally after it moved to ObjectStateRequest.

Why it is silent: the leaf apps wrap these calls in guarded/duck-typed code (`isInstalled`, `class_exists`, try/catch → "refused"), so a TypeError or a missing method turns into a no-op or a refusal, not a crash. No CI in either repo goes red.

How to check before removing or reshaping a public openregister method:
1. Grep every fleet clone for the METHOD NAME as well as the class: `git -C <app> grep -n -e '<method>' -e '<ClassName>' -- lib src`, on the development branches.
2. Count string-based lookups as callers: `Server::get('OCA\\OpenRegister\\...')`, `method_exists($x, '<method>')`, `$obj->{$verb}`, `[$obj, '<method>']`.
3. Count named arguments as part of the signature: a parameter RENAME breaks callers too.
4. When in doubt, keep the old signature (same names and order) as a ≤5-line delegate and give the new shape a NEW method name (ADR-011 Rule 5). PHP has no overloading, so the new shape cannot reuse the name.

Related: [[a-cross-app-id-reference-is-a-runtime-lookup]]
