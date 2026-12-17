---
name: openregister-cannot-scope-which-properties-a-public-create-may-set
description: "A schema with authorization.create [\"public\"] lets an anonymous caller set EVERY property it declares, including status and assignee fields; readOnly is a documented no-op on create."
metadata:
  node_type: memory
  type: reference
  originSessionId: 741fa9c3-48b2-467d-ab04-59de3374f440
  modified: 2026-09-19T03:18:11.554Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`authorization.create: ["public"]` on an OpenRegister schema is all-or-nothing
over the schema's **properties**. There is no per-property write scoping on the
create path, and `readOnly: true` does not help: `ObjectService::enforceReadOnly()`
says so in its own docblock, **"No-op on CREATE (uuid === null)"**
(openregister `lib/Service/ObjectService.php`, ~line 2169). Verified 2026-09-19
by grepping for `publicCreate|publicWritable|writableBy|createOnly|immutableAfterCreate`
across openregister `lib/` and finding nothing.

**So a browser posting straight at `/apps/openregister/api/objects/<register>/<schema>`
can set any field the schema declares** — a lifecycle `status`, a `handledBy`,
an `assignee`, a `$ref` to another object. It does not error, it stores.

Concretely: pipelinq's website intake could have been posted directly to a
public `enquiry` schema. A visitor could then have sent `status: "converted"`
and dropped their own enquiry out of the sales inbox, or set `handledBy` to a
real user's id. Neither looks like an attack in any log.

🔑 **When a public/anonymous caller must WRITE, put an app endpoint in front of
the schema and whitelist the fields there.** The schema cannot express the
refusal. In pipelinq that is `EnquiryIntakeService::SUBMITTER_FIELDS` behind
`POST /apps/pipelinq/api/enquiry`; the controller hands over
`$this->request->getParams()` whole so there is exactly ONE field list, in the
place that refuses.

Two consequences that bit immediately:
- The endpoint receives RAW request params, so `title[]=a&title[]=b` arrives as
  an array and `(string)$array` is a PHP error, i.e. a 500 from a `#[PublicPage]`
  endpoint. Treat non-scalars as absent.
- Such a whitelist is only real if a test watches it refuse. Widen the list and
  confirm the assertion itself reddens, per [[a-mutation-that-reddens-the-setup-line-proves-nothing]].

This is NOT a pipelinq quirk, it is the OpenRegister create path, so it applies
to every public write the fleet adds. **portaliq's planned `POST /api/traffic`
collector has exactly this shape** and needs the same treatment.

Related: [[a-guard-with-a-full-test-suite-and-no-call-site]] ·
[[name-the-identity-that-made-the-write]] · [[or-gotchas]]
