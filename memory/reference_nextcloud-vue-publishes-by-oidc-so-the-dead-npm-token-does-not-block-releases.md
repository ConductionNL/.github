---
name: nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases
description: "The nextcloud-vue Release workflow publishes through OIDC trusted publishing and prints a sigstore provenance statement, so the recorded dead NPM_TOKEN blocks only the dist-tag and deprecate maintenance workflows, not releases."
metadata:
  node_type: memory
  type: reference
  originSessionId: d71d05d7-7669-4ca0-a605-ebc20ff2f143
  modified: 2026-09-19T21:30:30.476Z
  hub: hub_release-and-branch-protection
  visibility: public
---

`main` carries a commit headed "record that the NPM_TOKEN secret itself is dead" (#1240): both maintenance workflows were dispatched and refused, E401 on the dist-tag write and E404 on the deprecate PUT. Reading that, I nearly told Ruben that no release could be cut before the demo.

**That inference was wrong, and it cost nothing only because I ran the release instead of reasoning about it.** On 2026-09-19 a `hotfix/*` → `main` merge ran semantic-release green and really published:

```
npm notice Publishing to https://registry.npmjs.org/ with tag latest and public access
npm notice publish Provenance statement published to transparency log: https://search.sigstore.dev/?logIndex=...
+ @conduction/nextcloud-vue@2.54.1
```

A provenance statement is the tell: it only appears under **OIDC trusted publishing**, which needs no secret. So the two capabilities are separate, and "the token is dead" is not "the package is frozen":

| needs the classic token | needs only the workflow's OIDC identity |
| --- | --- |
| `npm dist-tag add` (retag.yml) | `npm publish` from the Release workflow |
| `npm deprecate` (deprecate.yml) | moving `latest` *implicitly*, by publishing a newer version |

🔑 **A dead credential disables the workflows that use it, not every workflow.** Name which step needs which credential before concluding a repo cannot release.

🔑 **The registry lags the publish by minutes.** `npm view`, the packument and even `registry.npmjs.org/<pkg>/<version>` all answered 404 for about three minutes after `+ pkg@2.54.1`. By November 2026 the lag is 10 to 20 minutes: beta.77's job finished 21:29, npm's `time` says 21:49; 2.180.0 finished 21:31, npm says 21:42. Compare `npm view <pkg> time` against the job's `completed_at` before calling a publish lost. Read the job log's `+ pkg@version` line as the publish authority, and poll the registry only to know when an install will resolve. I briefly reported "published nothing" off that 404. See [[verifying-a-release-reached-the-app-store]] for the same shape on the Nextcloud App Store.

🔑 **Merge a release PR, never squash it.** The branch was `hotfix/form-error-and-column-headings`; a squash would have put that one non-conventional subject on `main` and semantic-release would have cut nothing. A merge commit keeps the underlying `fix(...)` commits, which is what commit-analyzer reads.

🔑 **`development` → `main` is refused by the branch gate** ("pull requests to main must come from 'beta', a 'hotfix/*' branch, a 'release/v*' version bump, or 'dependabot/*'"). For an urgent release, cherry-pick onto a `hotfix/*` branch cut from `main`.

Related: [[a-major-version-needs-the-users-explicit-permission]], [[a-major-version-strands-a-fleet-that-pins-the-old-one]], [[nextcloud-vue-package-json-version-is-not-the-released-version]].

- 2026-11-23 harvest (session e7f5038b, 17 Oct 2026): 2.81.0's publish step succeeded at 13:14 UTC but the registry did not list it for about an hour (npm said the package was "being processed"; no incident). The package had grown to 30 MB packed, 137 MB unpacked, 5,270 files; the same growth pushed launchpad's whole-library import test past its 20 s timeout (raised to 90 s). Do not republish or retag while npm processes; if a version truly never appears, the clean way out is the next fix through the normal path (2.81.1), not a forced republish.
