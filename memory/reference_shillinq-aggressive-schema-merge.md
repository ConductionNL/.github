---
name: shillinq-aggressive-schema-merge
description: shillinq aggressive schema-merge (Order/Contract/Invoice/GL/Project primitives) + reusable OpenRegister allOf/composition techniques
metadata:
  node_type: memory
  type: reference
  originSessionId: a572df6f-ea14-43fa-be45-747ced3c16c9
  hub: or-gotchas
  visibility: public
---

shillinq aggressive schema-merge of the 23 ABSTRACT-INTO menu entries (verdicts in memory/menu-ia-verdicts.json), IMPLEMENTED + live-verified 2026-06-22. User chose AGGRESSIVE merge: 5 primitive families fold distinct schemas into type-discriminated bases, preserving fields as type-namespaced groups (NOT delete — most are legitimately distinct for audit/regulatory reasons).

**Families:** Order/Contract base (relaxed required→[administrationId], `orderType` discriminator booking|sales|purchase|grant|engagement|quote|blanket) + extensions Grant(folds Subsidie)/SalesOrder/PurchaseOrder/Quote/BlanketOrder composed via OR JSON-Schema composition; Payment (folds booking deposit + grant disbursement/reclaim) + OrderLine related objects; ARInvoice.invoiceType (+dunning/writeOff); GLTransaction.journalType (+closing/intercompany); Project costLines/hoursLines (fold Receipt/Mileage/PerDiem/ExpenseClaim); party-dedup Customer/Vendor/Deelnemers. All imported live (ARInvoice 24 rows / GLTransaction 128 rows updated additively; Grant/PO/SalesOrder all_of set; compliance still 277/277). 4 idempotent fold migrations + SetOrderExtensionComposition repair in info.xml. Order workspace manifest (index by orderType + Payments/OrderLines detail). Nav: 117 removals (+20 folded entries collapsed). Commits 6364185e/ec2070a7/8d5417f5/83244d5c.

**KEY OpenRegister TECHNIQUES (critical, reusable):**
1. OR import REJECTS schema-level `allOf` in register fragments → set the `all_of` DB column via a repair step instead; OR then resolves allOf for object storage+validation (extension objects inherit base fields, no stripping — PROVEN).
2. `app:enable` does NOT re-import an EXISTING 0-data schema on version bump → DELETE the empty schema row (only if 0 objects) then re-enable = fresh import.
3. Data-bearing schemas DO update on enable (additive props only).
4. OR strips undeclared object properties → every stored field must be schema-declared.
5. Base schema `required` must be minimal so extensions can use it.
6. Migration repair: currentUser must be an IUser OBJECT not string; `_rbac:false` AND `_multitenancy:false` as NAMED params on reads+writes (config-array keys are ignored); dates ISO date-time.

GOTCHA: env flaky on app:enable (slow/stalls); verify schema state via psql on openregister-postgres (user nextcloud). PENDING: JS build deploy (Order workspace render); the 24 ABSTRACT entries' bespoke-page retirement (pages kept routable); retire dup Subsidie schema. See [[shillinq-manifest-base-wins-and-anglicization]].
