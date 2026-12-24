---
name: json-merge-revalidate
description: "git's line-based auto-merge silently corrupts JSON config (duplicate keys → parser keeps the last → silent data loss). After ANY merge/rebase/cherry-pick that touched a register or manifest JSON, re-parse with a dup-key-strict loader AND re-run the schema validator before committing — never just `git add` what git auto-merged."
metadata:
  node_type: memory
  type: feedback
  originSessionId: bd51303f-b73e-4809-8854-2a848dc47ede
  hub: hub_git-safety
  visibility: public
---

`git merge` / `rebase` / `cherry-pick` resolve `.json` files line-by-line. They have no concept of JSON structure. Two branches that both add an object at the same key but at different *file positions* produce **no textual conflict** — git appends both, yielding a document with a duplicate key. `json.load()`, PHP's `json_decode()`, and OpenRegister's schema parser all keep the **last** occurrence — so the earlier (often fuller) definition is silently dropped. git reports "Auto-merging X" with no CONFLICT line, so it's invisible unless you look.

**Why:** 2026-05-12 — scholiq's `Enrolment` and `Regulation` schemas were silently clobbered this exact way (see [[parallel-agents-shared-files]]). The merge-resolver script was only re-run on the file git *flagged* (`manifest.json`); `scholiq_register.json` was `git add`-ed straight from git's auto-merge — with the duplicate-key corruption baked in.

**How to apply** — after any merge/rebase/cherry-pick whose diff touched `lib/Settings/*_register.json` or `src/manifest.json` (or any structured JSON config), *before* committing:
1. **Dup-key check** — `python3 -c "import json; json.load(open('f.json'), object_pairs_hook=lambda p:(_ for _ in ()).throw(ValueError('dup '+k)) if (k:=next((a for a,_ in p if [b for b,_ in p].count(a)>1), None)) else dict(p))"` — or simpler: parse twice (once normal, once with a hook that errors on dups) and diff. Any dup key = corruption; resolve by hand.
2. **Schema-validate** — run the app's `tests/validate-manifest.js` (validates `src/manifest.json` against nc-vue's `app-manifest.schema.json`) and validate the register JSON against OR's schema-extension contract (POST to OR's schema-validation endpoint, or run the app's register-validation test). If either fails, the merge mangled it.
3. **Eyeball the schema/page count** — `git show <pre-merge>:f.json | python3 -c '...count...'` vs the post-merge count. A schema/page that lost its `x-openregister-*` keys or half its `properties` is the symptom.

Make these a *required* CI check (not just a test that exists), and ship them in `nextcloud-app-template` so every app inherits the gate. Admin-merging past a red `validate-manifest` is how the corruption reached `development` in the first place.

**21 Oct 2026 (LQ5-ADMIN):** seen again on l10n catalogues: merging nc-vue development (batch 24d) into a branch built on `dq-abstract-l2b-admin-sections` auto-merged clean and left "Rule" and "Kind" twice in `l10n/en.json` and `l10n/nl.json`. In nextcloud-vue the gate that catches it is `npx jest tests/l10n` ("has no key twice in one object"); run it after every merge that touched a catalogue. Dedupe with a Python `object_pairs_hook` that keeps the first occurrence, keeping the file's 2-space indent.

**Seen again 11 Oct 2026 (nextcloud-vue #1456 + #1460):** both PRs added `"optional"` to l10n/nl.json (lines 228 and 1442); git merged both lines with no conflict, `JSON.parse` kept the last, and the Dutch suffix read "optioneel" instead of "niet verplicht" while development went red. Fix in #1472: remove the duplicate and add a guard spec that fails on any catalogue key appearing twice. Stacked PRs carrying development's duplicate stay red until the fix lands.
