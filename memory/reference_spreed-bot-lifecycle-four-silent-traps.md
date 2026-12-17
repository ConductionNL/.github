---
name: spreed-bot-lifecycle-four-silent-traps
description: "Four silent traps when driving spreed's Talk bot lifecycle from an app — unique-secret index, swapped BotUninstallEvent args, numeric getSchema(), and OR's soft delete arriving as an update."
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-08-02T19:04:04.164Z
  hub: hub_platform
  visibility: public
---

Building per-agent Talk bots (hermiq#121) hit four failures that ALL passed a
mocked unit suite and only surfaced against a live spreed 24.0.1.

**1. The bot secret must be UNIQUE PER BOT.** `oc_talk_bots_server` carries a
unique index on `secret` ALONE (`talk_bots_server_secret`). Reusing one app-wide
secret across bots installs the FIRST happily and dies on the second with a
duplicate-key violation — so a single-bot test proves nothing. It must also stay
STABLE, because spreed's install is an upsert keyed on **(url, secret)**. Both
properties at once ⇒ derive it: `hash_hmac('sha256', $agentId, $appSecret)`.

**2. `BotUninstallEvent::__construct(secret, url)` — secret FIRST.** The opposite
of `BotInstallEvent(name, secret, url, description, features)` reads natural, so
`(url, secret)` is the easy mistake — and hermiq had shipped it that way. spreed
looks up `url_hash=sha1(secret)` AND `secret=url`, misses, throws
`DoesNotExistException`, and `BotListener::handleBotUninstallEvent()` **swallows
it**. Uninstall had never removed a bot while returning success. 🔑 Verify a
delete by COUNTING ROWS, never by the call's return.

**3. Install and rename are the SAME call.** `handleBotInstallEvent()` is an
upsert: on a (url, secret) hit it calls `setName()`/`update()`. There is no
rename API — `BotService` has none. Renaming REWRITES HISTORY: `MessageParser`
resolves a bot's display name at READ time from the record, scoped to the
conversation. Corollary: uninstalling degrades that agent's past messages to
`<actorId>-bot`, because the conversation-scoped lookup then misses.

**4. Enabling is TWO-SIDED and `BotEnabledEvent` is not the lever.** A bot
installed but not enabled in a room is never invoked for that room. The event
only NOTIFIES an already-enabled bot — spreed's own controller inserts the
`BotConversation` row FIRST, then dispatches. Write the row through
`BotConversationMapper`, then dispatch, in that order.

⚠️ Two OpenRegister traps found in the same run:
- `ObjectEntity::getSchema()` returns the **numeric schema id**, never the slug,
  so `!== 'agent'` is a check that can only be false — silently, on every event.
  And `SchemaMapper::getSlugToIdMap()` cannot disambiguate: this instance has TWO
  schemas slugged `agent` (4365 hermiq, 5060 another app), as it has two slugged
  `conversation` (5018 / 701 pipelinq). Resolve the object's OWN schema AND
  register. See [[or-nested-object-rejects-empty-and-null]].
- OR's API delete is a **SOFT delete**: it does NOT dispatch `ObjectDeletedEvent`
  (only the hard `MagicMapper::delete()` does). The object arrives as an UPDATE
  carrying a `deleted` marker with its fields intact, so a listener reading it as
  an ordinary update happily re-acts on something the user threw away.

🔑🔥 The meta-lesson: every one of these is a path where **the failure and the
no-op look identical**. Related: [[talk-reaction-payload-hybrid-shape-never-worked]],
[[or-deleteobject-is-a-soft-delete]].
