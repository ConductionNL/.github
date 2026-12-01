<template>
	<CnChartWidget type="bar" :series="[]" />
</template>

<script>
import { CnChartWidget } from '@conduction/nextcloud-vue'

export default {
	name: 'Chart',
	components: { CnChartWidget },
}
</script>
