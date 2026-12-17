---
name: a-403-body-parsed-as-empty-success
description: "I read a 403 Forbidden as 'the feature returned nothing' for several debugging steps — d.get('pages', []) on {\"error\":\"Forbidden\"} prints an empty success"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-02T23:41:52.447Z
  hub: hub_quality-gates-and-ci-verdicts
  visibility: public
---

Verifying a sharing feature, my probe was:

```python
d = json.loads(body); print('pages:', d.get('pages', []))
```

The recipient was getting **HTTP 403** with body `{"error": "Forbidden"}`. The
probe printed `pages: []` — identical to a successful-but-empty manifest. I then
spent several steps instrumenting the *query* logic, which was never reached,
because the request was refused at the authorization guard.

🔑🔥 **Always print the STATUS CODE in an API probe, not just the parsed field.**
`curl -w '\nHTTP=%{http_code}'` and assert on it. A `.get(key, default)` against
an error body manufactures the exact reading you were hoping to disprove.

🔑 The tell I ignored: the *owner's* request also returned `pages: []` at first,
and I treated both zeros as the same phenomenon. They were two different bugs (a
wrong filter shape, and an authorization denial) that rendered identically.

🔑 A refusal and an empty result are the SAME SHAPE for any probe that reads only
the payload — this is the HTTP sibling of "a query that can't match looks exactly
like a true zero" and of [[or-deleteobject-is-a-soft-delete]].

⚠️ Related instance gotcha found in the same session: **opcache is ON for the web
SAPI with `revalidate_freq=60`, while `php -r 'opcache_get_status()'` on the CLI
reports it disabled.** So a `docker cp`'d PHP file can take up to 60s to take
effect and the CLI check LIES about whether caching is in play. `docker restart
<container>` is the reliable reset. This is the PHP analogue of
[[api-green-is-not-ui-green]]'s "docker cp JS does not change NC `?v=`".

Related: [[fixture-shaped-like-the-code-cannot-catch-shape-drift]],
[[or-metadata-filters-must-be-nested-under-self]].
