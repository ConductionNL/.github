#!/usr/bin/env node
// SPDX-License-Identifier: EUPL-1.2
//
// check_app_chrome.js — gate-107 (app-chrome) checker.
//
// Implements ADR-126 "App navigation and chrome", Decisions 2, 3, 5 and 11,
// which replace ADR-114 and ADR-110 Decision 4.
//
// The bottom-left of every Conduction app has two places:
//
//   footer    Documentation only        an href to the app's docs site
//   settings  the Advanced foldout, in this order:
//               1 Personal settings     drawn by CnAppNav
//               2 Admin settings        drawn by CnAppNav, admins only
//               3 Store                 type: "store"
//               4 Reports               type: "reports"
//               5 Features & roadmap    type: "roadmap"
//               6 Flows                 type: "flows" (or an index over `flows`)
//
// CnAppNav draws Personal settings and Admin settings itself, always first,
// and no app declares them (Decision 3). The app declares Documentation and
// the last four rows of the foldout, and this gate judges the order of those
// four only: the shell entries are not in the manifest. Flows sits under Advanced in every
// app: the main-menu exceptions for openregister, hermiq and integriq end.
// No menu entry carries `action: "replay-walkthrough"`: the replay lives in the
// Personal settings modal (Decision 5).
//
// WHY A GATE, WHEN FOUR OTHERS ALREADY READ THIS MENU.
// ----------------------------------------------------
// Because every one of them is presence-blind. gate-60 validates the ICON on
// an entry that exists. gate-62 and gate-63 judge the NAMES of entries that
// exist. gate-104 answers NOT APPLICABLE when there is no reports page.
// gate-53 checks a declared entry RESOLVES, which cannot ask why an entry was
// never declared.
//
// DETECTION IS STRUCTURAL, NEVER BY LABEL.
// ----------------------------------------
// A label is not a reliable key. launchpad and humaniq ship i18n KEYS as
// labels ("launchpad.menu.dashboards"), dossiq's Reports entry has the id
// "AnalyticsGroup", and any of them may be translated. So four of the five
// items are resolved by following `entry.route` to a page, and that page
// counts when EITHER its `type` is the canonical one OR its `route` is the
// canonical path (see isSurface; ADR-126 Decision 3 says the same). Only
// Documentation has no page behind it, so it is matched on id/label.
//
// THE MENU WALK DESCENDS INTO children[], AND A CHILD RENDERS WHERE ITS
// PARENT RENDERS.
// ----------------------------------------------------------------------
// ADR-110's own fleet audit walked only top-level `menu[]` entries and read
// integriq's nested Flows as absent. CnAppNav splits the menu into sections at
// the top level, so a child without its own `section` sits wherever its parent
// sits.
//
// THE MOVE IS A RATCHET (ADR-126 Consequences).
// ---------------------------------------------
// On the day ADR-126 lands every app still has Store and Features & roadmap in
// the footer, three apps keep Flows in main, and one ships a Restart tutorial
// entry. Blocking on that would red the fleet for following the previous ADR.
// So the OLD placement is a warning, counted on every run, and the NEW
// placement passes immediately. ADVANCED_MOVE_IS_BLOCKING is the one-line
// promotion once the apps have moved. What was already blocking stays
// blocking: a missing item, an item in a section neither ADR ever allowed,
// Reports outside the foldout, Documentation outside the footer, and a
// hand-rolled Admin settings link.
//
// Usage:
//   node scripts/lib/check_app_chrome.js [--app-dir DIR]
//     --app-dir DIR    app repo root (default: CWD).
//
// Output: human diagnostics to stderr as `at <path>: <message>`; a JSON
// findings line and a JSON summary line to stdout; a terminal
// `[app-chrome] findings=N warnings=M` marker on every completed run, so the
// wrapper can tell "ran and found N" from "did not finish".
//
// Exit codes:
//   0 — no blocking findings, or the app renders no manifest-driven UI
//   1 — at least one blocking finding
//   2 — checker misconfiguration (vendored builder missing)

'use strict'

const fs = require('fs')
const path = require('path')

let builder
try {
	builder = require('./build_effective_manifest.js')
} catch (e) {
	console.error(`[check_app_chrome] vendored builder missing next to this helper (${e.message}) — gate misconfiguration`)
	process.exit(2)
}

