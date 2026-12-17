---
name: well-formed-xml-is-not-schema-valid
description: A dropped `<!--` in appinfo/info.xml still parses, so every local XML reader accepts it; only CI's xmllint --schema against Nextcloud's XSD refuses it.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

Resolving a merge conflict in decidiq's `appinfo/info.xml` lost the opening
`<!--` of a repair step's comment. Its prose became character content inside
`<post-migration>`.

The file still PARSED. Stray text inside an element is WELL-FORMED, so
`xml.dom.minidom.parse()` and every PHP XML reader accept it happily. `xmllint`
is not installed on this workstation, so nothing local disagreed.

CI's `info.xml lint` runs `xmllint --schema` against Nextcloud's XSD, which
declares the block element-only:

    element post-migration: Schemas validity error : Element 'post-migration':
    Character content other than whitespace is not allowed because the content
    type is element-only.

🔑 **`xml.dom.minidom.parse()` is NOT a check on info.xml.** It tests
well-formedness, which is not what CI tests. Guard it with a test instead:
`tests/Unit/AppInfo/RepairStepMarkupContractTest.php` asserts the repair blocks
hold only comments and `<step>` elements, and that `<!--`/`-->` balance.

🔴 **An UNCLOSED comment is the worse version**: it swallows every element after
it, so a repair step silently stops being registered with NO parse error at all.

⚠️ **Trap while diagnosing it.** `info.xml` discusses `<post-migration>` inside
its own comments, so a regex matching the first occurrence of the tag reads from
the COMMENT to the real closing tag and reports that comment's prose as stray
content. I nearly "fixed" a healthy comment. Anchor on the tag alone on its own
line (`^[ \t]*<post-migration>[ \t]*$`).

Related: [[a-conflicting-pr-runs-no-workflows-and-still-shows-green-checks]].
