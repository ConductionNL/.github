---
name: sig-hld-questionnaires-never-leave-this-machine
description: "SIG HLD questionnaire .docx files and the gap list never leave this machine; the questions + answers DO go to openregister main as Markdown in docs/sig/ linking the docs site (Ruben 2026-11-10)"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 2026-11-09: `docs/HLD Security.docx` and `docs/HLD Maintainability.docx` in the openregister working copy "should not be committed or pushed to github". Covers derived material too: answers, filled copies, gap lists, quoted question text.

**Why:** they are SIG intake questionnaires, not project documentation.
**How to apply:** keep originals untracked (listed in the submodule's local `info/exclude`, i.e. `.git/modules/openregister/info/exclude`, which never ships); work lives in `~/memcap-work/sig/hld/`. Code fixes that come out of a gap go into briefs without quoting the questionnaire. Before any `git add` in that checkout, check `git status` shows them ignored. Related: [[sig-component-independence-floor-is-entities-and-interfaces]].

2026-11-09 refinement (Ruben): the ANSWERS go into the repo under docs/ as Markdown (normal PR on development); only the original .docx questionnaires and the local gap list stay off GitHub. Security answers describe controls only.

2026-11-10 refinement (Ruben, ~09:15Z, on PR #7484): the questions AND answers go to openregister main as Markdown under `docs/sig/`, with the question text included, and each answer links the matching openregister.conduction.nl/docs page. The .docx files (originals and filled copies), gaps.md and PRIVATE-FIXES.md material still never leave this machine. Security answers describe controls, never an open weakness. The path `docs/sig/` is Ruben's explicit choice; branch names, commit messages and PR text stay neutral ([[never-show-sig-in-public-git-text]]).
