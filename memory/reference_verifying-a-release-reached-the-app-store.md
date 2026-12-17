---
name: verifying-a-release-reached-the-app-store
description: "gh release download exits 0 and writes NOTHING; the App Store apps.json is CDN-cached and answers byte-identical. Verify a release at the artifact, with the app HTML page as the fresh instrument."
metadata:
  node_type: memory
  type: reference
  originSessionId: 741fa9c3-48b2-467d-ab04-59de3374f440
  modified: 2026-09-19T15:35:13.981Z
  hub: hub_ci-run-state
  visibility: public
---

2026-09-19, verifying pipelinq `0.5.9-beta.20260919152854` actually carried
the enquiry-to-lead flow. Three instruments lied in one sitting.

## 🔴 `gh release download` CAN EXIT 0 AND WRITE NO FILE

Ran it twice, with `-D <dir>` and then with `-p '*.tar.gz*'` into the cwd.
**`echo "exit=$?"` printed 0 both times and the directory stayed empty.** No
error on stdout, none on stderr. A silent no-op that reads exactly like a
successful download, and `sha256sum -c` then failed on a missing file, which
looks like a checksum problem rather than a download that never happened.

🔑 Fetch the asset by id through the API instead, and assert the SIZE:

```bash
ID=$(gh api repos/<o>/<r>/releases/tags/<tag> --jq \
  '.assets[] | select(.name|endswith(".tar.gz")) | .id')
gh api -H "Accept: application/octet-stream" \
  repos/<o>/<r>/releases/assets/$ID > pkg.tar.gz
```

Compare the byte count against what `gh release view --json assets` lists.
Never treat exit 0 as evidence a file arrived: `ls -l` it.

## 🔴 `apps.nextcloud.com/api/v1/apps.json` IS CDN-CACHED

34,132,912 bytes, and a re-fetch with `Cache-Control: no-cache` came back
**byte-identical** and still missing the release that had just published.
Adding a cache-busting query param earns a **302** and then a JSON parse
error on the redirect body, which looks like a malformed API.

🔑 The fresh instrument is the plain app page:

```bash
curl -sL https://apps.nextcloud.com/apps/<app> | grep -oE '[0-9]+\.[0-9]+\.[0-9]+(-beta\.[0-9]+)?'
```

That showed the new version while apps.json still did not.
`/api/v1/apps/<app>` is **not** an endpoint: it answers **500**.

## 🔴 I FILTERED THE STEP LIST AND THEN CONCLUDED ABOUT THE WHOLE

Listed the release job's steps through
`grep -iE 'JOB:|appstore|publish|release|tag'` and concluded *"there is no
App Store publish step"*. It was **step 37, `Register and upload to
Nextcloud App Store`**, and my own filter had dropped it. Same shape as
[[i-asked-for-a-subset-and-then-reasoned-about-the-whole]], one day later.

🔑 When the question is "does X exist in this list", print the list
UNFILTERED. The filter cannot tell you about what it removed.

## What actually verifies a release

The workflow step is the authority on whether the upload was attempted; the
tarball is the authority on what shipped. For pipelinq that meant: published
sha256 matched the download, `tar tzf` carried the node, the node was
REGISTERED in the listener (a file without its registration is
[[a-guard-with-a-full-test-suite-and-no-call-site]]), the flow declared its
10 nodes, and `info.xml` inside the package equalled the tag.

Related: [[the-instrument-answers-about-something-adjacent]] ·
[[shipping-an-openregister-flow-from-a-leaf-app]]
