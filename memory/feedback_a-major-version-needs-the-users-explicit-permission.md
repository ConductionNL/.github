---
name: a-major-version-needs-the-users-explicit-permission
description: Ruben, 2026-09-19 - never publish or adopt a major version without him explicitly allowing it; a BREAKING CHANGE footer silently took @conduction/nextcloud-vue to 3.x and fourteen apps followed.
metadata:
  type: feedback
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

# A major version needs Ruben's explicit permission, every time

Ruben, 2026-09-19: **"our semver should not be above 2"**, and then: a user should
always explicitly allow a major upgrade.

**Why he said it.** `@conduction/nextcloud-vue` went to 3.0.0 on 14 September and
nobody decided that. Commit `0db89dc58` was written as
`feat(widgets)!: remove the news widget, LaunchPad owns it now` with a
`BREAKING CHANGE:` footer. semantic-release's commit-analyzer read the footer and
bumped the major on its own. Then 3.1.0, 3.2.0, 3.3.0 and 3.4.0 followed, fourteen
apps re-pinned to `^3.2.0`, and I described the fleet as "already migrated to 3.x"
as though it had been a plan. The repo's own `package.json` still reads `2.0.5` on
every branch, because the npm plugin has `npmPublish: false` and an exec step
publishes the computed version, so **nothing in the tree ever showed a 3** and
nothing prompted anyone to approve it.

**How to apply it.**

- **Publishing**: never cut a major without asking him first, and treat a
  `BREAKING CHANGE:` footer or a `feat!:` subject as a request for permission, not
  as an instruction to the release tool.
- **Consuming**: never move an app's dependency range across a major boundary
  (`^2` to `^3`) without asking, even when the new major is already published and
  even when the range would allow it.
- **Reviewing**: when a commit message contains a breaking marker, say so in the
  PR and name what it will do to the version. One footer moving a shared library's
  major, unreviewed, is the failure this rule exists to stop.
- A release pipeline that derives the version from commit text is a pipeline that
  can take a decision he has not made. Where that is how a repo works, the guard
  belongs in the release rules, not in everyone's memory.

Related: [[merging-a-release-bump-pr-terminates]] and
[[design-system-release-and-branch-flow]] for how these repos publish.
