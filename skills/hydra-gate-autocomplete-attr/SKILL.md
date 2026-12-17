---
name: hydra-gate-autocomplete-attr
description: Detect `input` elements whose `name`, `id`, or `v-model` value matches a well-known autofill category (email, tel, address, password, username, etc.) but which lack an `autocomplete=` attribute. Without it, browser autofill and password managers can't help — and SC 1.3.5 fails because input purpose isn't programmatically identifiable. WCAG 2.2 AA SC 1.3.5 (Identify Input Purpose). Critical for any user-facing intake form on a Dutch government service.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, frontend, a11y, wcag]
---

## Hard rule

If an `<input>` has a `name=` / `id=` / `:name=` / `:id=` / `v-model=` attribute whose value contains any of: `email`, `tel(ephone)`, `phone`, `firstname`, `lastname`, `fullname`, `address`, `street`, `city`, `postal`, `postcode`, `zip`, `country`, `password`, `username`, `organization`, `birthday`, `dob` — then it MUST also have an `autocomplete=` attribute.

Non-text inputs (`type="hidden"` / `"submit"` / `"button"` / `"reset"` / `"image"` / `"file"` / `"checkbox"` / `"radio"` / `"color"` / `"range"`) are skipped.

## Fix action

Use the [WHATWG autocomplete tokens](https://html.spec.whatwg.org/multipage/form-control-infrastructure.html#autofill):

```vue
<input type="email"    name="email"          autocomplete="email" />
<input type="tel"      name="phone"          autocomplete="tel" />
<input type="text"     name="firstname"      autocomplete="given-name" />
<input type="text"     name="lastname"       autocomplete="family-name" />
<input type="text"     name="address"        autocomplete="street-address" />
<input type="text"     name="city"           autocomplete="address-level2" />
<input type="text"     name="postcode"       autocomplete="postal-code" />
<input type="text"     name="country"        autocomplete="country-name" />
<input type="password" name="password"       autocomplete="current-password" />
<input type="password" name="new-password"   autocomplete="new-password" />
<input type="text"     name="username"       autocomplete="username" />
```

## Related orchestrator gate

`scripts/run-hydra-gates.sh` stage `autocomplete-attr` runs the same check at gate index 44.

## Verification

- [examples/pass.log](examples/pass.log)
- [examples/fail.log](examples/fail.log)
