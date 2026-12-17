---
name: lti-1p3-live-round-trip-rig
description: "How the learniq + integriq LTI 1.3 grade round trip was live-tested on 2026-09-30: packback reference tool with 4 PHP workers, a dedicated pull service user (Ruben's choice), temporary settings reverted after each run"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Passing run 2026-09-30: 8/10 came back as 8.2 on a 1 to 10 scale (concept grade). Ledger `/home/rubenlinde/memcap-work/lq-lti/LEDGER.md`.

- Reference tool: packbackbooks/lti-1p3-tool v6.4.4 (maintained fork of 1EdTech's PHP library), conformant mode (`workaround:false`), in `/home/rubenlinde/memcap-work/lq-lti/tool` with `browser_sim.py`. Start with `PHP_CLI_SERVER_WORKERS=4`: single-threaded `php -S` deadlocks when integriq fetches the tool's JWKS.
- Chain: learniq launch, tool OIDC login, integriq authorize, id_token (RS256 vs integriq JWKS, AGS claim), token request without deployment_id, `putGrade()` gives integriq an event_message, learniq `LtiAgsScorePollJob` pulls it and writes a GradeEntry (`runpoll.php` runs the job by hand).
- Pull credential: **Ruben's decision 2026-09-30: a dedicated service user** (`lq-lti-pull`, own group added to integriq's `event.pull` rule) with an app password, not an admin app password (creating that was refused as an account change). learniq keys: `lti_ags_subscription_id`, `lti_ags_pull_cursor`, `openconnector_api_user`, `openconnector_api_token` (sensitive).
- The pull goes to `http://localhost` (`overwrite.cli.url`), so it needs `allow_local_remote_servers=true`, only with Ruben's direct go-ahead per run.
- Revert every temporary setting right after the run, whatever the result. A 401 "Invalid or expired access token" after an instance restart: clear the tool's token cache.
