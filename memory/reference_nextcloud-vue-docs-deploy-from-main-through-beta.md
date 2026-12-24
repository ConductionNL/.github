---
name: nextcloud-vue-docs-deploy-from-main-through-beta
description: nextcloud-vue.conduction.nl deploys only on pushes to main (beta goes to /beta/); a docs change merged into development is invisible until promoted development → beta → main, and one bad MDX page on main blocks every deploy.
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

Measured 2026-10-07/08. `.github/workflows/documentation.yml` runs on `main` and `beta` only, and the site root is
the `main` deploy (`documentation-beta.yml` publishes beta's styleguide under `/beta/`). development reaches beta
through merge PRs (`Merge pull request #1376 from ConductionNL/development`) and beta reaches main the same way.

Ruben asked why the reliance filter (#1375, merged into development) was not on the site: nothing on development is
on the site until promoted. The promotion I ran: #1379 (development → beta), #1380 (beta → main), both admin merges
on local green with Ruben's explicit go.

🔑 A single `{word}` outside a code span in any hand-written docs page makes Docusaurus SSG throw
`ReferenceError: word is not defined` and the WHOLE deploy fails, so the live site silently freezes at the last
good deploy (it froze on 29 Sep until 8 Oct; the styleguide fixes merged in between never shipped). The tell: the
Documentation workflow red on main for days while the site still answers 200.

## The domain is NOT served by GitHub Pages (found 2026-10-08, ~1.5 h lost)

After the main deploy went green, gh-pages held the new files, the Pages deployment reported success, and the
site still served a bundle from 29 Sep. Reason: `nextcloud-vue.conduction.nl` is a custom domain on the
**Cloudflare Pages project `nextcloud-vue-conduction`**, a leftover of the May 2026 GitHub Pages failover whose
revert was never run for this site; a Pages custom domain wins over the zone's CNAME to `conductionnl.github.io`.
GitHub Pages is current; Cloudflare serves a manual snapshot with no auto-deploy. Tells: custom-domain responses
carry `server: cloudflare` and NO `x-github-request-id`; the new build's asset hashes 404 on the domain.
`~/conduction-cf-failover/deliver-nextcloud-vue.sh` redeploys the gh-pages snapshot with wrangler (needs
`wrangler login`, which this box no longer has); the durable fix is detaching the custom domain from the
Cloudflare Pages project so DNS falls through to GitHub Pages. See [[nextcloud-vue-docs-hosting-and-styleguide]].

🔑 Before trusting a "deploy green" on any *.conduction.nl docs site: `curl -sI` the domain and look for
`x-github-request-id`. If it is missing, GitHub Pages is not what you are looking at.

Related: [[a-self-check-that-validates-against-the-version-you-declare]] (asking the deploy, not the site, is the
authority), a private note.

## Resolved 2026-10-08: domain moved back to GitHub Pages
Ruben removed the custom domain from the Cloudflare Pages project `nextcloud-vue-conduction`. 🔑 That also DELETED the CF-managed DNS record, so `nextcloud-vue.conduction.nl` went NXDOMAIN. Fix (Ruben in the dashboard, the auto-mode classifier blocks DNS changes from the agent): zone conduction.nl, `CNAME nextcloud-vue -> conductionnl.github.io`, DNS only (grey cloud), TTL auto. GitHub then showed the certificate as "approved" and issued it within the hour (if it stalls: repo Settings, Pages, re-enter the custom domain, tick Enforce HTTPS). Since then every push to main deploys to the live site on its own; the Cloudflare Pages project stays only as a standby and no longer claims the domain.

Update 5 Nov 2026 (PR #2082): the Docusaurus deploy had been red since 16 Oct (173 failed runs on beta and main, nobody noticed because the job is skipped on development). Cause: a `{word}` placeholder in docs prose compiles as an MDX expression and throws ReferenceError at static generation (55 placeholders over 29 pages, plus two docgen defects: `${x}` braces and mashed `update:modelValue` event names). `check:docs-mdx` now fails on a prose expression that reads a variable. Separate beta-release trap in the same repo: a tag (v2.56.0-beta.68) pushed while its semantic-release note ref was rejected is orphaned; semantic-release ignores it, recomputes the same version and dies "tag already exists" on every beta push until the tag is deleted (`git push origin :refs/tags/<tag>`) or a `{"channels":["beta"]}` note is pushed to `refs/notes/semantic-release-<tag>`. Required checks on main are only `branch-protection / check-branch` and `quality / Quality Report`.
