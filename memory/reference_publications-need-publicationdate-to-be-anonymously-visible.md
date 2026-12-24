---
name: publications-need-publicationdate-to-be-anonymously-visible
description: OpenCatalogi publications are anonymously readable only via a conditional rule on publicationDate — seeded rows without one are invisible to visitors and perfectly visible to the admin who seeded them
metadata:
  node_type: memory
  type: reference
  originSessionId: 51d38a8e-4c1b-41a0-8de0-911b56dfa310
  modified: 2026-08-20T09:25:00.686Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`lib/Settings/publication_register.json`, `publication` schema:

```json
"read": [
  {"group": "public", "match": {"publicationDate": {"$lte": "$now"}}},
  "authenticated"
]
```

A publication with **no** `publicationDate`, or one dated in the future,
matches no public rule. It is invisible to every anonymous caller.

🔑 **THE SEEDER IS AUTHENTICATED, SO IT READS BACK ITS OWN INVISIBLE ROWS.**
That asymmetry is what makes this cost an hour: the POST succeeds, the object
count is right, `GET /api/objects/<r>/<s>` as admin shows all of them, and the
public portal shows nothing. Nothing in the write path reports a problem.

Measured 2026-08-20: 5 seeded rows, admin saw 7 objects, anonymous
`/api/federation/publications` returned 2 — the 2 the installer had seeded WITH
a date. Adding `publicationDate` made all 7 public.

`status: "published"` is a FIELD and is not the gate. Setting it changes
nothing about visibility.

⚠️ Two more discriminators on the same corpus, both silent:
- `organization` must match the catalog scope (`default_catalog_scope`
  defaults to organisation-based).
- Facet on `themes`, which the schema DECLARES — not `categories`, which
  belongs to the publiccode/software schema. See
  [[an-undeclared-field-is-invisible]] and
  [[counting-facet-buckets-hides-whose-rows-they-are]].

Also on this path: `POST /api/directory` is `@PublicPage`, accepts an
anonymous call, writes nothing (*"User 'Anonymous' does not have permission to
'create' objects in schema 'Listing'"*) and STILL answers
`{"message": "Directory synchronized successfully"}`. Read
`listings_created` / `listings_failed`, never the message.
