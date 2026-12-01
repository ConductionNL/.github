#!/usr/bin/env node
// SPDX-License-Identifier: EUPL-1.2
//
// test_check_navigation_budget.js — gate-130 (navigation-budget) checker
// self-test.
//
// Builds one throwaway app per case in a tmpdir and runs the real checker
// over it, so the effective-manifest builder (fragments, menu-layout.json) is
// in the loop. Each case changes one thing against a menu that sits exactly
// on the budget of six.
//
// Run: node scripts/lib/test_check_navigation_budget.js   (exit 0 = pass)

'use strict'

const { spawnSync } = require('child_process')
const fs = require('fs')
const os = require('os')
const path = require('path')

const CHECKER = path.join(__dirname, 'check_navigation_budget.js')
const WORK = fs.mkdtempSync(path.join(os.tmpdir(), 'gate130-'))

let fails = 0
function assert(cond, label, detail) {
	if (cond) {
		console.log(`PASS — ${label}`)
	} else {
		console.log(`FAIL — ${label}${detail ? `\n    ${detail}` : ''}`)
		fails++
	}
}

const DOMAINS = ['Cases', 'Contacts', 'Documents', 'Planning', 'Finance', 'Archive', 'Publications']

/**
 * Pages for a landing dashboard at "/", a personal dashboard and every domain.
 *
 * @param {string} landingRoute Route of the landing dashboard.
 * @return {Array<object>} The pages.
 */
function pagesFor(landingRoute = '/') {
	return [
		{ id: 'Dashboard', route: landingRoute, type: 'dashboard', title: 'Dashboard' },
		{ id: 'MyWork', route: '/my-work', type: 'dashboard', title: 'My work' },
		...DOMAINS.map((d) => ({ id: d, route: `/${d.toLowerCase()}`, type: 'index', title: d })),
	]
}

/**
 * A menu with the landing dashboard, a personal surface and `n` domains.
 *
 * @param {number} n Number of domain entries.
 * @return {Array<object>} The menu.
 */
function menuWith(n) {
	return [
		{ id: 'DashboardMenu', label: 'Dashboard', route: 'Dashboard', order: 1 },
		{ id: 'MyWorkMenu', label: 'My work', route: 'MyWork', order: 2, children: [{ id: 'MyTasks', label: 'My tasks', route: 'Cases' }] },
		...DOMAINS.slice(0, n).map((d, i) => ({ id: `${d}Menu`, label: d, route: d, order: 10 + i })),
	]
}

/**
 * Run the checker over a throwaway app.
 *
 * @param {string} name Case name, used as the directory name.
 * @param {object} opts { menu, pages, fragments }.
 * @return {object} { rc, count, findings, out }.
 */
function run(name, { menu = menuWith(6), pages = pagesFor(), fragments = {} } = {}) {
	const dir = path.join(WORK, name)
	fs.mkdirSync(path.join(dir, 'src', 'manifest.d'), { recursive: true })
	fs.writeFileSync(path.join(dir, 'src', 'manifest.json'), JSON.stringify({ version: '2.0.0', menu, pages }))
	for (const [file, body] of Object.entries(fragments)) {
		fs.writeFileSync(path.join(dir, 'src', 'manifest.d', file), JSON.stringify(body))
	}
	const r = spawnSync('node', [CHECKER, '--app-dir', dir], { encoding: 'utf8' })
	const out = `${r.stdout}${r.stderr}`
	const m = out.match(/\[navigation-budget\] top-level=(\d+) budget=6 depth=(\d+) findings=(\d+)/)
	return { rc: r.status, count: m ? Number(m[1]) : null, depth: m ? Number(m[2]) : null, findings: m ? Number(m[3]) : null, out }
}

try {
	{
		const r = run('on-budget')
		assert(r.rc === 0 && r.count === 6 && r.findings === 0, 'six domains plus the landing dashboard and a personal surface is on budget', r.out)
		assert(/navigation-budget: 6 top-level main entries/.test(r.out), 'the count is printed on a passing run', r.out)
	}
	{
		const r = run('over-budget', { menu: menuWith(7) })
		assert(r.rc === 1 && r.count === 7 && /7 top-level main entries, over the budget of 6/.test(r.out), 'a seventh domain entry is a finding that names the count', r.out)
	}
	{
		const menu = menuWith(6).concat([{ id: 'Cap', type: 'caption', label: 'More', order: 50 }])
		const r = run('caption', { menu })
		assert(r.rc === 0 && r.count === 6, 'a caption does not count', r.out)
	}
	{
		const menu = menuWith(6).concat([
			{ id: 'Integr', label: 'Other app', href: 'https://example.org', section: 'integrations' },
			{ id: 'Adv', label: 'Types', route: 'Cases', section: 'settings' },
			{ id: 'Doc', label: 'Documentation', href: 'https://example.org', section: 'footer' },
		])
		const r = run('other-sections', { menu })
		assert(r.rc === 0 && r.count === 6, 'footer, settings and integrations entries are not main-menu entries', r.out)
	}
	{
		const menu = menuWith(6)
		menu.push({ id: 'SecondPersonal', label: 'Team work', route: 'MyWork', order: 60, children: [{ id: 'T', label: 'T', route: 'Cases' }] })
		const r = run('two-personal', { menu })
		assert(r.rc === 1 && r.count === 7, 'only ONE personal surface is exempt', r.out)
	}
	{
		const r = run('landing-elsewhere', { pages: pagesFor('/dashboard') })
		assert(r.rc === 0 && r.count === 6 && /landing DashboardMenu/.test(r.out), 'a landing dashboard not routed at / is found as the first dashboard without children', r.out)
	}
	{
		const menu = menuWith(6).map((e) => (e.id === 'MyWorkMenu' ? { id: 'MyWorkMenu', label: 'My work', route: 'MyWork', order: 2 } : e))
		const r = run('personal-needs-children', { menu })
		assert(r.rc === 1 && r.count === 7, 'a dashboard without children is not the personal surface, so it counts', r.out)
	}
	{
		const r = run('fragment', { menu: menuWith(6), fragments: { '10-extra.json': { pages: [], menu: [{ id: 'FragMenu', label: 'From a fragment', route: 'Cases', order: 80 }] } } })
		assert(r.rc === 1 && r.count === 7, 'entries added by a manifest.d fragment count: the budget is on the effective manifest', r.out)
	}
	{
		const menu = menuWith(6)
		menu[2].children = [{ id: 'L2', label: 'L2', route: 'Cases', children: [{ id: 'L3', label: 'L3', route: 'Cases' }] }]
		const r = run('too-deep', { menu })
		assert(r.rc === 1 && r.depth === 3 && /menu depth 3 at CasesMenu > L2 > L3/.test(r.out), 'a third menu level is a finding that names the path', r.out)
	}
	{
		const r = run('no-pages', { pages: [] })
		assert(r.rc === 0 && /NOT APPLICABLE/.test(r.out), 'an app with no pages is NOT APPLICABLE', r.out)
	}
} finally {
	fs.rmSync(WORK, { recursive: true, force: true })
}

console.log(fails === 0 ? 'ALL PASS' : `${fails} FAILURE(S)`)
process.exit(fails === 0 ? 0 : 1)
