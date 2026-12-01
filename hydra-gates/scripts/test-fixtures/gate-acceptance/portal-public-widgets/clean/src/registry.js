import { registerDashboardWidget } from '@conduction/nextcloud-vue'
import HeroBlock from './HeroBlock.vue'
import CasesBlock from './CasesBlock.vue'

registerDashboardWidget('hero', { renderer: HeroBlock, displayName: 'Hero', public: true })
registerDashboardWidget('nlCases', { renderer: CasesBlock, displayName: 'Cases', defaultContent: { public: false }, public: true })
