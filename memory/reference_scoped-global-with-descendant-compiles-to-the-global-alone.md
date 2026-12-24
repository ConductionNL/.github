---
name: scoped-global-with-descendant-compiles-to-the-global-alone
description: "In a Vue <style scoped>, `:global(.x) .y { … }` compiles to `.x { … }`: the descendant is dropped, so the rule styles every .x on the page (humaniq #700 framed every dossiq board page)"
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  visibility: public
---

Found 27 Oct 2026 in r33. humaniq's hours card (hrmq #700) wrote `:global(.cn-look-board) .hq-hours--compact { border; border-radius:8px; height:40px; padding:0 12px; font-size:… }` inside `<style scoped>`. @vue/compiler-sfc emits it as a bare `.cn-look-board { … }`. As soon as that chunk's CSS loaded, every board-look root in every app was framed and padded. Measured as main column x +19 / width −42, text 14 vs 15px and shifted cards across ALL dossiq lanes. One lane misread it as a dossiq header change.

**How to apply:**
- Put the whole selector inside `:global(...)`, e.g. `:global(.cn-look-board .hq-hours--compact)`, or use a non-scoped block.
- Guard it with a test that compiles the SFC style and asserts that no rule targets the shared root class alone (humaniq #702 has one).
- When several apps' boards shift by the same offset at once, check foreign app CSS loaded on the page (read the inline `<style>` tags) before changing app code.
