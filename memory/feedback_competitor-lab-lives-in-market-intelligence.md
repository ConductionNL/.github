---
name: competitor-lab-lives-in-market-intelligence
description: "Ruben, 25 Sep 2026: open-source competitor lab instances go into market-intelligence next to that competitor's research, never a new repo, and count only after a boot plus wrong-password control proof"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

I proposed a separate `competitor-lab` repo; Ruben: "We dont need a compettiror lap repro right, we already have something of a market analytics or the like repository".

- Path `<product>/<competitor>/docker-compose.<competitor>.yml` (precedent `pipelinq/kiss/docker-compose.kiss.yml`), images pinned by digest, seed data and admin login documented alongside. A competitor shared by two products lives under the first and is referenced from the other.
- Proof standard (Moodle README "Proven on", mi#164): one command boots it; the product's own login accepts the documented admin; an authenticated page renders; a wrong-password control fails.
- Moodle: `erseco/alpine-moodle:v5.2.3` + `postgres:16-alpine`; `moodlehq/moodle-php-apache` ships no Moodle and Bitnami is frozen at 5.0.2; `REVERSEPROXY=true` when inside 8080/outside 8111 or every page 303s to itself; healthcheck must require 200.
- Chamilo: `chamilo/docker-chamilo` (2016) is unusable; the public campus Terms ban automated registration, so read source instead.

**How to apply:** look under `market-intelligence/<product>/` before standing up an instance; no instance is proven without the wrong-password control.

Related: a private note, a private note