// --- the ratchet -------------------------------------------------------------
// Store and Reports were promoted to blocking once their rollouts landed
// (2026-09-04 and 2026-09-03, measured against origin/development). Promoting
// an item makes both its absence and a placement in a section no ADR allowed
// blocking.
const STORE_IS_BLOCKING = true
const REPORTS_IS_BLOCKING = true

// ADR-126 Decision 11: keepiq keeps secrets in its own tables and declares no
// schemas, so an install could write nothing and it gets no Store. A name, not
// a measurement: "the register declares no schemas" reads true for apps that
// keep their schemas in a second file. Delete the entry if keepiq gains a
// schema an install could write into.
const STORE_NOT_APPLICABLE = new Set(['keepiq'])

// ADR-126 Decisions 2, 3 and 5: the move into the Advanced foldout. While
// false, the placements ADR-114 and ADR-110 required (Store and Features &
// roadmap in the footer, Flows in main for the three apps below), any other
// footer entry, a Restart tutorial menu entry and the foldout order are
// warnings. Flip to true once the fleet has moved.
const ADVANCED_MOVE_IS_BLOCKING = false

// The three apps ADR-110 Decision 4 let keep Flows in main. ADR-126 Decision 3
// ends that exception; until the move is blocking, their Flows in main warns
// instead of failing.
const FLOWS_IN_MAIN_UNTIL_MOVED = new Set(['openregister', 'hermiq', 'integriq'])

// ADR-126 Decision 4: an entry ships only when its page works. A Store page
// that lists nothing, a roadmap with no features and a Reports page with no
// cards are warnings while the fleet fills them; flip to true to block.
const WORKING_SURFACE_IS_BLOCKING = false

// --- argument parsing --------------------------------------------------------

let APP_DIR = process.cwd()
{
	const argv = process.argv.slice(2)
	for (let i = 0; i < argv.length; i++) {
		if (argv[i] === '--app-dir' && argv[i + 1]) { APP_DIR = path.resolve(argv[++i]); continue }
	}
}

const rel = path.relative(process.cwd(), APP_DIR) || '.'

/**
 * The app id from appinfo/info.xml, which is the only authority for it.
 *
 * Needed for the Store exemption, the Flows-in-main transition and the
 * hand-rolled Admin settings link, whose href is `/settings/admin/<appId>`.
 * An unreadable info.xml yields null, and those checks then decline to fire
 * rather than guessing an id.
 *
 * @param {string} root The app repo root.
 * @return {string|null} The declared app id, or null.
 */
function readAppId(root) {
	try {
		const xml = fs.readFileSync(path.join(root, 'appinfo', 'info.xml'), 'utf8')
		const m = xml.match(/<id>\s*([^<\s]+)\s*<\/id>/)
		return m ? m[1] : null
	} catch (e) {
		return null
	}
}

// --- assemble ----------------------------------------------------------------

let manifest
try {
	// assembleFromDir returns { manifest, inputs, expansion }: the assembled
	// manifest is NESTED. Reading .pages off the wrapper yields undefined, and
	// this gate would then call every app NOT APPLICABLE.
	const assembled = builder.assembleFromDir(APP_DIR)
	manifest = (assembled && assembled.manifest) ? assembled.manifest : assembled
} catch (e) {
	console.error(`at ${rel}: could not assemble the effective manifest (${e.message})`)
	console.log(JSON.stringify({ status: 'failed', checked: 0, failed: 1 }))
	console.log('[app-chrome] findings=1')
	process.exit(1)
}

const pages = Array.isArray(manifest && manifest.pages) ? manifest.pages : []
const menu = Array.isArray(manifest && manifest.menu) ? manifest.menu : []
const appId = readAppId(APP_DIR)

