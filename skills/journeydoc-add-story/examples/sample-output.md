# Sample story added by `/journeydoc-add-story opencatalogi user "Search the catalogue"`

Three things land in one PR:

## 1. New tutorial page

`tutorials/user/search-the-catalogue.md`

```markdown
---
sidebar_position: 3
---

# Search the catalogue

> Capture target: this page is rendered into the docs site and the
> matching describe() in docs-screenshots.spec.ts produces the
> screenshots inline.

<!-- screenshot: search-the-catalogue-01 -->

Steps:
1. Open the catalogue from the main menu.
2. Type a query in the search bar.
3. Open the first result.

<!-- screenshot: search-the-catalogue-02 -->
```

## 2. New describe()/test() block in the capture spec

Appended to `docs-capture/docs-screenshots.spec.ts`:

```ts
test.describe('Search the catalogue', () => {
    test('captures search-the-catalogue', async ({ page }) => {
        await page.goto('/index.php/apps/opencatalogi');
        await page.getByTestId('catalogue-search-input').fill('demo');
        await captureScreenshot(page, 'search-the-catalogue-01');
        await page.getByTestId('catalogue-result-row-0').click();
        await captureScreenshot(page, 'search-the-catalogue-02');
    });
});
```

## 3. Sidebar entry auto-incremented

`tutorials/user/_category_.json` has its `position` field bumped so
the new page lands after the existing tutorials, never reshuffling
existing order.

The skill never edits content of existing pages — purely additive.
