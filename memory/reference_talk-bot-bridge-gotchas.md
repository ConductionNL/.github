---
name: talk-bot-bridge-gotchas
description: "Nextcloud Talk in-process bot bridge: object.content is a JSON envelope not text, bg jobs have no session (Anonymous RBAC refusal), and event-driven != async in NC"
metadata:
  node_type: memory
  type: reference
  originSessionId: 69f33e9f-af59-453e-b772-aa827699d983
  modified: 2026-07-28T15:27:26.271Z
  hub: hub_platform
  visibility: public
---

Building hermiq's Talk chat bridge (PR ConductionNL/hermiq#62, 2026-07-28) against **spreed 24.0.1**.

## The bot API is in-process — no webhook needed

`occ talk:bot:install <name> <secret> <url>` where url = **`nextcloudapp://<appid>`**
(`Bot::URL_APP_PREFIX`). For that scheme spreed dispatches `BotInvokeEvent` **in-process**
(`BotService::invokeBots`) — no callback URL, no HMAC, no egress, no 5s HTTP timeout.
An app can **self-register** by dispatching `BotInstallEvent(name, secret, url, desc, features)`;
`BotListener` sets `urlHash = sha1($url)`. Features are bits: WEBHOOK 1, RESPONSE 2, EVENT 4,
REACTION 8 (EVENT is what makes it dispatch at all). Bot actor for posting =
`'bot-'.sha1($url)` with actorType `'bots'` via `ChatManager::sendMessage($room, null, ...)`.
Uninstall stops all inbound dispatch with no code change — the rollback lever.

## 🔥 `object.content` is NOT the message text

`ActivityPubHelper::generateNote()` sets it to `json_encode(['message'=>…,'parameters'=>…])`.
Passing it straight through fed the agent a **JSON blob as its prompt**. Decode and take
`['message']`; substitute `{mention-*}` placeholders from `parameters[*]['name']`.

## 🔥 A background job carries NO session → "Anonymous" RBAC refusal

`QueuedJob` runs with no user, so every OpenRegister write is attributed to `Anonymous` and
refused (`User 'Anonymous' does not have permission to 'create' objects in schema 'Message'`) —
the turn dies before the model. Fix = impersonate: `$prior = $userSession->getUser();
$userSession->setUser($user); … finally { $userSession->setUser($prior); }` (the pattern
`ScheduleService` already uses). Impersonate the **speaker**, which also makes context files and
credentials resolve per speaker.

## 🔥 "Event-driven" ≠ async in Nextcloud

`IEventDispatcher` is **synchronous** — listeners run in the same request, so swapping a queue
for an event puts the LLM call back in the sender's request. The real async seam is
`OCP\TaskProcessing`, and the distinction that matters is in `Manager::scheduleTask()`:
- `ISynchronousProvider` → `jobList->add(SynchronousBackgroundJob::class)` = **the same cron
  tick**, just more indirection. hermiq's existing providers are all this kind.
- `ITriggerableProvider` → `trigger()` called **in-request**; the worker then pulls out-of-band.
Only the triggerable kind is faster. `ITriggerableProvider` is **absent from the pinned
`nextcloud/ocp`** though present in NC 34 runtime → reference it by string + `is_a()`, not
`instanceof`, or psalm/phpstan fail and older NC breaks.

Also: `BotService::afterChatMessageSent` is a plain **synchronous** listener (spreed
`Application.php:216`); the webhook variant caps at 5s. Never call an engine from a bot listener.

## Conversation tags = Talk's room grouping (spreed 24+)

`oc_talk_conversation_tags` (per **user**: user_id/name/sort_order/collapsed/type, unique on
`(user_id,type,name)`) + `oc_talk_attendees.tag_ids`. API: `ConversationTagService::createTag/
getTags`, `ParticipantService::assignConversationToTags($participant, $tagIds)`,
OCS `RoomController::assignTags`. ⚠️ **assignTags takes the FULL list** — `assignTags([])`
unassigns everything, so a blind write **destroys every tag the user had on that room**.
Read-modify-write is mandatory. There is no shared tag: grouping a group room writes into every
participant's own sidebar.

See [[or-nested-dotpath-filters-return-zero]] for why the room↔session binding key must
be a top-level property. Related: [[dev-container-topology]], [[no-branch-switch]].
