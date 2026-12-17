---
name: a-mispositioned-eslint-disable-hid-an-xss
description: "An eslint-disable-next-line one line too high silently disabled nothing, and the v-html XSS it was \"suppressing\" was real — the header claimed sanitisation that no code performed."
metadata:
  node_type: memory
  type: reference
  originSessionId: c87985f6-fc3c-4c6e-a61f-2104225cda68
  modified: 2026-08-31T08:37:32.799Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **AN `eslint-disable-next-line` ONE LINE OFF SUPPRESSES NOTHING — AND THE COMMENT ITSELF READS AS "REVIEWED, ACCEPTED".** Two failures stack: the rule keeps firing (so the finding sits unread in a warning backlog), and any human skimming the file sees a deliberate-looking suppression and moves on.

Measured 2026-08-31 on pipelinq's `XWikiArticleViewer.vue`:

```vue
<!-- eslint-disable-next-line vue/no-v-html -->   ← covers the NEXT line only
<div
    class="xwiki-article-viewer__content"
    v-html="store.currentArticle.content" />      ← violation reported HERE
```

A multi-line tag pushes the flagged attribute past the one line the directive covers. Fix: put the attribute on the tag's first line, so `disable-next-line` actually lands on it.

🔑 **The finding underneath was real.** The component's own header said it *"displays sanitised content via v-html"*. Nothing sanitised it — `grep -n "sanitiz\|strip_tags\|purif" lib/Service/XWikiService.php lib/Controller/XWikiController.php` returned **nothing**. Remote HTML from whatever xWiki an admin configured reached `v-html` raw. **A prose claim of sanitisation is not sanitisation; grep for the call.**

⚠️ **DOMPurify's default export differs by entry point.** `require('dompurify')` in Node returns a **factory** (`typeof === 'function'`, no `.sanitize`), which makes a Node smoke-test look broken when the code is fine. The `module` entry webpack bundles (`dist/purify.es.mjs`) ends with `var purify = createDOMPurify(); export { purify as default }` — an **instance**. Verify by reading the entry the bundler uses, not by `require`-ing it.

See also [[would-the-instrument-say-the-same-thing-if-it-were-broken]] and [[a-gate-finding-is-a-question-not-an-instruction]].
