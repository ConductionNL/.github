---
name: secret-history-rewrite
description: git-filter-repo recipe for stripping committed secrets blocked by GitHub push protection. Always scan ALL files for the same pattern + isolated /tmp clone + rotate the secret regardless.
metadata:
  node_type: memory
  type: feedback
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  hub: hub_git-safety
  visibility: public
---

When `git push` is rejected by GitHub secret-scanning push protection with `Repository rule violations found / Secret detected in <file>`, the right pattern:

**Why:** The token has been in plaintext on disk and in commit history (possibly for months). The leak window is the disk + your local clones, NOT only the push attempt. Rotation is mandatory regardless of which mitigation path you take. The filter-repo path is the cleanest mitigation but does not "save" the original token.

**How to apply:**

1. **Scan for the FULL footprint first** — secrets are often shared across multiple files:
   ```bash
   # Grep working tree for the token literal
   grep -rn '<token-prefix-or-fragment>' . 2>/dev/null
   # Grep all git history
   git log --all --oneline -S '<token-fragment>'
   # Exhaustive blob-level grep
   git rev-list --objects --all | awk '{print $1}' | sort -u | while read sha; do
     [ "$(git cat-file -t $sha 2>/dev/null)" = "blob" ] && \
       git cat-file -p $sha 2>/dev/null | grep -q '<token>' && echo "BLOB: $sha"
   done
   ```
   Wave-9 wbso case (2026-05-29): I initially only found `update_tempo_wbso.py:24`. The first grep missed `update_jira_wbso.py:25` (same token, second file). My first push attempt would have re-introduced the secret because I only fixed one file.

2. **Work in an isolated `/tmp/` clone, NOT the working repo** — the working repo often has many local-only branches (WIP, backups) that filter-repo would rewrite too. Save them by doing the rewrite on a fresh clone of the canonical branch only:
   ```bash
   git clone --no-local --no-hardlinks /path/to/working/repo /tmp/cleanup-repo
   cd /tmp/cleanup-repo
   git remote remove origin  # filter-repo requires this on a clone
   ```

3. **Install git-filter-repo standalone** — pip is PEP-668-locked on most distros, and `apt` may not have the package. Direct download is the most portable:
   ```bash
   curl -sSL https://raw.githubusercontent.com/newren/git-filter-repo/main/git-filter-repo -o ~/bin/git-filter-repo
   chmod +x ~/bin/git-filter-repo
   export PATH=~/bin:$PATH
   ```

4. **Run the rewrite with a replacement text file**:
   ```bash
   cat > /tmp/replacements.txt << 'EOF'
   <FULL_TOKEN_STRING>==>REDACTED_<TYPE>_TOKEN_ROTATED_<DATE>
   EOF
   git filter-repo --replace-text /tmp/replacements.txt --force
   ```

5. **Re-verify exhaustively** — `git log --all -S` AND blob-level grep AND working-tree grep should all return empty:
   ```bash
   git log --all --oneline -S '<token-fragment>'  # empty
   grep -rn '<token-fragment>' .                   # empty
   ```

6. **Sanitize the WORKING TREE for the same token** — if you rsync working state from another clone (to capture additional dirty files) it will re-introduce the secret. Edit the files in the filtered clone too before committing.

7. **Add a Codeberg/origin remote and push to a BACKUP branch** — never force-push to development (would clobber upstream commits the user hasn't pulled):
   ```bash
   git remote add origin <URL>
   git push origin HEAD:refs/heads/wip-pre-codeberg/<date>
   ```

8. **Tell the user to rotate the secret IMMEDIATELY** — the token is dead regardless of mitigation. Filter-repo only sanitizes the pushed branch; the token still exists in any other developer's clone, in WSL filesystem journals, etc.

**Bonus gotcha:** rsync-ing a working tree into the filtered clone can create dangling `.git` files in subdirectories (one per submodule). These are broken pointers because the clone didn't init submodules. `find . -mindepth 2 -name '.git' -type f -exec rm {} \;` will clean them — but then those subdirs are treated as regular content and `git add -A` would stage thousands of files. Don't go down this path; do the secret cleanup separately from the dirty-tree capture.

Wave-9 case study: see [[wave3-multi-wave-closeout]] "apps-extra meta-repo secret rotation" subsection for the full play-by-play.
