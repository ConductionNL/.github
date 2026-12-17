---
name: export-ignore-hides-workflows-from-supply-chain-scanners
description: "A `.github export-ignore` line in .gitattributes makes OpenSSF Scorecard see no workflows, because it reads the repo through GitHub's tarball, which honours export-ignore"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  visibility: public
---

On 20 Nov 2026 openregister scored -1 on Dangerous-Workflow ("no workflows found") and Token-Permissions ("No tokens found") although `.github/workflows` held 16 files. Cause: `.gitattributes` had `.github export-ignore`. GitHub's tarball API is built with `git archive`, so the tarball of `main` held 0 files under `.github/`, and Scorecard reads the repository through that tarball. Proof: `gh api repos/<o>/<r>/tarball/main | tar tz | grep -c .github/` gave 0; `scorecard --local=<clone>` on a full clone found every workflow (Dangerous-Workflow 10, Packaging 10). CODEOWNERS was hidden the same way.

The release package does not need the attribute: the shared release workflow rsyncs with `--exclude='/.github'`.

Fix: openregister#10939 removes the line. Spot check on 20 Nov: opencatalogi and integriq carry the same line, pipelinq and dossiq do not.

**How to apply:** when a scanner says a repo has no workflows (or no CODEOWNERS), check the tarball contents and `.gitattributes` before suspecting YAML. `git archive --worktree-attributes HEAD | tar t` shows the effect of an attribute edit before commit.

Related: [[the-instrument-answers-about-something-adjacent]]
