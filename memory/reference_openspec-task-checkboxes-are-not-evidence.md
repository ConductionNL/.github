---
name: openspec-task-checkboxes-are-not-evidence
description: decidiq's openspec tasks.md checkboxes are unmaintained — 42 changes have zero ticked and 37 of those have every file they name already present, so a checkbox proves nothing either way.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

Audited decidiq 2026-09-05 after `appointments-and-terms` turned out to declare a
"regeneratable projection" nothing regenerates.

**42 changes have NO ticked task. 37 of those have every file their tasks name
already on disk.** The boxes are a stale tracker, not a record of what is built.

🔴 **I reasoned "0 of 16 tasks done, therefore unbuilt" and that inference is
invalid.** It reached the right answer for `appointments-and-terms` only because I
had separately grepped and found no `RoosterService`. The grep carried it.

🔑 **To find out whether something is built, parse the `**files**:` lines out of
tasks.md and test each path.** Two false positives to strip first:
- line-range suffixes, `lib/Controller/Foo.php:152-193`, are real files
- files a current programme deliberately deleted

Genuinely missing implementation, worst first (decidiq, 2026-09-05):
security-flow-e2e-coverage 3/3, woo-diwoo-publication 10/16,
document-annotations 9/14, verordeningenregister 7/10,
constituency-consultation 7/13, appointments-and-terms 6/10.

Consequence for the de-domaining programme: folding a schema whose service was
never written is CHEAPER than folding a live one, not riskier — there is no
behaviour to preserve, only data and surfaces. The regulations fold met zero PHP
callers for exactly this reason.

Related: [[reference_a-schema-with-no-writer]], [[patterns]].
