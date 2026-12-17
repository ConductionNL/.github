---
name: reject-invalid-input-with-a-named-400-never-rewrite-it
description: "Ruben (2026-02-19): never silently change user data such as an invalid email address; return a 400 that names the bad value and why, and show it in the frontend, while lossless normalisation (datetime into a date field) is fine"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: prompts-2026-02.md
  visibility: public
---

Imported Softwarecatalogus contactpersonen had email addresses Nextcloud could not turn into users, which surfaced as a 500. A proposed fix rewrote the addresses. Ruben (2026-02-19): "changing email addresses is bad practice and may lead to errors, instead we should give a bad request error instead of the 500 and make sure the frontend supports that". The error message must contain the bad address and explain why it is invalid. The admin can then correct it and convert the contact into a user (2026-02-21).

Same day, the other side of the line: a `date` property receiving a datetime should be accepted and cast to a date (2026-02-19), because no information the user meant is lost.

**Why:** rewriting a value hides a data problem and can create a wrong identity; a named 400 lets a human fix the source.
**How to apply:** for invalid input return 4xx with the offending value and the reason, wire the message into the UI, and never "correct" identifying data. Only normalise when the conversion is lossless and unambiguous.
