#!/usr/bin/env node
// SPDX-License-Identifier: EUPL-1.2
//
// check_navigation_budget.js — gate-130 (navigation-budget) checker.
//
// Implements ADR-126 "App navigation and chrome", Decision 6: the main menu
// stays small.
//
//   * At most six top-level entries in the main menu, aiming for four,
//     counted on the EFFECTIVE manifest (after fragments and menu-layout.json).
//   * Captions (`type: "caption"`) do not count.
//   * The landing dashboard and one personal surface do not count. The
//     personal surface routes to a `type: "dashboard"` page and has children.
//   * Depth is at most two levels: a top-level entry and its children.
//
// WHAT COUNTS AS THE LANDING DASHBOARD.
// -------------------------------------
// The top-level entry whose page is routed at "/", which is where the app
// opens. An app whose landing page lives elsewhere (humaniq opens on
// /dashboard) falls back to the first top-level entry, in rendered order,
// whose page is a `type: "dashboard"` without children.
//
// WHAT THIS GATE CANNOT SEE.
// --------------------------
// Decision 6 also says a top-level entry names a domain, never a role, record
// type, lifecycle stage or single tool, and that a seventh entry needs an
// amendment to the app's own architecture record. Neither is readable from a
// manifest. Nor is "caller-scoped" on the personal surface: any dashboard
// with children qualifies, and only one is exempt.
//
// START LEVEL. ADR-126 Decision 12: a warning first, then a ratchet. The
// checker reports; the runner decides WARN or FAIL
// (HYDRA_GATE_NAVIGATION_BUDGET_BLOCKING=1 is the per-repo promotion).
//
// Usage:
//   node scripts/lib/check_navigation_budget.js [--app-dir DIR]
//
// Output: findings to stderr as `at <path>: <message>`, a census line
// `navigation-budget: N top-level ...` on every run, and a terminal
// `[navigation-budget] top-level=N budget=6 depth=D findings=K` marker.
//
// Exit codes:
//   0 — within budget, or the app renders no manifest-driven UI
//   1 — at least one finding
//   2 — checker misconfiguration (vendored builder missing)

'use strict'

const path = require('path')

let builder
try {
	builder = require('./build_effective_manifest.js')
} catch (e) {
	console.error(`[check_navigation_budget] vendored builder missing next to this helper (${e.message}) — gate misconfiguration`)
	process.exit(2)
}

const BUDGET = 6
const AIM = 4
const MAX_DEPTH = 2

let APP_DIR = process.cwd()
{
	const argv = process.argv.slice(2)
	for (let i = 0; i < argv.length; i++) {
		if (argv[i] === '--app-dir' && argv[i + 1]) { APP_DIR = path.resolve(argv[++i]); continue }
	}
}
const rel = path.relative(process.cwd(), APP_DIR) || '.'

let manifest
try {
	const assembled = builder.assembleFromDir(APP_DIR)
	manifest = (assembled && assembled.manifest) ? assembled.manifest : assembled
} catch (e) {
	console.error(`at ${rel}: could not assemble the effective manifest (${e.message})`)
	console.log('[navigation-budget] top-level=0 budget=6 depth=0 findings=1')
	process.exit(1)
}

const pages = Array.isArray(manifest && manifest.pages) ? manifest.pages : []
const menu = Array.isArray(manifest && manifest.menu) ? manifest.menu : []

// ADR-126 Decision 11: an app with no pages renders no manifest-driven UI.
if (pages.length === 0) {
	console.error(`at ${rel}: NOT APPLICABLE — the effective manifest declares no pages (ADR-126 Decision 11), so there is no main menu to count. Nothing was inspected.`)
	console.log('[navigation-budget] top-level=0 budget=6 depth=0 findings=0')
	process.exit(0)
}

const pageById = new Map()
for (const p of pages) {
	if (p && p.id) { pageById.set(p.id, p) }
}

/**
 * Order two menu entries the way CnAppNav does: entries with a numeric
 * `order` first, ascending; entries without one last, in manifest order.
 *
 * @param {object} a First entry.
 * @param {object} b Second entry.
 * @return {number} Comparator result.
 */
