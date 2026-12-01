<template>
	<span class="status-chip" :style="{ borderColor }">{{ label }}</span>
</template>

<script>
export default {
	name: 'StatusChip',
	props: { label: { type: String, default: '' } },
	computed: {
		borderColor() {
			return 'var(--color-border, #dbdbdb)'
		},
	},
}
</script>

<style scoped>
.status-chip {
	color: var(--color-primary-element);
	background: var(--color-primary-element-light, #e6f3fa);
	border: 1px solid var(--color-border, color-mix(in srgb, #000 10%, transparent));
}

.status-chip--preview {
	/* fixed-theme: shows the dark icon variant on every theme */
	background: #1b1b1b;
}

.status-chip .hljs-keyword {
	color: #d73a49;
}
</style>
