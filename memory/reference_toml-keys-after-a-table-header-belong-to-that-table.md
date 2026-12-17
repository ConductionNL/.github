---
name: toml-keys-after-a-table-header-belong-to-that-table
description: "wrangler routes emitted after [assets] parsed as assets.routes, so no custom domain was ever created and the documented route reconciliation never ran"
metadata:
  node_type: memory
  type: reference
  originSessionId: c0c5d485-dfc3-4b5e-9df1-7fe144d23bab
  modified: 2026-08-29T15:33:59.963Z
  hub: ops-incidents
  visibility: public
---

Measured 2026-08-29 across the whole fleet's docs pipeline. The generated
`wrangler.toml` was:

```toml
name = "portaliq-docs"
[assets]
directory = "./build"

routes = [ { pattern = "portaliq.conduction.nl", custom_domain = true } ]
```

**TOML scopes every key after a table header INTO that table.** `routes` parsed
as `assets.routes`, so wrangler saw NO top-level routes:

```python
tomllib.loads(t).keys()   # name, compatibility_date, ..., assets
'routes' in d             # False
'routes' in d['assets']   # True
```

wrangler said so on EVERY deploy, in one easy-to-skim line:

    ▲ [WARNING] Processing wrangler.toml configuration:
        - Unexpected fields found in assets field: "routes"

**Two consequences, neither obvious.** New workers never got a hostname:
portaliq and hermiq deployed green, served correctly on `*.workers.dev`, and
their `.conduction.nl` names had no DNS record at all — which reads exactly
like a Cloudflare token-permissions problem and is not one. And the
reconciliation the workflow documents ("a host omitted from `docs-hosts` is
REMOVED from the worker") had NEVER run; the sites that worked had domains
attached by hand on 2026-08-23.

Fixed by emitting `routes` before `[assets]` (ConductionNL/.github#638). Both
hostnames resolved and served 200 on the next deploy, with no dashboard work.

**How to apply:** when generating TOML, order matters — put every top-level key
BEFORE the first table header. Verify by PARSING the generated file
(`tomllib.load`) and asserting the key is where you think, never by reading it.
A config warning naming a field you deliberately wrote is not noise. Related:
[[would-the-instrument-say-the-same-thing-if-it-were-broken]],
[[a-verification-step-that-only-warns-is-not-a-check]].
