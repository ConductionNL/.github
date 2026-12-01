<template>
	<div>
		<h2>{{ t('fixture', 'Besluiten') }}</h2>
		<p>{{ t('fixture', 'Taken by {name}', { name }) }}</p>
		<p>{{ n('fixture', '%n target met', '%n targets met', count) }}</p>
	</div>
</template>

<script>
import { t, n } from '@nextcloud/l10n'

export default {
	name: 'DecisionList',
	props: { name: { type: String, default: '' }, count: { type: Number, default: 0 } },
	methods: { t, n },
}
</script>
