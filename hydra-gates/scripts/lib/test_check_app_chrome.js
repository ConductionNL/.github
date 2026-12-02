#!/usr/bin/env node
// SPDX-License-Identifier: EUPL-1.2
//
// test_check_app_chrome.js — gate-107 (app-chrome) checker self-test.
//
// Builds one throwaway app per case in a tmpdir and runs the real checker
// over it, so the effective-manifest builder is in the loop. The acceptance
// bundles (gate-acceptance/app-chrome*) grade the runner wiring; this suite
// grades each placement rule of ADR-126 on its own, including the transition
// cases the bundles cannot reach because the fixture app id is fixed.
//
// Run: node scripts/lib/test_check_app_chrome.js   (exit 0 = pass)

'use strict'

const { spawnSync } = require('child_process')
const fs = require('fs')
const os = require('os')
const path = require('path')

const CHECKER = path.join(__dirname, 'check_app_chrome.js')
const WORK = fs.mkdtempSync(path.join(os.tmpdir(), 'gate107-'))

let fails = 0
function assert(cond, label, detail) {
	if (cond) {
		console.log(`PASS — ${label}`)
	} else {
		console.log(`FAIL — ${label}${detail ? `\n    ${detail}` : ''}`)
		fails++
	}
}

const PAGES = [
	{ id: 'Dashboard', route: '/', type: 'dashboard', title: 'Dashboard', config: { widgets: [] } },
	{ id: 'Store', route: '/store', type: 'store', title: 'Store' },
	{ id: 'Reports', route: '/reports', type: 'reports', title: 'Reports', config: { cards: [{ id: 'r', label: 'Throughput', route: 'Dashboard' }] } },
	{ id: 'Roadmap', route: '/features-roadmap', type: 'roadmap', title: 'Features & roadmap' },
	{ id: 'Flows', route: '/flows', type: 'index', title: 'Flows', config: { entitySource: 'flows' } },
]

const STORE = { types: ['openregister.configset'], builtIn: [{ slug: 'starter', title: 'Starter' }] }
const FEATURES = [{ slug: 'cases', title: 'Cases' }]

/**
 * The ADR-126 layout. Each case starts from this and changes one thing.
 *
 * @return {Array<object>} A compliant menu.
 */
function compliantMenu() {
	return [
		{ id: 'DashboardMenu', label: 'Dashboard', route: 'Dashboard', order: 10 },
		{ id: 'Documentation', label: 'Documentation', href: 'https://example.org', section: 'footer', order: 90 },
		{ id: 'StoreMenu', label: 'Store', route: 'Store', section: 'settings', order: 91 },
		{ id: 'ReportsMenu', label: 'Reports', route: 'Reports', section: 'settings', order: 95 },
		{ id: 'RoadmapMenu', label: 'Features & roadmap', route: 'Roadmap', section: 'settings', order: 97 },
		{ id: 'FlowsMenu', label: 'Flows', route: 'Flows', section: 'settings', order: 98 },
	]
}

/**
 * Run the checker over a throwaway app.
 *
 * @param {string} name Case name, used as the directory name.
 * @param {object} opts { appId, menu, pages, store, features }; null leaves the store block or docs/features.json out.
 * @return {object} { rc, errors, warnings, out }.
 */
function run(name, { appId = 'fixture', menu = compliantMenu(), pages = PAGES, store = STORE, features = FEATURES } = {}) {
	const dir = path.join(WORK, name)
	fs.mkdirSync(path.join(dir, 'src'), { recursive: true })
	fs.mkdirSync(path.join(dir, 'appinfo'), { recursive: true })
	fs.writeFileSync(path.join(dir, 'appinfo', 'info.xml'), `<?xml version="1.0"?><info><id>${appId}</id></info>\n`)
	const manifest = { version: '2.0.0', menu, pages }
	if (store !== null) { manifest.store = store }
	fs.writeFileSync(path.join(dir, 'src', 'manifest.json'), JSON.stringify(manifest))
	if (features !== null) {
		fs.mkdirSync(path.join(dir, 'docs'), { recursive: true })
		fs.writeFileSync(path.join(dir, 'docs', 'features.json'), typeof features === 'string' ? features : JSON.stringify(features))
	}
	const r = spawnSync('node', [CHECKER, '--app-dir', dir], { encoding: 'utf8' })
	const out = `${r.stdout}${r.stderr}`
	const m = out.match(/\[app-chrome\] findings=(\d+) warnings=(\d+)/)
	return { rc: r.status, errors: m ? Number(m[1]) : null, warnings: m ? Number(m[2]) : null, out }
}

