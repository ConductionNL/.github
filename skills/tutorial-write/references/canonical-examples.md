# Canonical examples — pet store as the shared sample domain

Every Conduction academy tutorial that needs a sample domain (schemas, objects, an API to call, a register to seed, fields in a form, a CRUD walk-through) uses the **Pet Store**. Same domain across every tutorial in the academy.

The Pet Store is the OpenAPI / Swagger canonical example. It's familiar to anyone who's read an API tutorial in the last decade — `Pet`, `Store`, `Order`, `Category`. Using it consistently means:

- A reader who finished one tutorial walks into the next already knowing the entities.
- Cross-tutorial examples line up — *"the `Pet` schema from the OpenRegister tutorial is the same one the OpenConnector tutorial calls"* — because they literally are.
- The reader spends their attention on the new mechanic the tutorial teaches, not on parsing a new domain.

## When to use the pet store

| Tutorial needs… | Use pet store? |
|---|---|
| A sample schema | Yes |
| Sample objects to seed a register | Yes |
| An external API to call in a connector example | Yes — `https://petstore.swagger.io/v2` or `https://petstore3.swagger.io/api/v3` |
| A form to model | Yes — the `Pet` create form |
| A list view + detail view example | Yes — `Pets` list + single `Pet` detail |
| A dashboard with KPIs | Yes — pets in stock, orders this week, top categories |
| A workflow / state machine | Yes — `Pet` status (`available` → `pending` → `sold`) |
| A multi-register relationship | Yes — `Pet` (in one register) refers to `Owner` (in another) |
| A real domain the tutorial is specifically about (Woo register, Wiki schema, Hydra spec) | No — use the real domain |
| A truly external example the reader needs to bring (their own org's data) | No — but provide a pet-store fallback alongside |

## The canonical pet-store schemas

Match the OpenAPI 3 pet-store. Don't invent variants.

### `Pet`

```json
{
  "id": 1,
  "name": "doggie",
  "category": { "id": 1, "name": "Dogs" },
  "photoUrls": ["https://example.com/dog.jpg"],
  "tags": [{ "id": 0, "name": "friendly" }],
  "status": "available"
}
```

- `status` enum: `available`, `pending`, `sold`
- `category` is a nested object (use it for "schemas can have related objects" tutorials)
- `tags` is an array of objects (use it for "many-to-many on a Conduction schema" tutorials)

### `Order` (the sample order entity)

```json
{
  "id": 10,
  "petId": 198772,
  "quantity": 7,
  "shipDate": "2026-04-19T18:14:14.453Z",
  "status": "approved",
  "complete": true
}
```

- `status` enum: `placed`, `approved`, `delivered`

### `Category`

```json
{ "id": 1, "name": "Dogs" }
```

### `Tag`

```json
{ "id": 0, "name": "friendly" }
```

### `User` (rarely needed; use only if the tutorial demonstrates user accounts)

```json
{
  "id": 10,
  "username": "theUser",
  "firstName": "John",
  "lastName": "James",
  "email": "john@email.com",
  "password": "12345",
  "phone": "12345",
  "userStatus": 1
}
```

## The canonical pet-store API endpoints

If the tutorial calls an external API, use the live swagger pet-store:

- `https://petstore3.swagger.io/api/v3` (OpenAPI 3, the current canonical)
- Fallback: `https://petstore.swagger.io/v2` (Swagger 2.0; still up, sometimes friendlier for legacy clients)

Common endpoints:

| Method | Path | What it does |
|---|---|---|
| `GET` | `/pet/findByStatus?status=available` | List available pets |
| `GET` | `/pet/{petId}` | Get one pet |
| `POST` | `/pet` | Create a pet |
| `PUT` | `/pet` | Update a pet |
| `DELETE` | `/pet/{petId}` | Delete a pet |
| `POST` | `/store/order` | Place an order |
| `GET` | `/store/order/{orderId}` | Get an order |
| `GET` | `/store/inventory` | Stock counts per status (great for dashboard tutorials) |

## How to use it in a tutorial

Pattern: introduce the pet store once, in the opening, with a short line. Don't re-explain it in every step.

> *We'll model a small pet store across this tutorial: pets, categories, and orders. The pet-store domain is the OpenAPI canonical example, so if you've read other Conduction tutorials you'll already know the entities.*

Then proceed. Schema names, sample data, API URLs — all pet store. No mixing.

## When NOT to use the pet store

Two cases.

**The tutorial is specifically about a real Conduction domain.** A "set up a Woo register" tutorial uses Woo schemas. A "publish your software catalog entry" tutorial uses the SoftwareCatalogus entity. A "deploy hydra" tutorial doesn't have a sample-data layer at all. Don't crowbar the pet store into a real-domain tutorial — it confuses the reader who came here to learn the real domain.

**The reader brings their own data.** A "connect your CRM" tutorial uses the reader's CRM as the example, with the pet store only as a fallback for "if you don't have a CRM, here's a pet-store endpoint you can hit instead."

## Cross-link convention

When one tutorial seeds the pet store and a later tutorial uses what was seeded, cross-link explicitly:

```mdx
:::tip Recommended first
[Set up the pet-store register in OpenRegister](/academy/REPLACE-WITH-SEED-TUTORIAL-SLUG)
:::
```

This is how the pet store earns its keep across the academy — tutorials chain naturally because the data is already there.
