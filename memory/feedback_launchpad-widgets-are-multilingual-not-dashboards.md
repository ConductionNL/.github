---
name: launchpad-widgets-are-multilingual-not-dashboards
description: "Launchpad widgets are multilingual (a text is a string or a {lang: text} map, shown in the reader's Nextcloud language); a dashboard has one widget tree with per-language name rows; the demo loader still loads one language"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Ruben, 30 Nov 2026: "in new launchpad updates we don't have dashboard sets per language, but the widgets themselves should be multilingual, and that should switch along with the user's language switch." All fleet apps, thematiq and launchpad included, are multilingual.

How it works (sig lane via apps-extra-47, 30 Nov; on launchpad development, spec `openspec/specs/widget-texts-per-language/spec.md`, PRs #2674 #2712 #2724 #2731 #2740 #2746 #2747): a dashboard has ONE widget tree. A translatable text is a plain string (= primary language) or a map `{"nl": "...", "en": "..."}`; paths per widget type in `lib/widget-text-paths.json`; column texts `customTitle`/`tileTitle`/`acknowledgementPrompt` take the map through the placement API (stored in `text_translations`). Reader sees their Nextcloud language, else primary, else first non-empty. The dashboard's name/description per language ARE `oc_launchpad_dash_translations` rows (one `isPrimary`), so that table is current, not legacy. Announcements and app catalogue: single-language for now.

What was outdated: `launchpad:demo:load --lang=<x>` loads a seed in ONE language (swaps strings from `<seed>.<lang>.json`), so it gives an all-English or all-Dutch install, not per-user switching. Making the loader write maps is requested from the sig lane (their agents own launchpad work; requests go as one line in COORDINATOR-QUEUE.md on the `sig-pipeline/state` branch of ConductionNL/openregister, checkout `~/sig-lanes/il3/state`, which belongs to that session: ask it, don't commit there).

**Why:** I briefed a lane to make the Zuiddrecht demo bilingual by writing the seed into the per-language dashboard tables, because the code still has them. Ruben corrected it.
**How to apply:** for anything bilingual in launchpad (demo seeds, templates, showcases), put the translations into the widget's own multilingual texts, with the source language as fallback, and verify by switching a user's language and reloading. Related: [[zuiddrecht-demo-repo]], [[launchpad-release-tarball-lacks-data]].

**Done 30 Nov 2026 (launchpad #2804, #2816, #2822, #2824):** `launchpad:demo:load` WITHOUT `--lang` now writes every shipped `<seed>.<lang>.json` as `{lang: text}` maps plus one dash_translations row per language; the seed's own `language` field is primary (zuiddrecht nl, frankendesk en). `--lang` now installs ONE language: don't pass it for a switchable demo. Seeds ship real .docx/.xlsx/.pdf files (data/demo-seed/files). Known limits: attention/calendar/nc-widget titles, headerLink labels and chart labels stay single-language; /api/dashboards/visible names the dashboard in the primary language, so the dashboard list doesn't follow the reader.
