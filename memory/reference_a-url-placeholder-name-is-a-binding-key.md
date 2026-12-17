---
name: a-url-placeholder-name-is-a-binding-key
description: "Nextcloud binds controller args by PARAMETER NAME, so a renamed method param with an un-renamed {placeholder} makes the route answer HTTP 400 forever — and gate-6 route-reachability cannot see it"
metadata:
  node_type: memory
  type: reference
  originSessionId: b5845b0e-9b9b-45b4-a159-6893faf447c0
  modified: 2026-08-24T09:31:03.076Z
  hub: hub_blast-radius
  visibility: public
---

🔴🔥 **A `{placeholder}` in a Nextcloud route URL is the BINDING KEY, not decoration.** The Dispatcher resolves a controller argument by NAME (`$this->request->getParam($param, $default)`), never by position. A route declaring `{voorstelId}` against a method signing `string $proposalId` binds null, the non-nullable typehint throws a TypeError, and the framework answers **HTTP 400 with an empty body** — for any input, on every call, forever.

Found in dossiq 2026-08-24: **nine endpoints** in this state, all left behind by the Dutch→English vocabulary sweep, which renamed the method parameters and not the URLs.

```
parafeerRoute#start/completeStep/skipStep/addStep   {voorstelId}     vs $proposalId
voorstelBesluit#registerBesluit                     {voorstelId}     vs $proposalId
subsidie#finalizeVaststelling                       {vaststellingId} vs $determinationId
subsidie#signBeschikking / publishBeschikking       {beschikkingId}  vs $decisionId
caseRelation#destroy                                {aardRelatie}    vs $natureRelationship
```

🔑 **NO existing check could see it.** The route exists. The controller exists. The method exists. **gate-6 (route-reachability) verifies exactly those three facts and passes.** Only the NAMES disagreed, and nothing compared them. A caller reads a bare 400 as "my request was malformed".

**The guard**: `tests/Unit/AppInfo/RoutePlaceholderBindingTest.php` — reflect over every declared route and assert each required, non-nullable parameter of its target method is named by a placeholder in the URL. Written for the five found by hand, it **immediately found four more**, all confirmed dead against the live instance. That is the argument for writing the check rather than fixing the instances.

⚠️ **Verify by calling the endpoint, not by reading.** A blank `400` is the signature. After a fix, every one of the nine returned a DOMAIN answer about the bogus id sent ("Voorstel niet toegankelijk", "Geldig stapnummer is vereist", `access_denied`) — that is the proof the method body finally runs.

🔴 **A duplicate route `name` is worse: it takes the WHOLE app down.** `['name' => 'api#write']` twice (POST + PUT) collides on the route identifier, and it does not fail at the duplicate — it throws while the table is built. Measured on decidiq: the entire `/api/v1` surface answered 500, including endpoints the change never touched, **while the app still reported itself enabled**. Split into two names (`api#create` / `api#update`).

Related: [[the-app-id-channel-inventory]] · [[one-tool-green-is-not-the-migration-verified]]
