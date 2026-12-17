---
name: a-fake-sender-constant-hides-the-shape-the-real-browser-sends
description: keepiq extension pop-out passed 6 unit tests on a fake POPUP sender without `tab`; the real popped-out window is a tab and the worker refused every message
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

2026-10-03, keepiq#999 (extension popup shell). The worker's `fromExtensionPage(sender)` refused any sender with `sender.tab`. The tests sent every message with the fixture constant `POPUP` (`{id, url, origin}`, no `tab`), so the pop-out flow went green in six unit tests. Live in Chromium, the window opened via `chrome.windows.create({type:'popup'})` IS a tab, so every message was refused and the window never left the loading state. The same check had silently broken the biometric unlock window, which is opened the same way.

The fix: an extension page counts when it is the top frame of its tab (`!sender.tab || sender.frameId === 0`), plus a test that sends the real shape (`tab` + `frameId` 0 is accepted, `frameId` 3 is refused).

**Why:** a fixture constant encodes what the author believed the browser sends; every test built on it inherits the belief. See [[hub_tests-that-cannot-fail]], [[a-listener-test-that-fakes-the-event-hides-a-wrong-accessor]].

**How to apply:** when a feature opens a page a NEW way (window, tab, iframe), write one test with the sender shape that way produces, and drive it live once before merge.
