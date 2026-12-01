<template>
	<VueApexCharts type="bar" :series="[]" />
</template>

<script>
import VueApexCharts from 'vue-apexcharts'

export default {
	name: 'Chart',
	components: { VueApexCharts },
}
</script>
