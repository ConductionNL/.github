---
name: a-failed-publish-leaves-the-tag-so-the-rerun-publishes-nothing
description: "semantic-release pushed the version tag before npm publish failed, so gh run rerun exited 0 having released nothing and the registry stayed a version behind"
metadata:
  node_type: memory
  type: reference
  originSessionId: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752
  modified: 2026-09-22T20:18:45.305Z
  hub: hub_release-and-branch-protection
  visibility: public
---

design-system's release of `@conduction/docusaurus-preset` 3.50.2 failed on
npm's side:

```
npm error 422 Unprocessable Entity - PUT https://registry.npmjs.org/...
npm error Error verifying sigstore provenance bundle: Failed to verify certificate chain
```

That is npm/sigstore, not the package. So I ran `gh run rerun --failed`. It
**completed success and published nothing**:

```
[semantic-release] ℹ  There are no relevant changes, so no new version is released.
```

The first run had already pushed the tag
`@conduction/docusaurus-preset-v3.50.2` before the publish step failed. On
the re-run semantic-release read that tag as "3.50.2 is released", found no
commits after it, and correctly concluded there was nothing to do. Green run,
tag present, GitHub side complete, **and no 3.50.2 on npm**.

🔑 **A re-run of a failed release is not idempotent.** Check the registry,
never the run's conclusion. `npm view <pkg> versions --json | tail` is the
authority; the workflow's green tick is not.

## The remediation

Delete the tag, then re-trigger:

```bash
git ls-remote --tags origin | grep 3.50        # find it, record the sha
git push origin ":refs/tags/@conduction/docusaurus-preset-v3.50.2"
gh workflow run release-npm.yml --ref main
```

Record the sha first so the delete is reversible. It is safe precisely
because the version was never published, so nothing can depend on it. A local
`npm publish` was NOT available: this package publishes by OIDC trusted
publishing and the fallback `NPM_TOKEN` is dead, which is the same constraint
as [[nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases]].

Sibling of [[a-major-version-strands-a-fleet-that-pins-the-old-one]]: both
end in "fix the TAGS, not the code". And an instance of the hub's one
sentence, [[hub_ci-lies]]: a step that did not run looks exactly like one
that passed.

2026-09-22, design-system PR #88.

**4 Nov 2026, nextcloud-vue beta channel:** a failed release run on 20 Oct left tag `v2.56.0-beta.68` behind without the semantic-release note the earlier release tags carry, and every beta release failed on "tag already exists" for two weeks unnoticed. Instead of deleting the tag (lanes may not delete tags), the fix was adding the missing note to it in the same format as the earlier release tags; the next promotion published 2.56.0-beta.69. **Tell:** a promotion PR's Release check red with "tag already exists"; compare the newest beta tag with `npm view @conduction/nextcloud-vue versions`.

- 6 Nov 2026, nextcloud-vue: the release on main failed while pushing its git notes (`refs/notes/semantic-release-v2.176.0` rejected) after it had pushed tag v2.176.0, so nothing reached npm. Deleting the remote tag was refused and is left for Ruben.
- Because of the stray tag, the next release went out as patch 2.176.1 instead of minor 2.177.0, carrying all the queued features. Unpack the tarball to confirm its contents.
