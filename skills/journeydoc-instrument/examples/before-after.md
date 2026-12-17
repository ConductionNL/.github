# Sample before/after diff for `/journeydoc-instrument src/views/RegisterIndex.vue`

The skill audits one Vue file, proposes additive `data-testid` attributes for the elements the capture spec needs to target, asks the human to confirm, applies, then runs vitest. Purely additive — no behaviour change, no styling impact.

## Before

```vue
<template>
    <NcAppContent>
        <NcButton @click="openCreate">
            {{ t('opencatalogi', 'Create register') }}
        </NcButton>
        <NcSelect v-model="filter"
                  :options="filterOptions"
                  input-label="Filter by status" />
        <CnDataTable :rows="registers" />
    </NcAppContent>
</template>
```

## After (applied)

```vue
<template>
    <NcAppContent data-testid="register-index-root">
        <NcButton data-testid="register-index-create-button"
                  @click="openCreate">
            {{ t('opencatalogi', 'Create register') }}
        </NcButton>
        <NcSelect v-model="filter"
                  data-testid="register-index-filter-select"
                  :options="filterOptions"
                  input-label="Filter by status" />
        <CnDataTable data-testid="register-index-table"
                     :rows="registers" />
    </NcAppContent>
</template>
```

## Naming contract

`data-testid="<scope>-<element>"` — scope is the page/component
slug (`register-index`), element is the role (`create-button`,
`filter-select`, `table`, `root`). One scope per file. The capture
spec targets these selectors via `page.getByTestId('register-index-create-button')`.

## Verification

After applying, the skill runs `npm run test` (vitest) in the app
directory. A green run proves nothing regressed — the attributes
are inert to runtime behaviour and existing tests still pass.
