---
name: specter-token-refresh
description: "When Specter push_spec_pipeline shows 'container failed' or 'non-token error' across many specs in seconds, the cause is almost always that secrets/credentials.json has a stale OAuth token. Refresh from ~/.claude/.credentials.json."
metadata:
  node_type: memory
  type: reference
  originSessionId: 561d6b4c-4267-4654-afd8-18c13c02015d
  hub: evergreen-refs
  visibility: public
---

When `scripts/push_spec_pipeline.py` (or any specter LLM container) fails with:
- "Container exited 1 — non-token error"
- All specs failing in 8-30 seconds (way faster than the normal 5-10min generate)

…the cause is a stale OAuth access-token in `concurrentie-analyse/secrets/credentials.json`. The pipeline's stderr-only check for "failed to authenticate" misses the actual error because Claude CLI writes auth errors to **stdout**, not stderr.

**How to refresh:**

```python
import json
from pathlib import Path

live = json.load(open('/home/rubenlinde/.claude/.credentials.json'))
fresh = live['claudeAiOauth']['accessToken']

p = Path('/home/rubenlinde/nextcloud-docker-dev/workspace/server/apps-extra/concurrentie-analyse/secrets/credentials.json')
data = json.load(open(p))
for acct in data['claude_accounts']:
    if acct['name'] == 'host':
        acct['token'] = fresh
        acct['enabled'] = True
with open(p, 'w') as f:
    json.dump(data, f, indent=2)
```

The host token in `~/.claude/.credentials.json` gets refreshed automatically by interactive `claude` CLI usage; secrets/credentials.json doesn't refresh on its own.

**To verify** post-refresh, run one container manually:

```bash
docker run --rm --network host \
  -e CLAUDE_CODE_OAUTH_TOKEN="$TOKEN" \
  -e HOME=/home/claude \
  -v /tmp/repo:/workspace/repo -v /tmp/claude:/home/claude/.claude \
  specter-spec-writer:latest \
  bash -c 'claude -p "say OK" --model haiku --max-turns 2 --output-format text'
```

Expect "OK" on success; "Failed to authenticate. API Error: 401" on stale token.

Related: [[auto-relauncher-token-expiry]] — auto-relauncher will keep respawning failed pushes forever, masking the token issue with hundreds of identical-looking failures. Always check the actual container stderr/stdout first.
