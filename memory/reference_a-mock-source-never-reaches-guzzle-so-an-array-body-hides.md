---
name: a-mock-source-never-reaches-guzzle-so-an-array-body-hides
description: "Two outbound transports passed an array as Guzzle's body option and every real send failed, while tests and demos passed because the mock source or gateway never makes an HTTP request (openregister#4408, integriq#2574)."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

Found live in Oct 2026, twice in a week:
- **openregister `ExternalIntegrationRouter`** (fixed in #4408): real SMS sends through integriq got 502. Guzzle refuses an array `body` ("Passing in the body request option as an array"), and the router also joined the source location and path with no slash (`http://fake:8000messages`).
- **integriq gateway transport** (fixed in #2574): the same array body, so no Postex, CORV, GGK or WKPB letter had ever actually left.

Both passed unit tests and demos because the mock sources and seeded mock gateways answer in-process and never hand the request to Guzzle. Only a send to a real HTTP endpoint (a fake provider container or a local file server) exercised the client.

**How to apply:** for any outbound integration, the live proof must use a fake provider reached over real HTTP, never the mock source. Grep transports for `'body' =>` given an array (use `json` or `form_params`) and for string concatenation of base URL and path.

Related: [[a-write-without-a-session-is-refused-by-openregister-and-the-endpoint-still-answers-success]] [[the-instrument-answers-about-something-adjacent]]
