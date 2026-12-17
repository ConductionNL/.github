---
name: a-test-directory-that-differs-only-by-case-is-never-collected
description: "phpunit.xml collecting ./tests/unit does not collect ./tests/Unit on a case-sensitive filesystem, so a whole directory of green tests silently never runs"
metadata:
  node_type: memory
  type: reference
  originSessionId: 80d88ba7-0991-4ca5-968d-f77a146e7621
  modified: 2026-09-01T21:15:06.219Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

**2026-09-01.** larpinq and filinq each carried BOTH `tests/unit` and `tests/Unit`. `phpunit.xml` names only the lowercase one:

```xml
<testsuite name="Unit Tests"><directory>./tests/unit</directory></testsuite>
```

On WSL/ext4 and on the CI runner those are two different directories, so everything under the capitalised one is **never collected**. Nothing reports it. There is no error, no skip and no warning: the count is simply smaller than the tree.

- **larpinq**: `tests/Unit/Service/DemoDataServiceTest.php`, 7 tests, never run. Collected 239 → 246.
- **filinq**: `tests/Unit/Controller/SetupControllerTest.php` + `tests/Unit/Service/DemoDataServiceTest.php`, 12 tests, never run. Collected 1755 → 1767.

🔑 **The count is the instrument.** `phpunit --list-tests | grep -c ' - '` before and after; a directory that contributes nothing to that number is not collected, whatever it contains.

```bash
# every app carrying both spellings
gh api "repos/{o}/{r}/contents/tests?ref=development" --jq '[.[]|select(.type=="dir")|.name]|join(",")'
# and whether the config names the one the tests are in
gh api "repos/{o}/{r}/contents/phpunit.xml?ref=development" --jq .content | base64 -d | grep -oE '<directory[^>]*>[^<]+'
```

Measured across all 21 fleet apps: 11 carry both spellings, but only these two configure one spelling while tests live in the other. The other nine either name both or name the one their tests are in, so **the two-directory smell is not the defect** — the mismatch between config and content is.

⚠️ **RESCUING A DEAD TEST DIRECTORY CAN REDDEN THE BRANCH, AND THAT IS THE POINT.** Six of filinq's twelve errored the moment they were collected:

> Trying to configure method `getAppPath` which cannot be configured because it does not exist, has not been specified, is final, or is static

`tests/stubs/NextcloudStubs.php` declared `IAppManager` with four methods and stopped; OCP's real interface also declares `getAppPath`, which the test mocks. **A stub SHORTER than the interface it stands in for does not fail where it is short** — PHPUnit refuses to configure the missing method and the test errors far from the omission, so it reads as a broken test rather than a stub gap. The test was right the whole time. Same family as [[addmethods-invents-the-method-so-the-test-cannot-fail]] and [[a-test-stub-without-__call-answers-only-what-it-declares]], from the opposite direction: `addMethods` invents a method the class lacks, this omits one the interface has.

So run the rescued files BEFORE moving them, and budget for fixing what they surface. Moving first and pushing would have turned filinq's `development` red.

Related: [[hub_tests-that-cannot-fail]], [[eslint-src-never-linted-tests-and-scripts]] (the same shape in the JS toolchain: a linter pointed at `src` while `tests/` and `scripts/` held ~3,900 unreported errors).