// --- Decision 11: the scope is measured, never listed ------------------------
//
// An app is out of scope when it renders no manifest-driven UI: no
// src/manifest.json (the runner answers that half) or `pages.length === 0` on
// the EFFECTIVE manifest. A measurement rather than a list of app names,
// because such a list went stale once already (planninq, ADR-110).
if (pages.length === 0) {
	console.error(`at ${rel}: NOT APPLICABLE — the effective manifest declares no pages, so this app renders no manifest-driven UI (ADR-126 Decision 11) and has no navigation for the chrome to sit in. Nothing was inspected. This is NOT evidence that the app's navigation is right.`)
	console.log(JSON.stringify({ status: 'not-applicable', checked: 0, failed: 0 }))
	console.log('[app-chrome] findings=0 warnings=0')
	process.exit(0)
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
 * Every menu entry, flattened, children included.
 *
 * Each entry carries the section it renders in and its rendered position: a
 * list of indices into its siblings as CnAppNav sorts them. A child without
 * its own `section` renders inside its parent, so it inherits the parent's.
 * An entry with no section at all renders in main.
 *
 * @param {Array<object>} nodes The menu nodes.
 * @param {string|null} inherited The section of the parent, if any.
 * @param {Array<number>} trail The rendered position of the parent.
 * @return {Array<object>} Flattened entries: { node, section, position }.
 */
function flatten(nodes, inherited = null, trail = []) {
	const out = []
	const sorted = nodes
		.filter((node) => node && typeof node === 'object')
		.map((node, i) => ({ node, i }))
		.sort((a, b) => byManifestOrder(a.node, b.node) || a.i - b.i)
	sorted.forEach(({ node }, rank) => {
		const own = typeof node.section === 'string' && node.section ? node.section : null
		const section = own || inherited || 'main'
		const position = trail.concat([rank])
		out.push({ node, section, position })
		for (const key of ['children', 'items']) {
			if (Array.isArray(node[key])) { out.push(...flatten(node[key], section, position)) }
		}
	})
	return out
}

/**
 * Compare two rendered positions, parent before child, siblings by rank.
 *
 * @param {Array<number>} a First position.
 * @param {Array<number>} b Second position.
 * @return {number} Comparator result.
 */
function byPosition(a, b) {
	for (let i = 0; i < Math.min(a.length, b.length); i++) {
		if (a[i] !== b[i]) { return a[i] - b[i] }
	}
	return a.length - b.length
}

const entries = flatten(menu)
const pageById = new Map()
for (const p of pages) {
	if (p && p.id) { pageById.set(p.id, p) }
}

/**
 * The page an entry routes to, if any. `route` names a page ID, not a path.
 *
 * @param {object} node A menu entry.
 * @return {object|null} The page, or null.
 */
function pageOf(node) {
	return (node && node.route && pageById.get(node.route)) || null
}

/**
 * True when an entry looks like the Documentation link.
 *
 * Documentation is the one chrome item with no page behind it, so it is
 * matched on identity. Both an id and a label are accepted because an app may
 * translate the label, and launchpad and humaniq ship i18n keys as labels.
 *
 * @param {object} node A menu entry.
 * @return {boolean} Whether this is the Documentation entry.
 */
function isDocumentation(node) {
	const id = String(node.id || '')
	const label = String(node.label || '')
	if (/^documentation$/i.test(id)) { return true }
	if (/^(documentation|docs|documentatie)$/i.test(label.trim())) { return true }
	if (/\.(documentation|docs)$/i.test(label.trim())) { return true }
	return Boolean(node.href) && /doc/i.test(id)
}

/**
 * True when a page IS one of the chrome surfaces, by page type OR by the
 * canonical route path.
 *
 * ADR-126 Decision 3 allows `type: "custom"` at the canonical route. Two live
 * cases: openregister's `/features-roadmap` and shillinq's reports catalogue,
 * whose per-card Generate action CnReportsPage cannot express.
 *
 * @param {object} page A manifest page.
 * @param {string} type The canonical page type for this chrome item.
 * @param {string} route The canonical route path for this chrome item.
 * @return {boolean} Whether the page implements the surface.
 */
function isSurface(page, type, route) {
	if (!page) { return false }
	if (page.type === type) { return true }
	return typeof page.route === 'string' && page.route.replace(/\/+$/, '') === route
}

/**
 * True when a page is the app's flow index: `type: "flows"`, `type: "index"`
 * over the named `flows` entity source, or any page at `/flows`.
 *
 * @param {object} page A manifest page.
 * @return {boolean} Whether this page is a flow index.
 */
function isFlowsPage(page) {
	if (!page) { return false }
	if (page.type === 'flows') { return true }
	const src = page.config && page.config.entitySource
	if (page.type === 'index' && src === 'flows') { return true }
	return typeof page.route === 'string' && page.route.replace(/\/+$/, '') === '/flows'
}

const findings = []
const moveSeverity = ADVANCED_MOVE_IS_BLOCKING ? 'error' : 'warning'

/**
 * Record one finding.
 *
 * @param {string} severity Either "error" or "warning".
 * @param {string} item The chrome item this is about.
 * @param {string} message The diagnostic.
 * @return {void}
 */
function report(severity, item, message) {
	findings.push({ severity, path: rel, item, message })
}

// --- the five declared items -------------------------------------------------
//
// `legacy` names the section the previous ADRs required. An item found there
// is reported at the move severity; an item anywhere else outside its section
// is reported at the item's own severity.

const CHROME = [
	{
		item: 'Documentation',
		section: 'footer',
		blocking: true,
		match: (node) => isDocumentation(node),
		absent: 'no Documentation entry. ADR-126 Decision 2: an href to the app\'s own docs site, section:"footer". It is the only entry in the footer.',
	},
	{
		item: 'Store',
		section: 'settings',
		legacy: () => 'footer',
		blocking: STORE_IS_BLOCKING && !STORE_NOT_APPLICABLE.has(appId),
		match: (node) => isSurface(pageOf(node), 'store', '/store')
			|| /^(store|app store|marketplace)$/i.test(String(node.label || '').trim()),
		absent: 'no Store entry. ADR-126 Decisions 3 and 4: section:"settings", first in the Advanced foldout, over a type:"store" page. With no registry configured the page shows the app\'s built-in items and makes no network call.',
	},
	{
		item: 'Reports',
		section: 'settings',
		blocking: REPORTS_IS_BLOCKING,
		match: (node) => isSurface(pageOf(node), 'reports', '/reports'),
		absent: 'no Reports entry. ADR-126 Decision 4: every app in scope declares one type:"reports" page and one entry for it in section:"settings", the Advanced foldout. An empty Reports page is forbidden, so an app with nothing to report builds a starter set from the schemas it owns.',
	},
	{
		item: 'Features & roadmap',
		section: 'settings',
		legacy: () => 'footer',
		blocking: true,
		match: (node) => isSurface(pageOf(node), 'roadmap', '/features-roadmap'),
		absent: 'no Features & roadmap entry. ADR-126 Decision 4: a type:"roadmap" page at /features-roadmap in every app, with its entry in section:"settings".',
	},
	{
		item: 'Flows',
		section: 'settings',
		legacy: () => (appId && FLOWS_IN_MAIN_UNTIL_MOVED.has(appId) ? 'main' : null),
		blocking: true,
		match: (node) => isFlowsPage(pageOf(node)),
		absent: 'no Flows entry. ADR-126 Decision 4: every app hosts its own /flows and /flows/:id on CnFlowIndexPage and CnFlowDetail, scoped app:"<appId>", with the entry in section:"settings".',
	},
]

const hits = new Map()

/**
 * The entry that implements a chrome item. When an app has more than one, the
 * one in the item's own section counts, so a second shortcut elsewhere does
 * not hide a correctly placed entry.
 *
 * @param {object} spec A CHROME row.
 * @return {object|undefined} The flattened entry, or undefined.
 */
function findItem(spec) {
	const all = entries.filter(({ node }) => spec.match(node))
	return all.find((e) => e.section === spec.section) || all[0]
}

for (const spec of CHROME) {
	const severity = spec.blocking ? 'error' : 'warning'
	const hit = findItem(spec)

	if (hit === undefined) {
		report(severity, spec.item, spec.absent)
		continue
	}
	hits.set(spec.item, hit)

	if (hit.section === spec.section) { continue }

	const legacy = spec.legacy ? spec.legacy() : null
	if (legacy !== null && hit.section === legacy) {
		report(spec.blocking ? moveSeverity : 'warning', spec.item, `the ${spec.item} entry is in section:${JSON.stringify(hit.section)}, where the previous navigation ADRs put it. ADR-126 Decision 3 moves it into the Advanced foldout, section:"settings". Warned until the fleet has moved, then blocking.`)
		continue
	}

	report(severity, spec.item, `the ${spec.item} entry is in section:${JSON.stringify(hit.section)}, not ${JSON.stringify(spec.section)}. ADR-126 Decision ${spec.section === 'footer' ? '2' : '3'} places it ${spec.section === 'footer' ? 'in the footer' : 'in the Advanced foldout'}.`)
}

// --- Decision 2: Documentation is the only footer entry ---------------------
//
// Chrome items already reported above are not reported twice, and a Restart
// tutorial entry is reported once, by the Decision 5 check below.
{
	const reported = new Set([...hits.values()].map((h) => h.node))
	for (const { node, section } of entries) {
		if (section !== 'footer' || reported.has(node)) { continue }
		if (node.action === 'replay-walkthrough') { continue }
		report(moveSeverity, 'Footer', `menu entry ${JSON.stringify(node.id || node.label || '?')} is in section:"footer". ADR-126 Decision 2: Documentation is the only footer entry. Move it to the main menu if it is a domain, or to the Advanced foldout (section:"settings").`)
	}
}

// --- Decision 3: the Advanced foldout reads in one order --------------------
//
// RELATIVE order, not the numbers: an app may use any `order` values that put
// Store, Reports, Features & roadmap and Flows in that sequence. Positions are
// the rendered ones, so an item nested in a group sits where its group sits.
{
	const wanted = ['Store', 'Reports', 'Features & roadmap', 'Flows']
	const placed = wanted
		.map((item) => ({ item, hit: hits.get(item) }))
		.filter(({ hit }) => hit !== undefined && hit.section === 'settings')
		.sort((a, b) => byPosition(a.hit.position, b.hit.position))
	const actual = placed.map((p) => p.item)
	const expected = wanted.filter((w) => actual.includes(w))

	if (actual.join(' > ') !== expected.join(' > ')) {
		report(moveSeverity, 'Advanced order', `the Advanced foldout reads ${JSON.stringify(actual.join(' > '))}, and ADR-126 Decision 3 orders it ${JSON.stringify(expected.join(' > '))}. The relative order is the rule, not the numbers.`)
	}
}

// --- Decision 4: an entry ships only when its page works ---------------------
//
// Decided statically where the repo can answer:
//   Store               the manifest's `store` block lists at least one
//                       `builtIn` item (what the page shows with no registry),
//                       and an objects store (`schema`) allows at least one
//                       schema in `installable`, without which every install
//                       is refused. Whether a configuration store (`types`)
//                       or an app's own store controller can install is
//                       runtime behaviour and is not judged here.
//   Features & roadmap  docs/features.json is committed and is a list with at
//                       least one feature, the shape the app's initial-state
//                       provider passes to the page.
//   Reports             a `type: "reports"` page has at least one
//                       `config.cards[]` entry. A custom reports page is not
//                       judged: its cards live in a component.
{
	const severity = WORKING_SURFACE_IS_BLOCKING ? 'error' : 'warning'

	if (hits.has('Store')) {
		const store = manifest && typeof manifest.store === 'object' && manifest.store !== null ? manifest.store : null
		const builtIn = store && Array.isArray(store.builtIn) ? store.builtIn.length : 0
		if (store === null) {
			report(severity, 'Store page', 'the Store entry has no `store` block in the manifest, so the page has nothing to list and nothing to install into. ADR-126 Decision 4: an entry ships only when its page works. Declare the block with `builtIn` items, or leave the entry out.')
		} else if (builtIn === 0) {
			report(severity, 'Store page', 'the manifest\'s `store` block declares no `builtIn` items, so with no registry configured the Store page lists nothing. ADR-126 Decision 4: a Store page lists items, at least the built-in ones.')
		}
		if (store !== null && typeof store.schema === 'string' && !(Array.isArray(store.installable) && store.installable.length > 0)) {
			report(severity, 'Store page', 'the manifest\'s `store` block names a remote `schema` but its `installable` allowlist is empty, so every install is refused. ADR-126 Decision 4: a Store page can install what it lists.')
		}
	}

	if (hits.has('Features & roadmap')) {
		const file = path.join(APP_DIR, 'docs', 'features.json')
		let features = null
		let why = 'docs/features.json is not committed'
		if (fs.existsSync(file)) {
			try {
				const parsed = JSON.parse(fs.readFileSync(file, 'utf8'))
				features = Array.isArray(parsed) ? parsed : null
				why = features === null ? 'docs/features.json is not a list' : 'docs/features.json lists no features'
			} catch (e) {
				why = `docs/features.json does not parse (${e.message})`
			}
		}
		if (features === null || features.length === 0) {
			report(severity, 'Features & roadmap page', `${why}, so the Features & roadmap page shows "No features documented yet". ADR-126 Decision 4: the entry needs a committed docs/features.json with at least one feature.`)
		}
	}

	if (hits.has('Reports')) {
		const p = pageOf(hits.get('Reports').node)
		if (p && p.type === 'reports') {
			const cards = Array.isArray(p.config && p.config.cards) ? p.config.cards : []
			if (cards.length === 0) {
				report(severity, 'Reports page', `the Reports page ${JSON.stringify(p.id)} has no config.cards, so it renders empty. ADR-126 Decision 4: a Reports entry needs at least one report card; an app without reports builds a starter set from the schemas it owns.`)
			}
		}
	}
}

// --- Decision 5: no Restart tutorial in the menu ----------------------------
for (const { node } of entries) {
	if (node.action !== 'replay-walkthrough') { continue }
	report(moveSeverity, 'Restart tutorial', `menu entry ${JSON.stringify(node.id || node.label || '?')} declares action:"replay-walkthrough". ADR-126 Decision 5: the walkthrough replay lives in the Personal settings modal (CnAppRoot's default walkthrough section). Delete the menu entry.`)
}

// --- Personal settings must be reachable ------------------------------------
//
// `nav.includePersonalSettings: false` is legitimate only for an app that
// declares its own entry with `action: "user-settings"` onto the same dialog
// (keepiq). Without one, the user's notification preferences and the
// Integrations section (ADR-126 Decision 8) are reachable nowhere.
{
	const nav = (manifest && typeof manifest.nav === 'object' && manifest.nav !== null) ? manifest.nav : {}
	const suppressed = nav.includePersonalSettings === false
	const ownEntry = entries.some(({ node }) => node.action === 'user-settings')

	if (suppressed && ownEntry === false) {
		report('error', 'Personal settings', 'nav.includePersonalSettings is false and no menu entry declares action:"user-settings", so Personal settings is reachable NOWHERE. That dialog is not empty: CnAppRoot falls back to the user\'s notification preferences and renders the Integrations section (ADR-126 Decision 8) below them. Either drop the flag, or declare your own entry with action:"user-settings" the way keepiq does.')
	}
}

// --- Decision 3: the shell draws Admin settings, and no app declares it ------
//
// A hand-rolled copy renders twice for an instance admin, and once for a user
// who cannot use it: it misses the isAdmin gating CnAppNav applies.
if (appId) {
	const adminHref = new RegExp(`^(?:/index\\.php)?/settings/admin/${appId.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}/?$`)
	for (const { node } of entries) {
		if (typeof node.href !== 'string' || !adminHref.test(node.href.trim())) { continue }
		report('error', 'Admin settings', `menu entry ${JSON.stringify(node.id || node.label || node.href)} hand-rolls the Admin settings link (${node.href}). CnAppNav adds that link for instance admins, so this is a second copy that misses the shell's admin check. ADR-126 Decision 3: delete the entry.`)
	}
}

// --- output ------------------------------------------------------------------

for (const f of findings) {
	console.error(`at ${f.path}: [${f.severity}] ${f.item}: ${f.message}`)
}

const blocking = findings.filter((f) => f.severity === 'error')
const warned = findings.filter((f) => f.severity === 'warning')

if (findings.length > 0) {
	console.log(JSON.stringify({ file: rel, schemaVersion: 'v2-effective', findings }))
}

// The count is printed on every run, passing or failing (ADR-126 Decision 12).
const clean = CHROME.filter((spec) => !findings.some((f) => f.item === spec.item)).length
console.error(`at ${rel}: app-chrome: ${clean} of ${CHROME.length} declared chrome items present and correctly placed; ${blocking.length} blocking, ${warned.length} warned.`)

console.log(JSON.stringify({ status: blocking.length > 0 ? 'failed' : 'passed', checked: CHROME.length, failed: blocking.length, warned: warned.length }))
console.log(`[app-chrome] findings=${blocking.length} warnings=${warned.length}`)
process.exit(blocking.length > 0 ? 1 : 0)
