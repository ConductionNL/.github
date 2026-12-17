---
name: design-decisions-come-from-the-brand-kit-not-from-ruben
description: "Ruben, between 2026-09-21 and 09-24: 'You make the design decisions based on identity.conduction.nl'; read the published brand kit (tokens.css annotations, kit primitives) and decide, instead of listing colour and type choices back to him."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752.md
  visibility: public
---

During the conduction.nl mobile and dark-mode review I kept ending reports with "design decisions for you": KNVB orange as text, Common Ground yellow as text, sub-12px text, a neutral grey for diagram arrows, the Prism code theme. Ruben's answer: make them, based on identity.conduction.nl.

The kit answered most of them once read: `tokens.css` annotates each derived colour with its ratio and job (`--c-coral-600` "text-safe orange ... KNVB stays the fill / focus / icon accent"; `--c-coral-700` warning ink on coral-50), the kit's own `<Eyebrow>` primitive (muted label, orange hex bullet), the neutral ramp `--c-gray-300`/`-500`, and `brand.css` declaring cobalt-900 code blocks. Where the kit was silent but its own pages had a convention (11px eyebrows used 138 times), the convention was published as a token (`--fs-2xs: 11px`).

**Why:** deferring every colour call stalled finished work and asked Ruben to redo reasoning the kit had already done.
**How to apply:** for any visual choice in a Conduction surface, look in the kit (design-system repo `tokens.css`, `brand.css`, primitives, identity.conduction.nl) first and decide from it, stating the kit basis in the PR. Bring Ruben only a choice the kit genuinely does not cover or that changes a brand mark. Measure on the actual surface: coral-600 is 4.67:1 on white but 4.16:1 on cobalt-50.

Related: [[the-drawn-boards-are-the-ui-canon]] [[text-on-orange-is-white-and-text-is-never-common-ground-yellow]] [[ink-and-surface-must-flip-together-in-dark-mode]]
