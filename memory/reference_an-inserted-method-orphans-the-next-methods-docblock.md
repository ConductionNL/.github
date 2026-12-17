---
name: an-inserted-method-orphans-the-next-methods-docblock
description: Inserting a method above an existing one leaves the existing one's docblock attached to the NEW method; it happened three times in one branch, and fixing one pair does not fix the others.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  visibility: public
---

Writing a new method **above** an existing one, by pasting `/** … */ + function`
in front of the existing docblock, leaves the file reading as:

```php
/** docblock for the OLD method */
public function newMethod() { … }     // ← wears the old method's docs

public function oldMethod() { … }     // ← now has none
```

Every symptom points at the NEW method: it is the one with a mismatched docblock.
The phpcs error is on the OLD one (`Missing doc comment for function oldMethod()`),
several lines further down, which is why it reads as unrelated pre-existing debt.

⚠️ **It recurs per insertion site.** In one dossiq branch it happened three times —
`MilestoneController::progress()`, `MilestoneRepository::findRecords()`,
`MilestoneService::getCaseProgress()` — and I fixed them one CI round each, because
each time I treated it as a one-off. When you hit it once, grep the whole branch:

```bash
git diff origin/development...HEAD --name-only -- lib/ | xargs -r \
  ./vendor/bin/phpcs --standard=phpcs.xml --runtime-set ignore_warnings_on_exit 1
```

🔑 Recover the lost docblock from git rather than rewriting it —
`git show origin/development:<file> | grep -B 16 'function oldMethod'` — so the
`@spec` tag and param wording stay whatever the spec pass agreed.

Related: [[verifying-a-linter-by-its-tail-reads-the-last-two-files]] is why I did
not catch the second and third locally.

## 2026-09-02: it is the ANCHOR CHOICE, and it recurs in non-PHP too

Three more in one branch (buildiq#653), all the same root cause: I anchored a
scripted insert on the **signature line** of the thing that follows.

```python
s.replace("class ApprovalChainMapper {", MY_BLOCK + "class ApprovalChainMapper {")
s.replace("private function loadSchema(...) {", MY_BLOCK + "private function loadSchema(...) {")
```

A signature is preceded by its OWN docblock, so inserting before the signature
puts your block *between* them. The victim's docblock now documents YOUR code.

🔑 **Anchor on the docblock opening, or on the guard that encloses it** — the
first line of the whole unit, never the signature:

```python
i = s.index(sig)
j = s.rindex("\t/**", 0, i)   # walk back to ITS docblock
s = s[:j] + block + s[j:]
```

🔴 **`php -l` passes every time.** The result is valid PHP — a docblock is a
comment. All three were caught only by phpcs *line numbers*
("Missing doc comment for function loadSchema()", "Inline doc block comments are
not allowed"), and one only after CI. `node --check` / `python -c compile` have
the same blind spot for JS/Python.

🔑 **Cheapest reliable check after any scripted insert:** run the linter and
diff its finding COUNT against a `git stash` baseline. A count that moved by ±1
in a file you thought you only appended to is the tell. See
[[verifying-a-linter-by-its-tail-reads-the-last-two-files]].
