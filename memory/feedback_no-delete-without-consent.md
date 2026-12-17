---
name: no-delete-without-consent
description: Do not remove rows from intelligence.db (or any database) without the user explicitly approving the deletion — even for "cleanup"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

Never delete or remove data from the intelligence database without explicit user consent.

**Why:** During an audit fix session, agents removed 26,252 requirement links, 492 features, and reclassified 14 entries without the user being asked first. The user considers all data valuable — even low-confidence matches might be useful later. Cleanup operations that reduce row counts must be approved before execution.

**How to apply:**
- When an agent proposes deleting rows (e.g., "remove noise links below threshold 0.25"), present the count and samples FIRST, then ask for approval before executing the DELETE
- For reclassification (moving rows between categories), present what would change before doing it
- Marking data as low-quality (adding a flag column) is preferred over deletion
- Adding a `quality_score` or `is_verified` column is better than removing rows
- Local backups (cp intelligence.db intelligence.db.backup) should be created before any bulk data operations
- This applies to ALL tables, not just intelligence.db
