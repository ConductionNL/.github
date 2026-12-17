---
name: the-maintainability-floor-and-where-it-is-enforced
description: "Every fleet app commits .maintainability-floor.json (overall + per-property ratings, tolerance 0.01); floor_check.py in .github hydra-gates/scripts/lib compares; enforced locally by diff-check, fv-merge.py, integrate.sh verdict and FV.txt; raised by raise-floors.sh"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---
Built 2026-11-11 on Ruben's decision (measured ratchet floor, never goes down).

- **Format:** `.maintainability-floor.json` at the repo root: `measured_at`, `commit`, `tool_version`, `tolerance` 0.01, `overall` (LOW end of the range, p = -1), `overall_range` (not compared), `properties` (volume null: the 2026 model does not rate it).
- **Comparator:** ConductionNL/.github `hydra-gates/scripts/lib/floor_check.py` (.github#925): `compare <base> <head>` or `compare <head> --base-ref REF`, `against-floor`, `raise` (only when nothing lower and one higher), `measure`. Exit 0 ok, 1 drop, 3 nothing to raise, 4 n/a, 5 tooling. Clean commits are cached by sha in `~/.cache/hydra-gates/floor-cache`.
- **Local enforcement (works without hosted CI):** hydra `scripts/diff-check.py` rows `units` (gate 122 ratchet) and `floor` (hydra#781; snapshots the working tree into a commit through a temp index); `~/memcap-work/sig/fleet/tools/fv-merge.py` refuses and records RED; openregister `bin/integrate.sh` verdict auto-parks the first PR that lowers it (state branch); FV.txt step 6b; NIGHT.txt step 3b reports only.
- **Hosted:** `enable-maintainability-floor: true` in each app's code-quality.yml (quality.yml input, default false).
- **Tool source:** all local consumers use the sparse clone `~/.cache/hydra-gates/dotgithub` of .github main; a change to the estimator changes `tool_version` and can move every number, so re-measure floors in the same change.
- **Raise:** `~/memcap-work/sig/fleet/tools/raise-floors.sh [app...]`.

Related: [[reproduce-the-coverage-ratchet-locally]], [[a-sig-floor-goes-stale-when-the-scope-changes-after-it]].