/**
 * The same menu with one entry changed.
 *
 * @param {string} id The entry id.
 * @param {object} patch Fields to set; a value of undefined deletes the field.
 * @return {Array<object>} The menu.
 */
function withEntry(id, patch) {
	return compliantMenu().map((e) => {
		if (e.id !== id) { return e }
		const out = { ...e, ...patch }
		for (const k of Object.keys(patch)) { if (patch[k] === undefined) { delete out[k] } }
		return out
	})
}

try {
	{
		const r = run('new-layout')
		assert(r.rc === 0 && r.errors === 0 && r.warnings === 0, 'the ADR-126 layout passes with no findings and no warnings', r.out)
		assert(/5 of 5 declared chrome items/.test(r.out), 'the count line is printed on a clean run', r.out)
	}
	{
		const r = run('relative-order', { menu: compliantMenu().map((e) => ({ ...e, order: { StoreMenu: 1, ReportsMenu: 2, RoadmapMenu: 3, FlowsMenu: 4 }[e.id] ?? e.order })) })
		assert(r.rc === 0 && r.warnings === 0, 'any order numbers that give the right sequence pass', r.out)
	}
	{
		const r = run('old-layout', { menu: withEntry('StoreMenu', { section: 'footer' }).map((e) => (e.id === 'RoadmapMenu' ? { ...e, section: 'footer' } : e)) })
		assert(r.rc === 0 && r.errors === 0 && r.warnings === 2, 'the ADR-114 layout (Store and Features & roadmap in the footer) warns twice and does not block', r.out)
		assert(/\[warning\] Store: the Store entry is in section:"footer"/.test(r.out), 'the old Store placement is named as a warning', r.out)
	}
	{
		const r = run('store-in-main', { menu: withEntry('StoreMenu', { section: undefined }) })
		assert(r.rc === 1 && r.errors === 1, 'Store in main, a place no ADR allowed, blocks', r.out)
	}
	{
		const r = run('reports-in-footer', { menu: withEntry('ReportsMenu', { section: 'footer' }) })
		assert(r.rc === 1 && /\[error\] Reports/.test(r.out), 'Reports in the footer stays blocking', r.out)
	}
	{
		const menu = withEntry('FlowsMenu', { section: undefined })
		const exempt = run('flows-main-hermiq', { appId: 'hermiq', menu })
		assert(exempt.rc === 0 && exempt.warnings === 1 && /\[warning\] Flows/.test(exempt.out), 'Flows in main warns for hermiq while its exception winds down', exempt.out)
		const other = run('flows-main-other', { appId: 'dossiq', menu })
		assert(other.rc === 1 && /\[error\] Flows/.test(other.out), 'Flows in main blocks for an app that never had the exception', other.out)
	}
	{
		const menu = compliantMenu().filter((e) => e.id !== 'FlowsMenu')
		menu.push({ id: 'Config', label: 'Configuration', section: 'settings', order: 99, children: [{ id: 'FlowsMenu', label: 'Flows', route: 'Flows', order: 1 }] })
		const r = run('nested-flows', { menu })
		assert(r.rc === 0 && r.warnings === 0, 'a child without its own section renders in its parent\'s section and is ordered at its parent\'s position', r.out)
	}
	{
		const r = run('wrong-order', { menu: withEntry('RoadmapMenu', { order: 80 }) })
		assert(r.rc === 0 && r.warnings === 1 && /\[warning\] Advanced order/.test(r.out), 'Features & roadmap above Reports warns on the foldout order', r.out)
	}
	{
		const menu = compliantMenu()
		menu.push({ id: 'AboutMenu', label: 'About', route: 'Dashboard', section: 'footer', order: 99 })
		const r = run('extra-footer', { menu })
		assert(r.rc === 0 && r.warnings === 1 && /\[warning\] Footer: menu entry "AboutMenu"/.test(r.out), 'a footer entry other than Documentation warns', r.out)
	}
	{
		const menu = compliantMenu()
		menu.push({ id: 'RestartTutorial', label: 'Restart tutorial', action: 'replay-walkthrough', section: 'footer', order: 99 })
		const r = run('replay', { menu })
		assert(r.rc === 0 && r.warnings === 1 && /\[warning\] Restart tutorial/.test(r.out), 'a replay-walkthrough entry warns once, not also as a footer entry', r.out)
	}
	{
		const r = run('keepiq-no-store', { appId: 'keepiq', menu: compliantMenu().filter((e) => e.id !== 'StoreMenu') })
		assert(r.rc === 0 && r.errors === 0, 'keepiq without a Store does not block (ADR-126 Decision 11)', r.out)
		const other = run('other-no-store', { menu: compliantMenu().filter((e) => e.id !== 'StoreMenu') })
		assert(other.rc === 1 && /no Store entry/.test(other.out), 'any other app without a Store blocks', other.out)
	}
	{
		const menu = compliantMenu()
		menu.push({ id: 'NavReports', label: 'Reports', route: 'Reports', order: 20 })
		const r = run('second-reports-entry', { menu })
		assert(r.rc === 0 && r.errors === 0, 'a second Reports shortcut in main does not hide the correctly placed entry', r.out)
	}
	{
		const r = run('admin-link', { menu: compliantMenu().concat([{ id: 'Admin', label: 'Admin settings', href: '/index.php/settings/admin/fixture', section: 'settings' }]) })
		assert(r.rc === 1 && /hand-rolls the Admin settings link/.test(r.out), 'a hand-rolled Admin settings link blocks', r.out)
	}
	{
		const empty = run('features-empty', { features: [] })
		assert(empty.rc === 0 && empty.warnings === 1 && /\[warning\] Features & roadmap page: docs\/features.json lists no features/.test(empty.out), 'an empty docs/features.json warns: the roadmap page would be empty', empty.out)
		const missing = run('features-missing', { features: null })
		assert(missing.warnings === 1 && /docs\/features.json is not committed/.test(missing.out), 'a missing docs/features.json warns', missing.out)
		const shape = run('features-not-list', { features: { features: [{ slug: 'a' }] } })
		assert(shape.warnings === 1 && /is not a list/.test(shape.out), 'a docs/features.json that is not a list warns: the provider passes only a list', shape.out)
	}
	{
		const none = run('store-no-block', { store: null })
		assert(none.rc === 0 && none.warnings === 1 && /\[warning\] Store page: the Store entry has no `store` block/.test(none.out), 'a Store entry without a store block warns', none.out)
		const nothing = run('store-no-builtin', { store: { types: ['openregister.configset'] } })
		assert(nothing.warnings === 1 && /declares no `builtIn` items/.test(nothing.out), 'a store block with no built-in items warns: the page lists nothing without a registry', nothing.out)
		const noInstall = run('store-no-installable', { store: { schema: 'template', installable: [], builtIn: [{ slug: 'a' }] } })
		assert(noInstall.warnings === 1 && /`installable` allowlist is empty/.test(noInstall.out), 'an objects store with an empty installable list warns: every install is refused', noInstall.out)
		const keepiq = run('store-keepiq', { appId: 'keepiq', store: null, menu: compliantMenu().filter((e) => e.id !== 'StoreMenu') })
		assert(!/Store page/.test(keepiq.out), 'no Store entry, no Store page check', keepiq.out)
	}
	{
		const pages = PAGES.map((p) => (p.id === 'Reports' ? { ...p, config: { cards: [] } } : p))
		const r = run('reports-no-cards', { pages })
		assert(r.rc === 0 && r.warnings === 1 && /\[warning\] Reports page/.test(r.out), 'a reports page with no cards warns', r.out)
		const custom = run('reports-custom', { pages: PAGES.map((p) => (p.id === 'Reports' ? { id: 'Reports', route: '/reports', type: 'custom', title: 'Reports' } : p)) })
		assert(!/Reports page/.test(custom.out), 'a custom reports page is not judged on cards', custom.out)
	}
	{
		const r = run('no-pages', { pages: [] })
		assert(r.rc === 0 && /NOT APPLICABLE/.test(r.out) && !/"status":"passed"/.test(r.out), 'an app with no pages is NOT APPLICABLE, never passed', r.out)
	}
} finally {
	fs.rmSync(WORK, { recursive: true, force: true })
}

console.log(fails === 0 ? 'ALL PASS' : `${fails} FAILURE(S)`)
process.exit(fails === 0 ? 0 : 1)
