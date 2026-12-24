---
name: publiccode-yml-has-no-extension-keys
description: publiccode.yml rejects unknown keys (an NL: country section is a validation ERROR); declare extra facts as a supports entry with a URI id, which validates even in a 0.4 file
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  visibility: public
---
publiccode.yml has no extension mechanism (no `x-` keys). The reference parser libpubliccode (github.com/publiccodeyml/libpubliccode; italia/publiccode-parser-go is unmaintained) decodes with `yaml.DisallowUnknownField()` (parser.go:758), so ANY unknown key is a ValidationError. Only the `IT`/`it` country section exists (v0.go:78), and all country sections are deprecated for 1.0. So `NL: vng: ...` makes the file invalid.

The standard route for an extra fact is `supports: - id: <any valid URI>` (v0.go:44, validator.go:208). A file declaring `publiccodeYmlVersion: "0.4"` is parsed as the latest v0 with only a version warning (parser.go:347), so `supports` validates there too. The Common Ground layer is declared as `supports: - id: https://commonground.nl/cms/view/54476261/5-lagen-model#<layer>` (Hugo's checker #53).

**Why:** on 2026-11-14 the fleet session put an `NL:` block in all 20 apps' publiccode.yml for the five-layer check; caught by reading the parser source. The 19 fleet apps were fixed on development the same day; openregister #10463 had already landed the NL block on main, and the fix is openregister #10470. The fleet session validated all 20 files with the `italia/publiccode-parser-go` docker image (`-no-network`), which also found older errors: invalid categories, softwareType, and dependsOn keys.
**How to apply:** before adding any key to a publiccode.yml, check it against libpubliccode's v0.go struct, not the prose spec. Related: [[commonground-checker-fork]].

**Known exception, Ruben 1 Dec 2026:** ADR-129 (hydra#805, in review) uses an `x-conduction` block (`app`, `kind`, `schemas`) for store items although libpubliccode rejects it; a maintainer called free extensions a "big no-no" (publiccode.yml#259). He wants the fields, or an extension mechanism, proposed upstream first. The harvested session did not weigh the `supports: - id: <URI>` route described above, which does validate; raise it in the ADR-129 review before any repository ships the block.