function byManifestOrder(a, b) {
	const aHas = typeof a.order === 'number'
	const bHas = typeof b.order === 'number'
	if (aHas && !bHas) { return -1 }
	if (!aHas && bHas) { return 1 }
	if (!aHas && !bHas) { return 0 }
	return a.order - b.order
}

/**
 * An entry's children, under either key the manifest allows.
 *
 * @param {object} node A menu entry.
 * @return {Array<object>} Its children.
 */
function childrenOf(node) {
	const out = []
	for (const key of ['children', 'items']) {
		if (Array.isArray(node[key])) { out.push(...node[key].filter((c) => c && typeof c === 'object')) }
	}
	return out
}

/**
 * A short name for an entry in a diagnostic.
 *
 * @param {object} node A menu entry.
 * @return {string} Its id, label or a placeholder.
 */
function nameOf(node) {
	return String(node.id || node.label || '?')
}

const top = menu
	.filter((n) => n && typeof n === 'object')
	.map((node, i) => ({ node, i }))
	.sort((a, b) => byManifestOrder(a.node, b.node) || a.i - b.i)
	.map(({ node }) => node)
	.filter((n) => (typeof n.section === 'string' && n.section ? n.section : 'main') === 'main')

const items = top.filter((n) => n.type !== 'caption')
const captions = top.length - items.length
const page = (n) => (n.route && pageById.get(n.route)) || null
const isDashboard = (n) => page(n) !== null && page(n).type === 'dashboard'

const landing = items.find((n) => page(n) !== null && typeof page(n).route === 'string' && page(n).route.replace(/\/+$/, '') === '')
	|| items.find((n) => isDashboard(n) && childrenOf(n).length === 0)
	|| null
const personal = items.find((n) => n !== landing && isDashboard(n) && childrenOf(n).length > 0) || null
const counted = items.filter((n) => n !== landing && n !== personal)

/**
 * The deepest entries under a node, as paths.
 *
 * @param {object} node A menu entry.
 * @param {Array<string>} trail Names of its ancestors.
 * @return {Array<Array<string>>} Every root-to-leaf path through the node.
 */
function paths(node, trail = []) {
	const here = trail.concat([nameOf(node)])
	const kids = childrenOf(node)
	if (kids.length === 0) { return [here] }
	return kids.flatMap((k) => paths(k, here))
}

const allPaths = top.flatMap((n) => paths(n))
const depth = allPaths.reduce((max, p) => Math.max(max, p.length), 0)
const tooDeep = allPaths.filter((p) => p.length > MAX_DEPTH)

const findings = []
if (counted.length > BUDGET) {
	findings.push(`${counted.length} top-level main entries, over the budget of ${BUDGET} (ADR-126 Decision 6, aim ${AIM}): ${counted.map(nameOf).join(', ')}. Group them by domain, or collapse a group into a landing page of cards. A seventh entry needs an amendment to the app's own architecture record.`)
}
for (const p of tooDeep) {
	findings.push(`menu depth ${p.length} at ${p.join(' > ')}, over the maximum of ${MAX_DEPTH} (ADR-126 Decision 6). Collapse the deep group into a landing page of cards.`)
}

for (const f of findings) {
	console.error(`at ${rel}: ${f}`)
}

const exempt = [landing && `landing ${nameOf(landing)}`, personal && `personal ${nameOf(personal)}`].filter(Boolean)
console.error(`at ${rel}: navigation-budget: ${counted.length} top-level main entries (budget ${BUDGET}, aim ${AIM}; not counted: ${exempt.length ? exempt.join(', ') : 'none'}${captions ? `, ${captions} caption(s)` : ''}); depth ${depth} (max ${MAX_DEPTH}).`)
console.log(`[navigation-budget] top-level=${counted.length} budget=${BUDGET} depth=${depth} findings=${findings.length}`)
process.exit(findings.length > 0 ? 1 : 0)
