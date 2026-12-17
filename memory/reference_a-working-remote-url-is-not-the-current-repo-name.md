---
name: a-working-remote-url-is-not-the-current-repo-name
description: "A git remote keeps working after a GitHub rename because GitHub redirects, so `git remote get-url origin` reports the OLD name while looking healthy; resolve the canonical name via `gh repo view --json nameWithOwner`, and never derive one host's repo slug from another's."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-23T21:28:44.241Z
  hub: hub_blast-radius
  visibility: public
---

Observed 2026-08-23, fixing the "View on GitHub" CTA on 10 Conduction product
landing pages that pointed at `codeberg.org`.

## The trap

`git remote get-url origin` returned `https://github.com/ConductionNL/<olddir>`
for all 10 repos, and every one of those URLs **works**. GitHub permanently
redirects a renamed repository, so a stale remote is indistinguishable from a
correct one by any test that only asks "does it resolve?".

Six of the ten had actually been renamed:

| local dir / remote says | canonical on GitHub |
|---|---|
| app-versions | **versioniq** |
| decidesk | **decidiq** |
| nldesign | **thematiq** |
| scholiq | **learniq** |
| planix | **planninq** |
| softwarecatalog | **stackiq** |

The existing guidance in [[canonical-repo-not-local-checkout]] says to
confirm `origin` is `ConductionNL/<repo>`. **That check passes on all ten** and
still leaves you writing the old name into a published page.

**Ask the system that owns the name:**

```bash
gh repo view "ConductionNL/$r" --json nameWithOwner,defaultBranchRef
```

It follows the redirect and reports the current name.

## The second trap: never map a slug across hosts

The obvious fix looks like a substitution:
`codeberg.org/Conduction/X` → `github.com/ConductionNL/X`.

**It is wrong for 4 of the 10.** The two hosts' slugs drifted independently, in
both directions:

- Codeberg said `decidesk` / `nldesign` / `scholiq` / `app-versions` while GitHub
  had already moved to `decidiq` / `thematiq` / `learniq` / `versioniq`.
- Codeberg said `planninq` / `stackiq` while the GitHub **remote** still said
  `planix` / `softwarecatalog`.

A slug is an identifier owned by one system. Resolve it there. Do not compute
one host's identifier from another's.

## The third trap: the default branch is not where the content lives

`gh repo view --json defaultBranchRef` reported **main** for `nldesign`,
`planix` and `softwarecatalog`. The landing page
(`docs/src/pages/index.js`) exists **only on `development`** in all three; their
`main` is stale. A worktree based on the reported default branch came up with
the file missing, which reads exactly like "this repo is already clean".

Same shape as the known `conduction.nl` case where development is the source of
truth and main is stale. Treat "the default branch" as a claim to verify, not a
location.

## Also: scanning working copies over-counted

A first pass grepping `apps-extra/*/docs/src/pages/index.js` found **11** repos
needing the fix. Against `origin` it was 10, because the local checkouts were
sitting on other sessions' feature branches (`test/l10n-browser-catalogue` in 5
repos at once). Fresh worktrees off `origin/<real-branch>` are the only honest
input for a fleet count.

## The sweep that reported success and missed the front door

Five of these repos already had a PR titled *"chore: repoint shipped URLs from
Codeberg to GitHub"* **merged on 2026-08-22** (hermiq #510, versioniq #177,
decidiq #828, learniq #555, nextcloud-app-template #159). In every one of them
the landing-page hero button still pointed at `codeberg.org` afterwards.

The sweep hit config, docs and metadata, and missed `docs/src/pages/index.js`,
which is the single most-seen instance: the button a visitor clicks on the public
product page. A merged PR with the right title is not coverage.

🔑 **When a sweep is scoped by file pattern, the surface a human actually looks at
is the one most likely to sit outside the pattern.** Check the rendered page, not
just the grep count. And a follow-up sweep should re-grep the repos the first one
"already did" rather than skipping them as done.

**How to apply:** for any fleet sweep that writes an identifier into a file,
build the repo list from `gh repo view` per repo, base every worktree on the
branch that actually contains the target file, and print the resolved
`old -> new` mapping before editing so a wrong entry is visible rather than
silently shipped.

Related: [[canonical-repo-not-local-checkout]],
[[fleet-iq-renaming]], [[the-app-id-channel-inventory]],
[[hub_git-safety]].
